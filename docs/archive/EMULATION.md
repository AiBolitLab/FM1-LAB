> Historical laboratory report. Read ../../README.md and ../COMPATIBILITY.md first.
> Paths refer to the reconstructed lab layout, not files shipped in this repository.
> Earlier status sections may have been superseded by CS1_ADAPTATION.md.

# Виртуальная проверка

## Второй проход — runner доступен, эксперименты выполнены

Этот раздел заменяет прежний блокер ниже. Предоставленные exe: 0.5.1 c7e47c4fc, 2026-11-14; их SHA и контрольные SHA оригиналов — `output/experiments/summary.json`. Свежего публичного Windows release при разрешённой проверке не найдено. Старые разделы ниже описывают первый проход и ограничения модели, а не текущую доступность runner.

Проверены `--help`, `--version`, native `--list`; фрагмент compiled ID predicate сохранён в `output/experiments/native-predicate-listing.txt`. В нём основной ISA operand table всё ещё ошибочно показывает short-immediate 0, но decoded micro-op `I r1 1` правильный: выполненные CPU-тесты подтверждают семантику.

### Воспроизведение

```powershell
# Новый отдельный каталог: предыдущие данные не перезаписываются.
python tools/reproduce_virtual_suite.py --destination output/replay-001 --staging

# Аудит уже сохранённых результатов, без повторного запуска CPU:
python tools/summarize_virtual.py
python tools/lcd_audit.py
```

`reproduce_virtual_suite.py` использует headless fm1-live: --bench для сохранения/перезапуска, --shot --usb для **внутреннего USB-host модели**. Всегда --midi none; никакого OS MIDI transport или physical-device installer. Ни один скрипт не вызывает fm1_install, M-Flasher или команды установки bootloader. Оригинальные .fwsc не меняются. Запуск из lab root. Новый каталог обязателен: повторная boot-проба поверх изменённой backing flash не является чистым baseline.

Каждый case хранит command/env/returncode/time, source SHA, log, полный RAM dump, flash snapshot и PNG/PPM. `flash.bin` — backing только данного case; `boot.flash.bin` — исходная виртуальная установка, а не физический дамп. Raw data крупные, читать summary/json и выбранные адреса.

**Выполненная серия:** 18 boot cases (9 бинарных версий × 2 ID), 6 автоматических проверок цвета Felucca edit→cold restart, save/reload V15/Baud и MODFM1, 10 USB admission cases, bounded USB update replays. Количество replay rounds не равно количеству независимых проверок совместимости. Clipper исследован source-only, готового FWSC в checkout не найдено. BEETLE дошёл до Projects UI, но выполненная навигация не инициировала write guard; NOR save не считать пройденным.

### Точные сценарии и наблюдения

- Felucca: HOME 1800..2800 ms (menu), e2 +1 в 3000 ms (COLOR), HOME 3400..3550 ms (close/save), конец 5000 ms. Magic SET4 в RAM 0x01C7C114, palette в 0x01C7C118. Ожидание 0→1→1; отрицательный контроль 1.7.0/UC даёт 0→1→0. gate addresses — BINARY_ANALYSIS.md. У положительных случаев одна erase 4KiB + 4 page programs, меняется только 0xFC000. После рестарта дополнительных writes нет.
- Stock V15/Baud: e6 +1 в 2000 ms; SAVE 2300..2450 и 2900..3050; конец 6000 ms. В UI выбран 002 EMU BASS вместо 001 EMU E.PNO и виден после холодного старта; изменён сектор 0xFB000, 1 erase +16 program commands, перезапуск без новых writes. Для Baud boot splash длится дольше 1800 ms, поэтому readback проверялся в 6000 ms (`reboot-ui.png`), а не по splash.
- V16: boot создаёт/восстанавливает структуру NOR, происходят reset; затем виден 001 PIANO 3. На обоих ID одинаковые save-probe writes в 0xBA000 и одинаковая flash. Но e6/e0 и DIN program-change не дали доказанного изменения выбранного состояния. Более поздние события и FM1_NO_JIT этого не изменили. Поэтому «NOR writes исполняются» — М, а «конкретная настройка успешно сохранена и восстановлена» — Н. Дополнительный долгий CLI interpreter run был остановлен по времени, не завершён; его log не является pass/fail.
- MODFM1 u65/1.66: SAVE 2000..2150, затем 2600..2750, конец 5000 ms. 1.66 сохраняет U01 INIT в 0xC8000/0xFC000; после холодного старта UI всё ещё показывает U01 INIT; old/new flash images одинаковы. u65 на UC не делает erase/program при той же операции, Puya делает. Визуально проверены reboot.png u65 обеих моделей: Puya показывает U01 INIT / USER, UC — INIT / INIT 1/46, сохранённый user slot отсутствует.

