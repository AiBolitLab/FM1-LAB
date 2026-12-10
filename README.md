# FM1-LAB — M-VAVE FM-1 compatibility research

[Русский](README.ru.md)

Evidence, offline research tools and a minimal CS-1 0.3.4 source adaptation for the M-VAVE FM-1 synthesizer.
The SPI NOR identities **Puya P25Q80, JEDEC 856014** and **UC25HQ80, JEDEC B36014** are tested independently of LCD panel behavior. A front-panel logo does not identify either component.

**CS-1 passed virtual tests only. It has not been qualified on a physical device. A complete hardware firmware rewrite cycle has not been confirmed.** This repository does not ship firmware, hardware dumps, SDKs or compilers.

## Completed results

- CS-1 0.3.4: a shared two-ID allowlist fixes the B36014 admission gates in the app, application recovery and RAM loader. Unknown IDs stay outside the allowlist. Only four source files change.
- Original CS-1 on B36014 changes OCT+ in RAM but loses it after cold restart and does not persist U01. The adapted build restores all 181 settings bytes and all 4096 bank bytes on both modeled chips.
- The baseline rebuild matched the upstream package byte for byte. Six positive normal/recovery staging cases passed payload and record CRC checks; staging is only part of installation.
- Earlier comparisons cover Felucca 1.7.0/1.8.2/1.8.4, Stock V15/V16, Baud Girl V102, MODFM1 u65/1.66, BEETLE 1.8.3 and source-level Clipper 1.3.1. Seven legacy source families were also classified.
- LCD initialization is an independent axis. The CPU runner cannot validate real panel gamma, voltage or timing.

## Use the results

1. Read the [compatibility matrix](docs/COMPATIBILITY.md), [methodology](docs/METHODOLOGY.md) and [test results and limits](docs/RESULTS.md).
2. Verify this source-only package: `python tools/verify_publication.py` (Python 3, standard library, no external inputs).
3. Use the [reproduction guide](docs/REPRODUCING.md) to supply separately obtained, hash-pinned inputs. Nothing is downloaded automatically.
4. Review the [CS-1 patch](patches/cs1-dual-nor.patch) against upstream commit `5dce8fadd3aa86cf47a3290289ee1c10b7c102e4`.

The [historical reports](docs/archive/) retain addresses, methods and original limitations. Their earlier status sections are superseded by the completed CS-1 adaptation report and the current matrix. Raw local evidence is not included; hashes and compact results identify the original measurements without pretending to replace raw artifacts.

## Reuse and attribution

New laboratory code and documentation are offered under [GPL-3.0-only](LICENSE); see the per-file [rights manifest](RIGHTS.json) and [licensing review](docs/LICENSING.md). Upstream authors retain their work and attribution. This is independent research by AiBolitLab, not an official release of M-VAVE, CS-1, Felucca or other projects.

Suggested GitHub topics: `m-vave`, `fm-1`, `firmware`, `spi-nor`, `jedec`, `pi32v2`, `reverse-engineering`, `cs-1`, `compatibility`, `reproducible-research`.
