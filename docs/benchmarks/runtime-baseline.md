# Runtime baseline

One-command local routine: `python run.py` compiles the source package and evaluates a two-turn sample using only Python standard-library inference. Measured wall time: 1.005 s (Python 3.11.9, Windows 10).

The repeated-call benchmark (`python scripts/benchmark_baseline.py`) runs serially on Windows 10, Python 3.11.9, Intel64 Family 6 Model 165, 8 logical CPUs. Each call contains two short synthetic text turns, no audio and concurrency 1. Target average: 100,000 calls/day = 1.157 calls/s; tenfold average = 11.574 calls/s.

| Calls | Elapsed | Calls/sec | p50 call | p95 call | max call |
|---:|---:|---:|---:|---:|---:|
| 1,000 | 0.1384 s | 7,224.79 | 0.085 ms | 0.259 ms | 3.457 ms |
| 10,000 | 1.6615 s | 6,018.55 | 0.085 ms | 0.319 ms | 14.019 ms |

This serial toy workload exceeds the 10x daily-average rate, but it does not establish burst/concurrent capacity. Audio, ASR, real-call durations, CPU/memory utilization, queue growth and multi-process behavior are unmeasured. Treat the result as a prototype baseline, not a challenge capacity claim. Machine and assumptions are also saved in `runtime-baseline.json`.
