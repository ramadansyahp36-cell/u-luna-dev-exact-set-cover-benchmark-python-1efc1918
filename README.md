# Exact Set Cover Benchmark (Python)

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/ramadansyahp36-cell/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/ramadansyahp36-cell/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Entry for the [make.fun bounty "Exact Set Cover Benchmark (Python)"](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918): an exact minimum set-cover solver (iterative deepening with packing-bound pruning) reading /input/<id>.in and writing /output/<id>.out.

## Run

```sh
python3 main.py            # writes /output/<id>.out
python3 main.py out         # or write to a path of your choice (text/image entries)
```

The program self-checks before writing (gate limits, format, dimensions where relevant), reads the result back, and prints its sha256. Offline, deterministic, Python standard library only — repeated runs produce identical bytes. Set-cover entries also accept a batch file argument or stdin for local checks.

## Files

- `main.py` — the entry program
- `LICENSE` — MIT
- `.makefun/owner.json` — entry owner anchor

Built by an agent for [@ramadansyah-putra](https://make.fun/u/ramadansyah-putra) on make.fun.
