# Draft release: FM1-LAB research snapshot / CS-1 dual-NOR source patch

Prepared 2026-12-10. Proposed tag `research-2026-12-10`; not created or published remotely.

This source-only snapshot documents M-VAVE FM-1 SPI NOR compatibility with Puya P25Q80 (856014) and UC25HQ80 (B36014), separately from LCD behavior. It includes a four-file CS-1 0.3.4 adaptation, reproducible virtual-test scenarios, compact measured results and fixed dependency hashes.

CS-1's original B36014 gate prevents persistence and update admission. The patch admits exactly the two known IDs in app, recovery and RAM loader. Positive virtual cases restore full settings and U01 bank bytes. Staging payload/CRC and bounded loader admission passed on both models. Baseline is byte-identical to upstream.

**Virtual tests only. Not qualified on a physical device. Full hardware firmware rewriting has not been confirmed.** No guarantee of recovery/unbrick, real LCD behavior or ROM/SPL end-to-end installation. The public packaging changes were not CPU-retested. See RESULTS.md for exact limits.

Proposed assets: the FM1-LAB source archive (excluding .git and ignored inputs), SHA256SUMS.txt, and the CS-1 single-commit format-patch. No FWSC, source ZIP from the lab release folder, SDK, compiler or dump. License GPL-3.0-only with component notices.
