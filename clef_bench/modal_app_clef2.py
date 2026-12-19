"""Serve Cloudflare's Clef-2 as a System One endpoint on Modal.

Clef-2 (huggingface.co/Cloudflare/clef-2) is Qwen4-35B-A3B (MoE, 256 experts, 8 active) plus a
3-gram embedding table and a joint schema head: 56.8B BF16 parameters, 113.6 GB. That does not
fit one 80 GB H100, so this serves it on one H200 (141 GB) with everything on the GPU. As for
Clef-flash (`modal_app.py`), we serve the release's own `systemone` function
(`joint_schema_model.py` at a pinned revision), one request per forward pass, with
flash-linear-attention for the Gated DeltaNet layers (`kernel_check` compares it with
transformers' torch fallback). transformers 5.26.0 is the first release with `qwen4_moe`; the
checkpoint's config names 5.26.0.dev0. Loading runs the repo's `processing_qwen4.py`
(AutoProcessor with trust_remote_code), pinned by the revision below.

    uvx modal run clef_bench/modal_app_clef2.py::download
    uvx modal run clef_bench/modal_app_clef2.py::kernel_check \
        --payloads results/clef-flash/check-payloads.jsonl
    uvx modal deploy clef_bench/modal_app_clef2.py
    curl -H "Authorization: Bearer $LLM2JEV_API_KEY" https://<workspace>--jev-test-clef-2-server-api.modal.run/v1/models

Same bearer key secret (`llm2jev-serve-key`) and the same `timing.forward_ms` as Clef-flash.
"""

import importlib.util
import json
import os
import sys
import threading
import time

import modal

MODEL = "Cloudflare/clef-2"
MODEL_REVISION = "0fe0dd34811ce7402715d7f37ea48ae3147394df"
SERVED_MODEL = f"{MODEL}@{MODEL_REVISION[:7]}"
MODEL_DIR = f"/models/{MODEL}@{MODEL_REVISION[:7]}"
# Workers AI gives Clef-2 a 65,536-token context; the release's systemone defaults to 16,384
# and silently cuts the state to fit, which would truncate long LexGLUE documents below our cap.
MAX_LENGTH = 65536
GPU = "H200"
MAX_CONTAINERS = 4

base = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install(
        "torch==2.11.0",
        "torchvision==0.26.0",
        "transformers==5.26.0",
        "accelerate==1.15.0",
        "safetensors==0.8.0",
        "huggingface_hub[hf_xet]>=2.4,<3",
        "tiktoken",
        # tokenization_qwen4.py imports xgrammar inside an unused method (constrained
        # decoding); transformers' check_imports refuses the module without it.
        "xgrammar==0.2.9",
        "pillow",
        "fastapi[standard]",
    )
    .env({"HF_HOME": "/models/hf", "HF_XET_HIGH_PERFORMANCE": "1", "PYTHONUNBUFFERED": "1"})
)
image = base.pip_install("flash-linear-attention==0.5.2")
models = modal.Volume.from_name("jev-clef-models", create_if_missing=True)
app = modal.App("jev-test-clef-2", image=image)


@app.function(volumes={"/models": models}, timeout=3 * 3600)
def download():
    from huggingface_hub import snapshot_download

    snapshot_download(MODEL, revision=MODEL_REVISION, local_dir=MODEL_DIR)
    models.commit()
    print(sorted(os.listdir(MODEL_DIR)))


def load():
    import torch

    sys.path.insert(0, MODEL_DIR)
    import joint_schema_model

    start = time.perf_counter()
    model, processor = joint_schema_model.load_release_model(MODEL_DIR, device="cuda")
    print(
        f"loaded in {time.perf_counter() - start:.0f} s, "
        f"{torch.cuda.memory_allocated() / 2**30:.1f} GiB on GPU",
        flush=True,
    )
    return joint_schema_model, model, processor, torch


def answer(jsm, model, processor, torch, payload):
    torch.cuda.synchronize()
    start = time.perf_counter()
    response = jsm.systemone(model, processor, payload, max_length=MAX_LENGTH)
    torch.cuda.synchronize()
    response["model"] = SERVED_MODEL
    response["timing"] = {"forward_ms": round(1000 * (time.perf_counter() - start), 2)}
    return response


def score(payloads):
    jsm, model, processor, torch = load()
    answer(jsm, model, processor, torch, payloads[0])  # warm-up (Triton autotune), not recorded
    responses = [answer(jsm, model, processor, torch, p) for p in payloads]
    return {
        "fla": importlib.util.find_spec("fla") is not None,
        "peak_gib": round(torch.cuda.max_memory_allocated() / 2**30, 2),
        "responses": responses,
    }


@app.function(gpu=GPU, volumes={"/models": models}, timeout=3600)
def score_fla(payloads: list[dict]) -> dict:
    return score(payloads)


@app.function(gpu=GPU, volumes={"/models": models}, timeout=3600, image=base)
def score_torch(payloads: list[dict]) -> dict:
    return score(payloads)


@app.local_entrypoint()
def kernel_check(payloads: str, output: str = "results/clef-2/kernel-check.json"):
    """The served path (flash-linear-attention) against transformers' torch fallback."""
    with open(payloads) as fh:
        rows = [{**json.loads(line), "model": "clef-2"} for line in fh]
    fla, ref = score_fla.spawn(rows), score_torch.spawn(rows)
    result = {"payloads": payloads, "fla": fla.get(), "torch": ref.get()}
    os.makedirs(os.path.dirname(output), exist_ok=True)
    with open(output, "w") as fh:
        json.dump(result, fh)
    print("wrote", output)


@app.cls(
    gpu=GPU,
    volumes={"/models": models},
    secrets=[modal.Secret.from_name("llm2jev-serve-key")],
    timeout=24 * 3600,
    scaledown_window=5 * 60,
    max_containers=MAX_CONTAINERS,
)
@modal.concurrent(max_inputs=32, target_inputs=8)  # one GPU forward at a time; queue the rest
class Server:
    @modal.enter()
    def start(self):
        self.jsm, self.model, self.processor, self.torch = load()
        self.lock = threading.Lock()

    @modal.asgi_app()
    def api(self):
        from fastapi import FastAPI, HTTPException, Request

        web = FastAPI()
        expected = f"Bearer {os.environ['LLM2JEV_API_KEY']}"

        def authorize(request: Request):
            if request.headers.get("authorization") != expected:
                raise HTTPException(401, "missing or invalid API key")

        @web.get("/v1/models")
        def list_models(request: Request):
            authorize(request)
            return {"object": "list", "data": [{"id": "clef-2", "served": SERVED_MODEL}]}

        @web.post("/v1/systemone")
        def systemone(payload: dict, request: Request):
            authorize(request)
            with self.lock:
                try:
                    return answer(self.jsm, self.model, self.processor, self.torch, payload)
                except ValueError as error:
                    raise HTTPException(422, str(error)) from error

        return web
