# Compatibility: evidence available on 2026-12-10

CPU = executed pi32v2 code in fm1-live 0.5.1; source = inspected code; unknown = not established. All physical qualification is unknown. A positive entry is limited to the named scenario.

| Firmware | 856014 persistence | B36014 persistence | Update evidence | LCD evidence |
|---|---|---|---|---|
| CS-1 0.3.4 original | OCT+ 2→3→3; U01 restored (CPU) | OCT+ 2→3→2; no writes (CPU) | UC blocks normal/recovery and bounded RAM-loader gate | Physical unknown; patch does not change LCD |
| CS-1 0.3.4 dual-NOR adaptation | OCT+ 2→3→3; full bank/settings restored (CPU) | Same (CPU) | Both pass normal/recovery staging and bounded RAM-loader admission; full installation unknown | Unchanged; physical unknown |
| Felucca 1.7.0 | COLOR 0→1→1 (CPU) | COLOR 0→1→0 (CPU) | Puya stages 1.8.4; UC rejects before reads | Older minimal init; physical unknown |
| Felucca 1.8.2 | COLOR retained (CPU) | COLOR retained (CPU) | Both stage 1.8.4; full installation unknown | Older init; physical unknown |
| Felucca 1.8.4 | COLOR retained (CPU) | COLOR retained (CPU) | Additional UC staging replay passed | Full ST7789V init + 12 MHz in source; physical unknown |
| Stock V15 / FM-1_015 | Preset 001→002 retained (CPU) | Same (CPU) | Replay stops after logical 0x4400 on both; cause unknown | Full table found in binary; physical unknown |
| Stock V16 / FM-1_016 | NOR writes executed; selected-value readback unknown | Same | Same replay stop; not an established UC defect | Full table found in binary; physical unknown |
| Baud Girl V102 / FM-1+VA-102 | Preset 001→002 retained (CPU) | Same (CPU) | Same replay stop; complete installation unknown | V15-like full table; physical unknown |
| MODFM1 u65 | U01 retained (CPU) | No writes; U01 lost (CPU) | Unknown in this suite | Physical unknown |
| MODFM1 1.66 | U01 retained (CPU) | Same (CPU) | Unknown in this suite | Full init claimed, porch/gamma in binary; physical unknown |
| BEETLE 1.8.3 | Boot only; save unknown | Same | Two IDs in source guards; CPU update unknown | Minimal source init; physical unknown |
| Clipper 1.3.1 | Two IDs allowed (source); CPU unknown | Same | App/recovery/loader common policy (source) | Minimal source init; physical unknown |

Static legacy coverage: ZEN-1 v1.2, Fart Machine One V1.1.0, CS-1 0.3.4, Golana v1.3 and HEAD, ORBIT v1.0.1B, Mini-Tone 1.0.5, MAKU v1.0 and HEAD. Old-only gates were found; this is not physical or CPU qualification of those projects. See [source pins](../evidence/source-pins.json) and [detailed source report](archive/FLASH_DRIVER.md). CS-1 is the only one adapted in this work.

Felucca flash fix: `f4cbb6a2a0a35e068d4f063083d464eb4dbaa415`; LCD update: `c614d5a3c331c25794c5b7718837a90a80e98b54`. Distinct release comparisons do not isolate every change to one commit. No logo-based hardware classification.