### USB и обновления: что именно доказано

В `virtual_usb.py` реализованы только pack7/unpack7 и reply на bounded read request; host запускается **внутри** fm1-live --shot --usb, отдельной копии boot backing. HS в 1800 ms, UPGRADE в 2200 ms. Ответы на запросы составляются из неизменённого logical UFW stream, время каждого ответа = последний запрос +40 ms. Каждый round повторяется с clean seed и накопленным transcript; это deterministic replay, не подключение к synth.

Felucca 1.7.0/Puya и 1.8.2/оба ID: 19 запросов при staging 1.8.4, FINISH_CHECK 0xE0000000, ответ success, USB Detached. Проверено скриптом:

1. `flash[0xE0020 : ...] == target ota.bin[32:]` (7098 байт после outer record).
2. Update record занимает 112 байт в 0xE4F00, **CRC считается по record[2:80]**, а не всей 112-byte копии. CRC сходится.
3. Все bytes вне 0xE0000..0xE4FFF точно равны исходному boot snapshot.
4. 1.7.0/UC отказывает до первого package read и не меняет flash. Дополнительно готовый transcript успешно воспроизведён на 1.8.4/UC.

Stock V15/V16/Baud: identity + package reads 0, 0x200, 0x400, повтор 0x400, 0x4400. После ответа на последний запрос — останов обмена без FINISH_CHECK. Это одинаково для обоих чипов и двух проверенных targets (Felucca 1.8.4, дополнительно V15→official V15). Для последнего случая ожидание продлено до 12 s, результата нет. V16 также пишет VM при запуске — не спутать эти writes со staging! Причина остановки требует отдельного trace parser/crypto/CRC; таблица не объявляет OTA успешной или несовместимой с UC.

Дополнительный профиль V15/UC, 2600..2800 ms после последнего reply: `update-pcs.txt` и native `update-dominant-pc.txt`. Доминирует `idle` XIP **0x0205B8DA**, затем обход callback/list **0x0200F11E..0x0200F12C**. Это локализует наблюдаемое ожидание, **не доказывает конкретный crypto/CRC-дефект**. Исследовать task/wait state и потребителя последнего packet; не называть его busy-loop по JEDEC. Полные SysEx строки в log велики — анализировать только декодированные requests из JSON.

Модель chip_reset возвращает CPU к app boot state и **не исполняет настоящий ROM/SPL, выбирающий update record**. Поэтому успешный staging не доказывает переход в loader, запись новой app, восстановление после обрыва питания и запуск новой firmware. Для end-to-end нужен отдельный boot/loader harness либо runner с этой фазой. На этой границе текущая проверка явно остановлена.

### LCD и физическая граница

Runner model знает window/pixel/inversion/display_on и частично 36/3A. Аналоговые porch/VCOM/power/gamma игнорируются. JEDEC switch меняет ID в SPI0, **не тип LCD**. Поэтому сменой ID можно доказать gate Felucca/MODFM1, но нельзя воспроизвести исчезновение красного, блеклость, предел LCD SPI clock и панельный blank screen. Для этого нужны реальные панели, scope/logic analyzer при необходимости и visual RGB test.

Ниже — историческое описание возможностей и первого блокера; его отсутствие runner уже снято.

## fm1-emu: эмуляция машинного кода

Подтверждено по исходникам, не только README:

- `crates/fm1-core/src/lib.rs`: CPU interpreter, ISA decode, registers, ветвления, memory bus.
- `crates/fm1-soc/src/fwsc.rs` и `crates/fm1-emu/src/main.rs:327`: загрузка оригинального FWSC, decrypt XIP, app entry и boot parameters.
- `crates/fm1-soc/src/spiflash.rs:41`: `FlashPart::jedec` возвращает [85,60,14] либо [B3,60,14]; `transfer` (:165) отвечает на 9F. CLI main.rs:27 поддерживает `--flash-chip p25q80|uc25hq80`. Это модель SPI NOR, с командами чтения/записи/status и памятью 1 MiB.
- Есть breakpoints, RAM dumps, watchpoints, flash-command trace; браузер использует тот же SoC/CPU через WASM. README заявляет успешный запуск V13/V15/V16; это результат upstream, не лабораторный прогон наших файлов.

