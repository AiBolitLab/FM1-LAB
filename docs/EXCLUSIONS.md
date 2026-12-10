# Excluded material

| Lab path/category | Reason |
|---|---|
| firmware/**, dumps/** | Original vendor/third-party firmware, hardware dumps, uncertain redistribution rights/private content |
| upstream/** | Full repository copies, third-party binaries/assets and unrelated history; only links/pins/notices published |
| tools/emulator/** | External executable dependencies, not needed in a source release |
| output/cs1-stage4/deps/** | SDK blobs, compiler archive and unpacked toolchain |
| output/cs1-stage4/release/*.fwsc | Baseline and derivative combined packages: redistribution not cleared for this release |
| output/cs1-stage4/release/*source.zip | Full upstream assets and duplicate sources; minimal patch is sufficient |
| output/cs1-stage4/{baseline,adapted}/**, */build/** | Build products, ELF, object files, test-only FWSC, generated copies |
| output/** RAM/flash snapshots, logs, images, disassembly | Large raw experimental material; publish compact hashes/results only |
| research/catalog.json, legacy_candidates.csv, HYPOTHESES.md, NEXT.md | Broad scraped catalog, uncurated candidates and private work queue; not current finished results |
| tools/cs1_audit.py | Historical lab release assembler emits excluded firmware and full-source archives; historical acceptance retained instead |
| tools/prepare_publication.py | Local assembly utility, not a research/reproduction dependency |
| Credentials, tokens, .env, private keys, account configuration | Never included or read into release output |

The CS-1 local review repository has inherited upstream Git objects. They are excluded from the source release archive; only the four-file commit delta and format-patch are proposed for future publication. Nothing from the three existing account repositories was changed.
