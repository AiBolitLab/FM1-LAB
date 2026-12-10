# Draft PR: Accept UC25HQ80 alongside Puya in all CS-1 flash admission gates

Target: twochannels/CS-1, base commit `5dce8fadd3aa86cf47a3290289ee1c10b7c102e4` (main as present locally; recheck current upstream after separate network approval). Proposed fork AiBolitLab/CS-1, branch `fix/dual-nor-jedec`. No PR or remote fork has been created.

On an FM-1 reporting JEDEC B36014, CS-1 0.3.4 edits OCT+ in RAM but returns from 3 to 2 on cold boot and does not persist U01. Normal/recovery update admission and the independent RAM loader also reject the ID.

Add `fl_jedec_known()` for exactly 856014 and B36014 and use it at the three existing gates. Only firmware/hal/fm1_flash.h, firmware/src/platform.c, firmware/src/recovery.c and firmware/loader/loader.c change. CRC/key/size/range checks and LDR_APP_HI stay unchanged. No LCD or unrelated refactoring.

Validation previously performed with fm1-live 0.5.1 c7e47c4fc: byte-identical upstream baseline; four persistence cases; eight normal/recovery admission and eight staging cases; four bounded RAM-loader probes; executed policy probe rejects six unknown/neighbor IDs. Baseline/UC is the negative control. Exact hashes and summaries accompany the research repository. No tests were repeated to prepare this PR draft.

**Virtual testing only; not qualified on physical hardware. Full hardware firmware rewrite cycle is unconfirmed.** Staging is not installation; direct RAM bootstrap does not test the ROM/SPL transition or full rewrite. Unknown-ID probe is not third-chip full-app testing. No physical LCD validation.

The patch is GPL-3.0-only and retains upstream authorship and notices. AiBolitLab contributes this compatibility delta and the accompanying laboratory evidence.
