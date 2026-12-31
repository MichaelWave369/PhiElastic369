# R02 candidate receipt

Base: 7b92a02c7a36a9f9f313123c1713c3139349d2de (R01).
Scope: G0 read-only inventory preparation; no real inference, real adapter, download, Windows installation, WSL distribution startup, production authority or promotion. Control spec R01 unchanged. R01 GitHub workflow run 53019302228 completed success before this work.

Changes: Windows-only standard-library inventory collector, 16 new synthetic parser/screen/negative-control tests, operator instructions. Local implementation choices: sole RTX 5070 target, 10% sampled activity threshold and 12 GiB free disk floor; provisional screening only, not fit or idle attestation. Refuses unknown values. Intentional limitation: no real WSL launch or actual CUDA kernel check, optional hash not source-authentication, no live service queries. Local readback of exact R01 blobs before changes matched all 21 files.

Command: python3 -m unittest discover -s tests -v (Python 3.12.16, Linux cloud)
Result: 53 tests passed (37 inherited + 16 new). Windows utility execution and actual WaveLab hardware not available here; tests are fixtures. See r02-local-tests.txt. No independent code review or physical qualification claimed. G0 remains held until owner supplies and reviews physical inventory; subsequent runtime smoke requires separate scope.
