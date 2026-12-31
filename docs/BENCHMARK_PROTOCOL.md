# Five-arm benchmark — R01

Status: **SYNTHETIC MECHANICS ONLY; physical study held.**

## Offline scheduler

Q, D1, D2, D3, D4; 48 fixture case IDs in four families (12 each): reflex/JSON, network reasoning, code/math, mock tool boundary. Three repetitions, 720 unique case/arm/repetition tuples. Seed 36900+r, Python random.Random; shuffle arm order and case order within each family, distribute to five balanced blocks, rotate arm order per block. Each arm occupies every position once per repetition. Store canonical manifest JSON with SHA-256 over all fields except digest. The mock runner emits deterministic placeholder receipt hashes, no prompts, measurements, actual scoring, provider calls or real tool dispatch. Fixture IDs are not a frozen human-reviewed real task dataset.

## Physical study proposal (not executable from this release)

- Qwen control candidate: Qwen/Qwen3-4B-Instruct-2507 revision cdbee75f17c01a7cc42f958dc650907174af0554. Verify local bytes, tokenizer and template. The installed Qwen tag may be a different operational comparator.
- Dory NVFP4 candidate: official NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4.gguf; review/download exact model revision, hash actual files and executable. NVIDIA's model card names llama.cpp nemotron-academia revision 98738892f86939ae07284cf42bee617f5e3fa748. Do not substitute generic Ollama, or patch live provider. Linux CUDA under WSL2 is a candidate, not verified on the physical machine. See upstream card.
- Verify CUDA native offload, realized loop settings 1–4 independently, supported flags, no CPU substitution, isolated local endpoint, clean shutdown. Each arm runs serially in its own process. One model family/precision/runtime difference is a confound; distinguish an operational deployment comparison from a matched-precision experiment.
- Freeze reviewed de-identified cases and rubric, at least 24 disjoint calibration and 48 holdout cases. Record exact hashes, seed, versions and manifest before generation. Warm up separately; isolate cache and bound context/timeout. Primary: greedy, 4096 context, 512 output cap, 120s request deadline, per_loop KV mode; no speculative decode. Second cache/precision or sampling mode is a separately frozen cohort.
- Report per-family and pooled pass rates, all errors/truncations/timeouts, elapsed wall time, TTFT definition, output/reasoning tokens when observable, sampled GPU memory, RAM, cleanup and cost per success. Missing metrics null, never invented. Blinded independent review for nontrivial outputs; actual tool effects prohibited. Preserve failures; use paired comparisons and clustered descriptive uncertainty. Threshold candidates: no critical regression, within five percentage points of baseline quality, class p95 budgets and reserve.
- Do not infer physical fit or benchmark results from mock code, vendor evaluations or green CI. Live qualification separately approved; no automatic changes to other repositories.

Reference: https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4-GGUF
