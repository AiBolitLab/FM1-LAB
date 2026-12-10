# Publication and research rules

- Read README.md, docs/RESULTS.md and evidence pins before work. Archive sections are historical.
- Work offline unless the user authorizes network use. Do not fetch existing inputs again.
- Never flash devices, install bootloaders or generate physical flash-write commands.
- Keep immutable firmware/dumps/upstream inputs separate; derived artifacts go under output/.
- Do not repeat completed experiments without a specific reason and authorization within task scope.
- Distinguish source, static binary, CPU, upstream claim and physical evidence. Label addresses FWSC/flash/XIP/app/RAM and pin source commits/input hashes.
- Flash ID and LCD are independent; logos identify neither. A fix in one firmware is not proof of the same cause elsewhere.
- Prepare each completed fix as an isolated minimal source branch and reviewable patch; include negative controls, results, limitations, reproduction recipe, notices and exact hashes.
- State virtual-only qualification prominently until physical tests exist. Staging is not complete installation.
- Use an explicit per-file distribution allowlist and rights manifest. Exclude unlicensed binaries, SDK/toolchains, secrets, personal data, hardware dumps, temporary files and duplicate upstream trees. Retain all required upstream notices.
- Use truthful current commit dates and actual contribution identity; preserve upstream authors. Never rewrite historical authorship to AiBolitLab.
- Keep release drafts and PR text local until the user approves remote creation, publication or submission. Do not alter unrelated remote repositories.
- Update the package manifest after every intentional change. Do not build a GUI or universal patcher as part of packaging.
