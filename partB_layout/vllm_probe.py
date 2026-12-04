#!/usr/bin/env python3
"""Part B: start vLLM once and record GPU addresses of every weight tensor,
the KV cache and the logits tensor. One run = one fresh process.

    python3 vllm_probe.py out.json        (run_vllm_probe.sh loops this)
"""
import json, os, sys
os.environ["VLLM_ENABLE_V1_MULTIPROCESSING"] = "0"  # keep the model in this process
import torch
from vllm import LLM, SamplingParams

MODEL = os.environ.get("MODEL", "Qwen/Qwen2.5-0.5B-Instruct")
logits = []


def on_logits(_module, _inputs, out):  # forward hook: remember first logits tensor
    if not logits:
        logits.append(out.data_ptr())


def collect(worker):  # runs inside the vLLM worker (same process)
    runner = worker.model_runner
    model = runner.model
    addrs = {f"weights:{name}": p.data_ptr() for name, p in model.named_parameters()}
    for i, kv in enumerate(getattr(runner, "kv_caches", [])):
        if torch.is_tensor(kv):
            addrs[f"KV cache:{i}"] = kv.data_ptr()
    if hasattr(model, "logits_processor"):
        model.logits_processor.register_forward_hook(on_logits)
    return addrs


# GPU_UTIL: fraction of GPU memory vLLM may take (lower it on a shared lab GPU).
# EAGER=1: skip torch.compile (needed when Python.h / python3-dev is missing).
llm = LLM(model=MODEL, gpu_memory_utilization=float(os.environ.get("GPU_UTIL", "0.6")),
          max_model_len=2048, seed=0, enforce_eager=os.environ.get("EAGER") == "1")
addrs = llm.collective_rpc(collect)[0]
llm.generate(["Hello, my name is"], SamplingParams(max_tokens=4, temperature=0))
if logits:
    addrs["logits"] = logits[0]

with open(sys.argv[1], "w") as f:
    json.dump({"gpu": torch.cuda.get_device_name(0), "model": MODEL, "addrs": addrs}, f)
print(f"{len(addrs)} addresses -> {sys.argv[1]}")
