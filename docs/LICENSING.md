# Local licensing and provenance review

Scope: files actually included in this repository. This review reads existing local notices; it does not establish a right to redistribute every upstream build artifact. No licensing websites were consulted.

| Included material | Provenance and disposition |
|---|---|
| New lab scripts, reports, compact measurements, packaging and documentation | Prepared in FM1-LAB for AiBolitLab; offered under GPL-3.0-only. No historic copyright/author identities are invented. Per-file source/hash records in RIGHTS.json. |
| Four-file CS-1 unified patch | Derivative of CS-1 at the pinned commit, GPL-3.0-only. Preserve upstream notices and the complete upstream LICENSING.md attribution table in the actual fork. No claim of sole authorship. |
| LICENSE text | Verbatim upstream GPL v3 license text; its own verbatim-copy permission applies. |
| Code quotations in archived reports | Attributed technical excerpts, including Felucca GPL-3.0-only and related GPL code. Package offered under GPL-3.0-only; original paths/commits retained. MIT decoder-derived analysis retains notice below. |

No SDK, firmware, fonts, presets, compiler, emulator binary or full upstream source tree is vendored into this research repository. External dependencies retain their own licenses. Felucca's `fm1pkg_make.py` states GPL-3.0-only, copyright 2026 Leo Kuroshita (@kurogedelic), Hügelton Instruments. m-bootloader's `fwsc.py` states MIT, copyright 2026 Julius Vitkauskas in its repository license. fm1-emu decoder code is MIT, copyright 2026 Joakim Eriksson. Their full MIT notices are preserved in `notices/` for any decoder-derived lab work; parsers themselves remain external.

CS-1 upstream declares GPL-3.0-only and names twochannels, Leo Kuroshita/Hügelton Instruments, isod89/SLOOP, zvenson/Dinghy, PatttF/FM-106 and Charles Vestal/Velo for different components. Terminus font is SIL OFL 1.1. SDK files are described upstream as Apache-2.0. These declarations do not by themselves establish every condition for a combined binary release. Preset/derived corpus and asset rights have not been independently cleared here. Therefore even the locally built CS-1 firmware and full source ZIP are excluded from release assets. The minimal source delta needs no font, preset, SDK or firmware redistribution.

Trademarks M-VAVE, FM-1, Felucca, Hügelton Instruments and Yamaha CS-80 belong to their owners. No affiliation or endorsement is claimed.

The local CS-1 review checkout retains original Git history and upstream licensing files. That history contains upstream assets including a firmware blob. It is not a distributable source-only release archive; distribute only the prepared patch, or push the single new commit into an explicitly approved GitHub fork later. Never upload this checkout as a ZIP or bundle. No new binary is committed by AiBolitLab.
