"""DeepSeek cost: calculated from the usage fields of the worker calls of one job.

Source: <AI_HUB>/logs/comms_trace.jsonl (the worker logs every call there if the folder logs/ exists).
Usage:
  python -B maliyet.py <job_id> --hit <price> --miss <price> --cikti <price> --para USD --tarife-tarihi <YYYY-MM-DD>
Prices are per 1 million tokens (cache hit, cache miss, output); check the provider's price page at the start of a job.
hit + miss = input, input + output = total,
cost = (hit*hit_price + miss*miss_price + output*output_price) / 1_000_000.
"""
import argparse
import json
import os
import sys
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("job_id")
    p.add_argument("--hit", type=float, required=True)
    p.add_argument("--miss", type=float, required=True)
    p.add_argument("--cikti", type=float, required=True)
    p.add_argument("--para", required=True)
    p.add_argument("--tarife-tarihi", required=True)
    p.add_argument("--log", type=Path, default=Path(os.environ.get("AI_HUB", Path.home() / "ai-hub")) / "logs" / "comms_trace.jsonl")
    a = p.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    hedef = "ds-" + a.job_id
    hit = miss = out = n = 0
    for satir in a.log.read_text(encoding="utf-8").splitlines():
        try:
            e = json.loads(satir)
        except ValueError:
            continue
        if e.get("event") != "call_end" or e.get("job_id") != hedef or not e.get("ok"):
            continue
        u = e.get("usage") or {}
        hit += u.get("prompt_cache_hit_tokens", 0)
        if "prompt_cache_miss_tokens" in u:
            miss += u["prompt_cache_miss_tokens"]
        else:  # without cache details from the provider everything counts as a miss
            miss += u.get("prompt_tokens", 0) - u.get("prompt_cache_hit_tokens", 0)
        out += u.get("completion_tokens", 0)
        n += 1
    if not n:
        sys.exit(f"No successful DeepSeek call found for {a.job_id}.")
    giris = hit + miss
    maliyet = (hit * a.hit + miss * a.miss + out * a.cikti) / 1_000_000
    print(json.dumps({"job_id": a.job_id, "cagri": n, "giris": giris, "hit": hit, "miss": miss, "cikti": out,
                      "toplam": giris + out, "maliyet": round(maliyet, 6), "para": a.para,
                      "tarife_tarihi": a.tarife_tarihi, "tarife_birimi": "1M token",
                      "not": "Prices may change; cache hits are not guaranteed."}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
