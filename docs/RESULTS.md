# CS-1 results and known limitations

Source commit: `5dce8fadd3aa86cf47a3290289ee1c10b7c102e4`, VERSION 0.3.4, package FM-1_950. Runner 0.5.1 c7e47c4fc. SHA-256 pins are in [acceptance.json](../evidence/cs1/acceptance.json).

- Baseline package: 610113 bytes, SHA-256 `25179bef57f6136a36071647bbca6d6b82f718042d8ca6ccb5b13d1c9051110c`, byte-identical to upstream.
- Adapted package (not distributed here): 610138 bytes, SHA-256 `82d506e454a4968c98d544a6c7f057dc68dd9347e3d10c19305ea3efee51bd45`.
- Four persistence cases: baseline/Puya and adapted/both restore OCT+ 3 and U01; baseline/UC returns to OCT+ 2. Positive cases restore all 181 settings and 4096 bank bytes, with identical user regions. Only flash 0x98000 and 0xFC000 change; cold boot makes no changes.
- Eight normal/recovery admission cases and eight staging cases: baseline/UC rejects both modes; six positive staging cases have exact loader payload, correct record CRC and changes restricted to flash [0xE0000,0xE5000).
- Four bounded RAM-loader probes: exact compiled loader copied to RAM. Baseline/UC stops after logical 0x4400; other pairs request logical 0x400 after admission. Flash unchanged.
- Policy probe accepts 856014/B36014 and rejects 000000, FFFFFF, EB6014, 856015, B36015, B36013. This is a shared-policy unit probe, not full-app boot on a third chip.

**Virtual testing only; not qualified on a physical device. Full hardware firmware rewriting is unconfirmed.** ROM/SPL→staged loader→erase/program→new app has not been tested end to end. Application recovery depends on an intact app. No power-loss, unbrick or physical USB recovery claim. LCD analog behavior is outside the runner model. No binary patch offsets are offered.

CRC, key, size and protection checks, LDR_APP_HI=0x93000, SPI commands and LCD code are unchanged. Other firmware layouts are not qualified by this patch. Raw RAM/flash/logs remain in the private lab; the published summaries are records of prior tests, not independently complete raw proof.
