# Methodology

Separate source inspection, static binary decoding, CPU execution, upstream claims and physical measurements. Never turn one category into another without evidence. Keep flash ID and LCD profile independent.

1. Record immutable source commits and SHA-256 of exact firmware/runner inputs.
2. Locate every admission gate: app, recovery, RAM loader and any host rescue policy. A literal search is only a candidate search.
3. Build isolated baseline and adapted sources. Establish byte-identical baseline before interpreting a derivative.
4. Compare both exact JEDEC IDs with identical initial virtual flash. Change a named setting, persist a named bank and cold-start a new process. Compare complete payloads, CRCs and permitted ranges.
5. Test admission, staging and loader independently. Internal scripted USB is not physical USB. Keep `--midi none`.
6. Preserve commands, pins and summaries. Publish compact data; do not redistribute firmware or private dumps just to make a repository self-contained.

Coordinates: JEDEC is the 24-bit value returned by the reader, bytes 85 60 14 / B3 60 14. CS-1 XIP base is 0x02000000 corresponding to flash 0x4000; loader base RAM is 0x01C0A800. Flash, XIP, app, FWSC logical offsets and RAM addresses must always be labeled. CS-1 sectors are not universal offsets.

No device flashing or bootloader installation is part of this source-only publication. No new technical experiments were run during publication preparation.
