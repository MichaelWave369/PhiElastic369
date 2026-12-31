# ΦElastic369

**Adaptive inference depth, bounded by evidence.**

A PHI369 Labs research candidate for determining how much inference computation a task should receive. Dory 2.0 4B is the first experimental recurrent model; Qwen 4B is the proposed reference. No production integration or real inference exists in this release.

## R01 · v0.1.0 (offline candidate)

- Deterministic, fail-closed shadow policy over four candidate loop depths.
- Strict, bounded synthetic request, consent, resource and profile contracts.
- Lowest eligible loop recommendation using quality, deadline, context and memory constraints.
- Reproducible five-arm, 48-case, three-repetition schedule: 720 synthetic attempts.
- Dory and Qwen **descriptors only**, plus a separately labeled mock backend.
- Dependency-free Python core; no downloads, network calls, live tool dispatch or private memory.

```sh
python -m unittest discover -s tests -v
python -m phielastic demo routine
python -m phielastic manifest
python -m phielastic mock-run
```

Run from a checkout with Python 3.10+. The demo intentionally uses invented fixture scores, resource values and consent. A `SHADOW_ONLY` response is a recommendation, not permission. The mock schedule tests coverage and ordering mechanics; it does not measure model accuracy, tokens, speed or GPU usage.

## Relationship to the ecosystem

ΦElastic369 proposes compute depth; ΦStream may eventually coordinate resources; ΦTrust remains the independent authority; TMC manages separately scoped memory; Infinite Home remains a future consumer. None are imported, configured or modified here.

- [Architecture and contracts](docs/ARCHITECTURE.md)
- [Benchmark protocol](docs/BENCHMARK_PROTOCOL.md)
- [Scope and verification register](evidence/R01_BUILD_RECEIPT.md)
- [Local unit test log](evidence/local-unit-tests.txt)

## Release boundary

| Gate | State |
|---|---|
| Offline mock seed | Candidate; locally tested |
| Physical runtime/VRAM smoke | HOLD |
| Paired real benchmark | HOLD |
| Qualified adaptive policy | HOLD |
| Live adapter / production integration | HOLD |

No actual model weights or GPU telemetry are bundled. Model licenses apply separately. Original code is MIT; see LICENSE. Human authority and independent review precede any integration.

**Ledger Above Ego.**

## R02 local hardware inventory (candidate)

See [WaveLab G0 inventory packet](docs/WAVELAB_R02.md). The optional Windows-only collector performs bounded read-only queries and optional file hashing; it cannot authorize or execute inference. Keep output private. R01 mock workflow remains unchanged.