Существенные ограничения модели:

1. Erase/program мгновенные, status не показывает реальный busy. Не моделируются все реальные protection/QE/timing различия чипов. Успех теста не доказывает аппаратную безопасность.
2. `--fwsc` начинает с приложения и синтезирует boot info; **package SPL и ROM при таком старте не исполняются**. Для гипотезы SPL нужен отдельный boot harness с соответствующим входным состоянием.
3. Модель может подставлять собственный default patch bank в отсутствующие persistent данные. Сравнение должно использовать одинаковый initial flash и фиксировать эти defaults.

## Отдельный Felucca web/emu

`upstream/Felucca/web/emu/build.sh` вызывает Emscripten для `felucca_web.c`; source firmware включается напрямую. `felucca_web.c:202` определяет `fl_jedec_ram() { return 0x856014u; }`. NOR writes эмулируются на уровне C-хранилища. Это полезно для storage logic, но оно **не запускает оригинальный pi32v2 app.bin**, не тестирует реальный SPI driver и в текущем виде не переключает JEDEC ID через модель SPI. Изменение его заглушки тоже не проверит скомпилированный Baud Girl.

## Реальный блокер этого прохода

Python/Node/Git доступны; Rust/Cargo и PI32 toolchain не найдены в PATH и проверенных типовых каталогах. В локальном fm1-emu нет готового runner .exe или собранного fm1_web.wasm. Скачивания запрещены текущим заданием, поэтому полноценный запуск не выполнен. Не путать выполненный `check_felucca_predicate.py` с этим запуском.

Конкретное устранение: предоставить локальный Windows headless `fm1-emu.exe` с provenance/version либо офлайн Rust toolchain + std. Headless `fm1-emu`, `fm1-soc`, `fm1-core`, `fm1-isa` имеют только взаимные path dependencies; GUI/audio crates для этого не нужны. При сборке лучше вынести копии этих 4 crates в отдельный output workspace, чтобы Cargo не пытался разрешать зависимости остальных members исходного workspace. Vendor PI32 compiler для **запуска** этого эмулятора не нужен.

## Готовый безопасный эксперимент (после появления runner)

Ниже — команды только эмулятора, без доступа к устройству. Имя executable условное; сейчас его нет.

```powershell
fm1-emu.exe --fwsc "firmware/FM-1+VA-102.fwsc" --flash-chip p25q80 --ms 5000 --break-pc 0x01C00500 --dump 0x01C225CC 1
fm1-emu.exe --fwsc "firmware/FM-1+VA-102.fwsc" --flash-chip uc25hq80 --ms 5000 --break-pc 0x01C00500 --dump 0x01C225CC 1
```

1. Сначала эталоны Felucca 1.7.0/1.8.2: old/new ID, fresh identical flash, наблюдать flash_ok по адресам BINARY_ANALYSIS.md. Проверить, что модель действительно воспроизводит известный gate.
2. Baud и V15: trace `FM1_FLASH_TRACE`, break в 0x01C00500 и watch 0x01C225CC; сравнить итоговый ID и capacity в 0x01C225C8, прогресс загрузки, обращения к USR/VM. Выходы команд сохранять отдельно в output, не выводить большие traces в чат.
3. Без изменения FWSC временно подменить **только модель ответа 9F** при UC25HQ80 на Puya и сравнить с честным B36014. Это причинный тест ID-гипотезы, а не аппаратный способ адаптации.
4. Если расхождение найдено, проследить потребителей ID до первой расходящейся ветки. После доказательства — сделать патч только derived app, статически проверить branch targets/CRC, затем повторить честный B36014 тест без spoof.
5. Проверка сохранения требует операции save в самой виртуальной firmware, перезапуска модели с её отдельным flash backing и сверки изменённых секторов с разрешённым layout. Загрузки до экрана недостаточно.

До изменения реального устройства нужны аппаратные read-only dump/status/JEDEC/config и проверенный способ восстановления. Они не требуются, чтобы начать пункты 1–3 в CPU-эмуляторе.
