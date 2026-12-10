> Historical laboratory report. Read ../../README.md and ../COMPATIBILITY.md first.
> Paths refer to the reconstructed lab layout, not files shipped in this repository.
> Earlier status sections may have been superseded by CS1_ADAPTATION.md.

# FWSC: подтверждённая распаковка

Реализация: `tools/inspect_fwsc.py`; используемые локальные функции — `m-bootloader/tools/fwsc.py::{unweave,entries,updater_code,lz4_unblock}`, `Felucca/tools/fm1pkg_make.py::{crc16,enc,sfc,chipkey_decode}`. Код с возможностями записи устройств не запускается. Дополнительная сверка структуры: `fm1-emu/web/fwsc.js`, `fm1-emu/crates/fm1-soc/src/fwsc.rs`.

## Слои

1. У всех 6 пакетов первые **20 блоков по 48 байт**: 47 байт данных + marker. Пока идёт identity, marker = (ASCII(identity[i]) + i + 1) & 255, затем 0x7D. Удаление markers даёт логический UFW stream. Это не сигнатура ASCII FWSC в начале файла.
2. UFW header 64 байта; directory entries по 80. Header и каждая entry отдельно маскируются ENC с seed 0xFFFF. ENC: XOR младшим байтом 16-битного состояния, затем сдвиг с полиномом 0x1021. Это обратимое маскирование, не подпись подлинности.
3. Header decoded: CRC header +0, CRC masked entry list +2, total size +4 (u32 LE), count +8 (u16 LE), chip name от +16 (`AC791N`). Проверены все три ограничения.
4. Entry decoded: type +0 (u16), data CRC +4 (u16), data offset **+8** (u32), size **+12** (u32), allocation +16, name +64. Для данных за prefix физический offset FWSC = logical offset +20. Комментарий в web/fwsc.js называет +12/+16, но исполняемый код использует +8/+12: опираться на реализацию и CRC.
5. type 0 — flash.bin; type 100 — ota.bin. Последний — отдельный RAM updater, а не весь SPL или app. Физический пакет не является полным дампом установленного устройства.
6. В flash.bin header и top JLFS entries по 32 байта, ENC seed FFFF на каждую запись. JLFS: CRC header +0, data CRC +2, offset +4, size +8, flags +12, last +14, name +16. Найдены uboot.boot, isd_config.ini, app_dir_head и key_mac.
7. Ключ SFC получен из CRC-проверенного 32-byte blob в isd_config.ini. Во всех пакетах ключ **0x980F**. App area декодируется блоками 32 байта: seed = chip_key XOR (area_relative_offset >> 2). JLFS внутри area задаёт app.bin и разделы. SFC дешифрует окно XIP при исполнении; прямое SPI чтение видит сохранённое представление.
8. `app.trim.bin` сохраняет app без конечного padding FF; CRC приложения проверяется **до** trimming по каталожному размеру. Для Felucca каталог задаёт slot 0x8DFBC; для V15 app целиком занимает 581564 байта; Baud — 740916; V16 — 597928.

## SPL и OTA

SPL — BANKCB header `<HHIIHH>` (banks, payload length, load, payload offset, payload CRC, header CRC). Во всех 6 проверены header и payload CRC, banks=1, load=0x01C02000, offset=16. У V15/Baud/V16 header и payload ENC-FFFF раздельно; у Felucca предоставленный uboot.boot **plain BANKCB**. Длины исполняемых payload: V15/Baud 14368; V16 14472; Felucca 14520. Производные `uboot.ram.bin` отделены от stored.

OTA содержит 32-byte file record и 32-byte compression header, затем `<packed_size, output_size>` + LZ4 blocks. Backreferences могут обращаться к предыдущему output. Проверены CRC обоих headers и итогового code, адрес 0x01C0A800. Размеры: stock/Baud 23324, Felucca 8436.

Stock V15/V16/Baud распакованный OTA SHA-256: `42798ffc24f385302f07865216726fbdd0bfeff1339bdd909edcc93f3b1bb53c`. Felucca всех трёх версий: `447251cba24ab3119a260c46775405b9ad2205fb5b16675881048815e1783f3e`. Таким образом исправление app-ID Felucca не сопровождалось изменением данного OTA payload между этими релизами.

Механизм обновления: приложение принимает пакет/стадирует updater и update record; SPL запускает updater из RAM; тот разбирает образ и обновляет flash. Источники: Felucca архивные loader.c/ldr_core.c, `m-bootloader/tools/fwsc.py` и `m-bootloader/docs/SPEC.md`. Конкретные пределы записи stock updater ещё не восстановлены. Felucca loader ограничивает область приложения и сохраняет head/SPL и своё хранилище; нельзя предполагать те же границы у stock/Baud.

## Что ещё не проверено

CRC некоторых вспомогательных UFW членов (`USR`, внешний isd_config.ini, script.ver, blimit.bin, V16 farg.cfg) **не равен CRC их сохранённых байтов**; однократное ENC-FFFF тоже не устранило расхождение. Их дополнительное преобразование/семантика CRC не восстановлены. Не считать из-за этого все пакетные CRC успешными или пакет повреждённым. Главные flash/app/OTA, headers/list и BANKCB сходятся. Полные списки результатов — manifest.json.

Обратная упаковка и проверка round-trip FWSC в этом проходе не реализованы. До патчинга необходимо доказать корректность пересчёта всех затронутых уровней CRC и SFC, а также учесть не включённые в пакет persistent data.
