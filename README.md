# rpc-health-check

Tiny dependency-free prober for EVM RPC endpoints. Checks reachability, chain id,
latest block height, gas price and round-trip latency; exits non-zero if any
endpoint fails, so it drops straight into cron or CI.

## Usage

```bash
python3 rpc_health.py https://eth.llamarpc.com https://base.llamarpc.com
python3 rpc_health.py --file endpoints.txt --timeout 8 --json
```

`endpoints.txt` - one URL per line, `#` comments allowed.

## Output

```
OK   https://eth.llamarpc.com
     chain=1 block=21839201 gas=3.1842 gwei latency=142ms
FAIL https://dead.example
     URLError: <urlopen error [Errno -2] Name or service not known>
```

- `--json` emits the full result array for tooling.
- Exit code: `0` all endpoints healthy, `1` at least one failed.

## Why

RPC endpoints rot silently: DNS dies, rate limits kick in, nodes fall behind.
A 5-second probe beats debugging a dapp that "just stopped working".

MIT licensed.
