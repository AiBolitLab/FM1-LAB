# Reproducing without bundled proprietary inputs

## Source-only package verification

Run `python tools/verify_publication.py` from this repository. It checks every shipped file hash, per-file rights coverage and JSON/Python syntax. It neither runs CPU tests nor opens devices. This check is independent of external inputs.

## Reconstruct the existing virtual experiment

The following is a recipe for a future user; tests were not repeated during publication preparation. It requires Windows, existing WSL2 Ubuntu-24.04, Python 3 and user-supplied dependencies. Native Linux port of the Windows runner orchestration has not been tested. The publication wrappers have packaging edits and have not undergone a fresh CPU run.

1. In `upstream/<name>`, supply local checkouts at [source-pins.json](../evidence/source-pins.json). CS-1 HEAD must be `5dce8fadd3aa86cf47a3290289ee1c10b7c102e4`. `inspect_fwsc.py` loads only the parser from m-bootloader and codec from Felucca, never their installer CLIs. pi32_lab uses fm1-emu generated decoder tables. The historical full audit also used fm1_open notices.
2. Supply `tools/emulator/fm1-{emu,live}.exe` 0.5.1 c7e47c4fc; match both hashes in acceptance.json. Newer source HEAD is not the tested executable. Binaries are external inputs, not repository assets.
3. Supply the original CS-1 package already tracked by upstream at `upstream/CS-1/web/site/firmware/cs1.fwsc` and check its baseline SHA above. Use `python -c "import sys; sys.path.insert(0,'tools'); from inspect_fwsc import inspect; from pathlib import Path; inspect(Path('upstream/CS-1/web/site/firmware/cs1.fwsc'))"` to produce `output/unpacked/cs1/` locally. No device is involved.
4. Place the independently obtained compiler archive at `output/cs1-stage4/deps/jieli-linux-toolchains.tar.xz`, SHA-256 `a1545cddbc451a06bac43eb5cd96d831470c42a97c5c0b1f98879a20fc7647bd`, and extract it there to `jieli-linux-toolchains-20260730.1/`. Official project reference: https://pkgman.jieliapp.com/s/linux-toolchain. This URL is provenance, not a download instruction executed by the scripts. The compiler reports clang 4.0.1. The repository does not grant redistribution rights for the toolchain.
5. `tools/cs1_prepare.py` creates baseline/adapted copies via git archive and extracts three SDK blobs from that user-supplied package, checking upstream SDK_SHA256 (AC79NN V1.2.1_2023-12-13). It applies the same four-file adaptation. It refuses existing copies. See provenance.json for exact SDK hashes. No full SDK checkout is required.
6. Run `powershell -ExecutionPolicy Bypass -File tools/cs1_reproduce.ps1 -Destination output/cs1-stage4/replay-001` from this checkout. The destination must be new. The dependency check is offline. Build wrappers, policy probe, persistence/admission/staging/loader scenarios use only local files and internal emulator USB with `--midi none`.
7. Compare generated `*-summary.json` to `evidence/cs1/`, baseline and adapted package hashes to acceptance.json, and exact addresses/CRC/range assertions in the [original protocol](archive/CS1_ADAPTATION.md). Report any mismatch; do not reinterpret a partial pass as hardware qualification.

The public wrapper does not run the old `cs1_audit.py`: that private assembler copies firmware and builds a full source ZIP. Its old acceptance JSON is retained as a historical record, not a newly executed public check. Current public verification checks the distributed package only.

For earlier multi-firmware experiments, restore the separately obtained firmware paths in `tools/virtual_tests.py` and [input hashes](../evidence/input-hashes.csv), then use `tools/reproduce_virtual_suite.py --destination output/replay-001 --staging`. MODFM1/BEETLE inputs also live in their pinned external source checkouts; case input hashes are retained in virtual-summary.json. These scripts require private external inputs and are not an automatic download service. Nothing here generates physical flash-write commands.


Optional historical `tools/classify_legacy.py` additionally requires the original external metadata file at `research/catalog.json`, SHA-256 `88535307d01453ffa69e0af67da634eca581b191dd3fd028af7c4d7aa40d4387`. That broad catalog is not distributed here; the classifier is an archival tool, separate from CS-1 reproduction. Do not fetch it automatically or assume all archival tools run without their documented external inputs.
