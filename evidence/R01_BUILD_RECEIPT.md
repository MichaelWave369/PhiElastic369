# R01 build receipt and Wayne handoff

Version 0.1.0 offline candidate • 2026-12-31.
Authority: owner authorized public MIT research seed, keeping production unchanged. Public-safe synthesis of R01 v0.1; private controlling source SHA-256 9f9d2fd197162c2f30b4a13b4d2f9bc554096dfbb58fac2916156ffa8b293f7f. Original source not included. Existing MIT license preserved.

| Requirement | Implementation | Evidence/status |
|---|---|---|
| FR-01 identity/loop config | Dory/Qwen descriptors, synthetic fingerprint checks | Fixture implemented; real bytes and placement held |
| FR-02 frozen trials | Canonical manifest and mock runner | 720 unique pairs; actual dataset/rubric/metrics deferred |
| FR-03 bounded recommendation | contracts.py, policy.py | Local synthetic tests; no trustworthy live source |
| FR-04 no effects | No live backend or tool integration | Implemented by exclusion; no actual authority |
| FR-05 preserve production | Standalone repository | No external project writes |
| NFR-01 memory reserve | Synthetic integer checks | Physical capacity not measured |
| NFR-02 request token/deadline | Bounds/eligibility validation | No actual timeout/process runner |
| NFR-03 negative policy | Unit test suite | Synthetic mechanics only; independent hostile review pending |
| NFR-04 quality screen | Synthetic basis-point rule | No measured latency/quality |

Scope decisions: two backend descriptors deliberately replace actual live adapter until G0/G1; synthetic mock ledger does not score model output. Strict fixture-only contracts are a local implementation choice, not security authorization. No dependencies in the Python runtime; setuptools only if building an installable package, not needed for the demonstrated checkout workflow. Workflow uses standard GitHub checkout/setup-python actions; CI status is separate from local test output.

Commands executed locally with Python 3.12.16:
- python3 -m unittest discover -s tests -v
- python3 -m phielastic demo routine
- python3 -m phielastic manifest (parsed: 720 attempts; SHA-256 07c5139b8eb3b924127f5feeebf7d650602a391cffd605104dcf7a6ecbe7962b)
- python3 -m phielastic mock-run (parsed and checked below)

Local test evidence: 37 tests passed; see local-unit-tests.txt. This is author verification, not an independent review. No physical GPU inference, actual checkpoint fit, model accuracy, authenticated consent, real timeout/cancel, live result validation, process cleanup or production readiness asserted.

Wayne handoff: review exact published candidate, reproduce negative tests and schedule, challenge malformed fixture inputs, verify no network/model execution in normal paths. G0 physical preflight held until owner-approved exact local execution scope. No automatic promotion or release.
