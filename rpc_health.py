#!/usr/bin/env python3
"""rpc-health-check - probe EVM RPC endpoints: latency, chain id, block height.

Usage:
  python3 rpc_health.py https://eth.llamarpc.com https://base.llamarpc.com
  python3 rpc_health.py --file endpoints.txt --timeout 8 --json
"""
import argparse
import json
import sys
import time
import urllib.request

CALLS = [
    ("chainId", "eth_chainId", []),
    ("blockNumber", "eth_blockNumber", []),
    ("gasPrice", "eth_gasPrice", []),
]


def rpc(url, method, params, timeout):
    payload = json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
    ).encode()
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "rpc-health-check"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode())
    ms = round((time.time() - t0) * 1000)
    if "error" in body:
        raise RuntimeError(body["error"])
    return body["result"], ms


def check(url, timeout):
    out = {"url": url, "ok": False, "chain_id": None, "block": None,
           "gas_gwei": None, "latency_ms": None, "error": None}
    try:
        for label, method, params in CALLS:
            result, ms = rpc(url, method, params, timeout)
            if label == "chainId":
                out["chain_id"] = int(result, 16)
                out["latency_ms"] = ms
            elif label == "blockNumber":
                out["block"] = int(result, 16)
            elif label == "gasPrice":
                out["gas_gwei"] = round(int(result, 16) / 1e9, 4)
        out["ok"] = True
    except Exception as exc:  # noqa: BLE001 - report any transport/JSON/RPC error
        out["error"] = f"{type(exc).__name__}: {exc}"
    return out


def main():
    ap = argparse.ArgumentParser(description="Probe EVM RPC endpoints.")
    ap.add_argument("urls", nargs="*", help="RPC endpoint URLs")
    ap.add_argument("--file", help="read one URL per line from a file")
    ap.add_argument("--timeout", type=float, default=10.0)
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    urls = list(args.urls)
    if args.file:
        with open(args.file) as fh:
            urls += [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]
    if not urls:
        ap.error("no endpoints given")

    results = [check(u, args.timeout) for u in urls]
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            if r["ok"]:
                print(f"OK   {r['url']}\n     chain={r['chain_id']} block={r['block']} "
                      f"gas={r['gas_gwei']} gwei latency={r['latency_ms']}ms")
            else:
                print(f"FAIL {r['url']}\n     {r['error']}")
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
