# R02 — WaveLab G0 inventory packet

**Read-only inventory, no inference.** R01 stays synthetic and production routes remain unchanged. Do not run a model, start a WSL distribution, download anything automatically, change drivers or replace Ollama executables from this collector.

## Windows operator

From the R02 checkout (PowerShell, ordinary user), run:

```powershell
New-Item -ItemType Directory -Force D:\PhiElastic369-R01\Receipts | Out-Null
py -3 -m phielastic.preflight --output D:\PhiElastic369-R01\Receipts\g0-hardware-001.json
```

The collector intentionally reports HOLD when the checkpoint is not provided. Exit 2 is a held screen, not a crashed program. Review the new JSON privately. It records the GPU name/driver, memory and activity sample, WSL version numbers (not names), available Windows RAM and D: drive free space. The collector will not start a WSL distro. It records missing/unsupported/localized query outputs as unavailable; manually review such cases rather than forcing a pass. It never prints raw utility output or model paths. It does not interrogate or start Ollama.

If the official checkpoint is already downloaded and the operator independently reviewed its source revision and digest, run a **new** receipt:

```powershell
py -3 -m phielastic.preflight --model 'D:\PhiElastic369-R01\Models\Dory\NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4.gguf' --output D:\PhiElastic369-R01\Receipts\g0-checkpoint-001.json
```

This reads only the selected regular GGUF file (up to 12 GiB); expect disk I/O. Optionally add `--expected-sha256` followed by the exact independently obtained digest. Do not copy the observed hash into an expected digest and call that independent provenance. No model contents are emitted. File identity checks are local, not cryptographic origin attestation or a comprehensive Windows security boundary. The output file must be new. Keep the private receipt outside Git and upload only after reviewing it.

## Candidate screen

One reported RTX 5070, at least 2048 MiB free VRAM, <=10% sampled GPU utilization, 4096 MiB available RAM, 12288 MiB free on D:, observed WSL2 distribution version, GGUF header and matching operator digest, all queries complete. These are conservative inventory screens, not proof of GPU fit, supported kernels, actual idle state or sufficient build disk capacity. Multi-GPU systems, unavailable values, model mismatch and insufficient headroom HOLD. An inventory-screen-clear receipt **never authorizes execution**.

## Next distinct review, before inference

- Inspect current Windows driver and WSL version against NVIDIA CUDA support; obtain separately approved WSL GPU/driver and toolkit smoke evidence (WSL start not in this inventory).
- Verify SM120 support, exact runtime source revision and license. Build only under reviewed isolated workspace, not Ollama or installed Home.
- Confirm the exact upstream Dory NVFP4 checkpoint digest, reviewed model license and Qwen comparator identity. Existing Qwen tag may be a different model; inspect separately with operator intent (`ollama list` only if the service already runs locally; no pulls or runs).
- Bind exact binary/checkpoint hashes, local-only endpoint, per-loop settings and measured free resources into a separately approved G1 four-arm smoke packet. No real runner provided by R02.

Read [BENCHMARK_PROTOCOL.md](BENCHMARK_PROTOCOL.md) for the five-arm physical study proposal. The physical benchmark and dynamic switching remain held.
