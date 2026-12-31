# R01 architecture — offline candidate

This public-safe baseline is derived from the owner-approved ΦElastic369 R01 v0.1 design. The owner-private source and Home custody records are deliberately not reproduced.

## Boundary

```text
synthetic request + fixture consent + synthetic resource snapshot
                    |
                 validate
                    |
      profile registry (synthetic, immutable values)
                    |
             lowest eligible depth
                    |
    HOLD or SHADOW_ONLY (execution_allowed=false)
```

No permissions are issued, no live services contacted, no models loaded. All values used in R01 demos are invented fixtures. Real security/custody, telemetry provenance and authorization are deferred; a string declaring consent is not authentication.

## Modules

- contracts: bounded typed dataclasses with identifier/digest, token, time, memory and source checks.
- policy: deterministic pure decision, independent of model contents; rejects invalid, stale, contended, conflicting or insufficient inputs.
- controller: synthetic fixture construction and demo.
- backends: Dory fixed-startup descriptor, Qwen reference descriptor, and mock receipt generator. Live adapter is deliberately absent.
- benchmark: frozen fixture identifiers, five arms, seeded case/arm ordering, canonical SHA-256 and mock receipts.
- CLI: no live mode; displays JSON.

## Selection

Reflex/routine/analysis/deep class deadline candidates: 2/8/30/120 s. Context cap 4096 including prompt and up to 512 output tokens. GPU/RAM reserve candidates 2048/4096 MiB. Synthetic profile and snapshot age <=300 seconds. Choose lowest eligible depth after fingerprint, task, budget, critical-check, context, reserve and score floor checks (no more than 500 basis points below synthetic baseline). These are proposed research thresholds, not measured recommendations. Unknown classes, higher risk, wrong room, expiry, ambiguous profiles or absent evidence hold; no automatic Qwen fallback. Synthetic consent is bound to request and lab, never a live grant. Decisions contain a canonical fixture evidence fingerprint and cannot authorize execution.

Actual per-request loop switching is not assumed: the llama.cpp Dory candidate uses startup configuration. Dory's 24 recurrent layers are reused between 14 input and 14 output layers: 52/76/100/124 layer executions, not additional learned parameters. See the upstream model card for the exact runtime support status.

## Future gates

1. Review exact upstream code and weights, license, actual machine compatibility and current authority.
2. Real GPU smoke, independent effective-loop evidence, fail-closed identity and teardown.
3. Preregister and run paired blinded real benchmark (no synthetic data promotion).
4. Evaluate shadow policy on held-out tasks, then separately review live adapter.
5. Separate scope/consent for any native Home or ΦStream integration, with existing regression and rollback.

Relevant references:
- https://research.nvidia.com/labs/nemotron/dory2.0/
- https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4-GGUF
- https://github.com/ggml-org/llama.cpp/pull/32766
- https://github.com/MichaelWave369/PhiStream/blob/221ac8391e10ec95b709f98490477f51dd824dfa/docs/CLAVIS_R06_REAL_PILOT.md
