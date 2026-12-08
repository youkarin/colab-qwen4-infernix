#!/usr/bin/env python3
"""Benchmark OpenAI-compatible endpoint for TTFT and generation throughput."""

import argparse
import json
import os
import time
import urllib.request

CASES = [
    (
        "json",
        "Return a valid JSON object with keys 'server', 'gpu', 'tasks' (array of 5 objects with id, title, priority). Output JSON only.",
        {},
    ),
    (
        "python",
        "Write a clean, self-contained Python 3 async HTTP health-checker with retry and exponential backoff. Include brief docstring.",
        {},
    ),
    (
        "zh_thinking_high",
        "请用中文深度分析：在单卡 96GB 显存上部署 MoE 推理服务时，KV Cache 量化、Prefix Cache 与投机解码（如 DFlash2/MTP）各自对 TTFT 和吞吐的影响及权衡。",
        {"reasoning_effort": "high"},
    ),
]


def run_case(base_url, api_key, model, name, prompt, extra):
    url = base_url.rstrip("/") + "/v1/chat/completions"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
        "stream_options": {"include_usage": True},
        "temperature": 0.2,
        **extra,
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
    )
    t0 = time.perf_counter()
    first_token_t = None
    chunks = 0
    usage = None
    output_chars = 0

    with urllib.request.urlopen(req, timeout=300) as resp:
        for raw_line in resp:
            line = raw_line.decode("utf-8", errors="ignore").strip()
            if not line.startswith("data:"):
                continue
            data_str = line[5:].strip()
            if data_str == "[DONE]":
                break
            obj = json.loads(data_str)
            if obj.get("usage"):
                usage = obj["usage"]
            choices = obj.get("choices") or []
            if choices:
                delta = choices[0].get("delta") or {}
                text = (delta.get("content") or "") + (delta.get("reasoning_content") or "")
                if text:
                    if first_token_t is None:
                        first_token_t = time.perf_counter()
                    chunks += 1
                    output_chars += len(text)

    t1 = time.perf_counter()
    ttft = (first_token_t - t0) if first_token_t else None
    gen_time = (t1 - first_token_t) if first_token_t else (t1 - t0)
    completion_tokens = (usage or {}).get("completion_tokens")
    tps = (completion_tokens / gen_time) if (completion_tokens and gen_time > 0) else None

    return {
        "case": name,
        "ttft_s": round(ttft, 3) if ttft is not None else None,
        "total_s": round(t1 - t0, 3),
        "completion_tokens": completion_tokens,
        "tokens_per_s": round(tps, 2) if tps is not None else None,
        "chunks": chunks,
        "output_chars": output_chars,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:18080")
    parser.add_argument("--model", required=True)
    parser.add_argument("--api-key", default=os.environ.get("API_KEY", ""))
    args = parser.parse_args()

    for name, prompt, extra in CASES:
        res = run_case(args.base_url, args.api_key, args.model, name, prompt, extra)
        print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
