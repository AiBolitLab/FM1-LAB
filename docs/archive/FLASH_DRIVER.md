> Historical laboratory report. Read ../../README.md and ../COMPATIBILITY.md first.
> Paths refer to the reconstructed lab layout, not files shipped in this repository.
> Earlier status sections may have been superseded by CS1_ADAPTATION.md.

# Flash: механизмы и границы выводов

## Исполняемое подтверждение CS-1, 2026-12-10

После третьего прохода выполнен отдельный согласованный этап: `research/CS1_ADAPTATION.md`. Оригинал собран побайтно идентично; source helper исправил все app/recovery/RAM-loader gates. CPU baseline/adapted × оба ID подтвердили save/cold bank+settings и отдельный update admission; normal/recovery staging проверен по payload/CRC/range. Прямой запуск точного RAM-loader доказал проход его gate на UC после исправления. Готовый FWSC/patch/source/notices: `output/cs1-stage4/release/`; доказательства `acceptance.json`, `tests/`. Full ROM/SPL update и full-app unknown-chip case не заявлены. Остальные шесть проектов по-прежнему source/static-only.

## Третий проход: семь legacy-проектов, 2026-12-09

**Результат:** в выбранных семи проектах установлен **один общий source-level механизм отказа для UC**: admission policy принимает `0x856014`, но не `0xB36014`. Найдены три формы размещения политики: app/persist; несколько независимых app/recovery/loader проверок; общий board macro. У двух проектов есть ещё независимая host-rescue проверка того же ID. Это не семь разных SPI-драйверных дефектов. Другие причины не исключены; выполнение этих семи firmware на UC в этом проходе не проверялось.

`research/catalog.json` и `legacy_candidates.csv` — только сигнал отбора. Все семь имеют catalog `chip=old`; вывод ниже основан на исходниках HEAD и имеющихся каталоговых тегах, а для CS-1 дополнительно на статическом декодировании локального FWSC. **И** — исходники; **А** — статический машинный код; **М** — исполнение машинного кода; **Ф** — физическое устройство. В этой серии М/Ф отсутствуют у всех семи.

### Семейства и охват исправления

Все пути таблицы относительно `upstream/<repo>/`. Номера строк относятся к HEAD из `output/legacy/audit.json`.

| Проект / каталоговая версия | Родительская платформа | Проверки и последствия на UC по исходникам | Необходимый охват исправления; доказательство |
|---|---|---|---|
| ZEN-1 1.2 (`zen-1`) | FuMi-1 1.0.3 `8282ef9`; платформа FoMni `b81eb6b` → X0X/Felucca | `firmware/src/app/main_fm1.c:256`: old-only `flash_ok`; `plat_fm1.c:100,115` блокирует load/save; journal read/program/erase также gated. OTA в safe и normal mode требует flash_ok | Общий допуск app/persistent/journal + отдельный `tools/fm1_rescue.py:245` (проверяет key/type/ID). И |
| Fart Machine One 1.1.0 (`Fart-Machine-One`) | FoMni `405ef41` → X0X/Felucca | `main_fm1.c:251`; `plat_fm1.c:87–88`: load/save отказ; OTA в safe/normal mode gated | Та же форма, что ZEN; отдельная host-rescue проверка `tools/fm1_rescue.py:245`. И |
| CS-1 catalog 2026.10.22; локальный source VERSION **0.3.4** | Dinghy template; Felucca/SLOOP HAL/update; FM-106 — отдельные заимствования, не иной flash stack | `firmware/src/platform.c:436`, `recovery.c:59`, `firmware/loader/loader.c:74`: три old-only gate. Settings/bank load/save требуют flash_ok; normal OTA тоже | Изменить общую ID-policy и **все три входа** по образцу Clipper, сохранить range/CRC guards. И + А; лучший первый кандидат |
| Golana 1.3 | Прямой Felucca fork; история содержит Felucca 1.5.1; rescue по Dinghy | `firmware/src/project.c:1073` в persist_boot; `main.c:345` отдельный rescue gate. Persistent/autosave и normal/rescue OTA gated | App persist + rescue, не одна замена literal. Отдельный loader ID gate не найден. И |
| ORBIT 1.0.1B (`orbit`) | SLOOP 2.3 snapshot `d691ba7`, затем интеграции 2.4.1/2.5/2.6; база Felucca | `firmware/hal/fm1_flash_map.h:21` FM-1 `FL_JEDEC_OK` old-only; project.c:876, recovery.c:72, loader.c:87 используют macro | Один source-policy helper охватывает три compiled gate. Ветка SMK37 допускает также **EB6014**, это не UC **B36014**. И |
| Mini-Tone 1.0.5 | Felucca 1.5; отдельные SLOOP-заимствования не меняют происхождение flash layer | `firmware/src/project.c:1427` persist_boot, early return; `main.c:251–252` OTA gated. `project.c:1089` save-wrapper без flash_ok возвращает 0 | App admission по образцу Felucca; success-like return в RAM-only режиме нельзя считать сохранением. Отдельный loader ID gate не найден. И |
| MAKU 1.0 (`maku`) | Прямой модифицированный Felucca, точный исходный release не закреплён | `firmware/src/project.c:997` persist_boot; `main.c:254–255` OTA gated; maku_fav_store:956/961 отказывает без flash_ok | App admission; проверять **likes**, не сохранение мира: новый мир при boot — замысел MAKU. Отдельный loader ID gate не найден. И |

**Родословная подтверждена** README/LICENSING и локальной историей: ZEN `docs/upstream.md:7–11`; Fart `docs/build-versions.json` foundation_commit; CS-1 `LICENSING.md:11–16`; Golana `README.md:31,104`; Mini-Tone `README.md:80`; ORBIT `README.md:169`; MAKU `LICENSING.md:3`. Это декларации происхождения и структурное совпадение, не утверждение побайтной идентичности всей платформы.

Тело `fl_jedec_ram(void)` у **всех семи HEAD одинаково** после удаления комментариев/пробелов; SHA-256 начинается `0a0a5500203c0854` (полный hash и bodies в audit.json). Это совпадение **чтения ID**, не доказательство одинаковости всего драйвера, timings, QE/protection и физической работоспособности записи.

### Сопоставление с уже исследованными исправлениями

- Mini-Tone/MAKU и normal persist Golana повторяют **форму Felucca**: ID решает доступ к storage и OTA, хотя CPU/app может работать. Felucca f4cbb6a2 расширяет allowlist; Melodee уже допускает оба ID. Переносится принцип, не бинарный offset.
- CS-1 и ORBIT требуют охвата **app + recovery + RAM loader**, как исправленный Clipper 1.3.1. У ORBIT политика уже общая, у CS-1 три literal. Golana имеет отдельный rescue. В loader CS-1 `ldr_core.c:123` проверка предшествует erase-loop: app-only изменение не открывает полный маршрут обновления.
- ZEN/Fart наследуют FoMni-политику, включая отдельный host rescue. Исправление firmware не меняет `fm1_rescue.py`; key `980F` и type `3` должны сохраняться в любых будущих изменениях этого инструмента. В их loader отдельный ID allowlist не найден; заглушки ota_erase/prog не являются фактическим запретом записи loader — используются ldr_erase/prog.
- MODFM1 u65→1.66 — ранее исполненный пример устранения save-отказа через обновление foundation. Отсутствующий fm1-base не позволяет объявить эти семь платформ тождественными ему. BEETLE показывает ещё **свежесть/повтор probe** (1.9), но аналогичный независимый дефект у выбранных семи не установлен. Нельзя автоматически переносить его диагноз на них.

**Ортогональные ограничения:** FWSC/package checks, CRC, chip key, layout и разрешённые диапазоны не отменяются расширением ID. CS-1 settings=`0xFC000`, bank=`0x98000` (4 KiB); wrappers разрешают только OTA и эти секторы, settings ограничены 256 bytes и CRC. MAKU likes — A/B `0xE5000/0xE6000`; не переносить туда чужой layout. В рассмотренных RAM loader `LDR_APP_HI=0x93000`; это ограничение пути обновления, а не новый дефект UC. Full-size stock/Baud нельзя считать допустимыми только из-за поддержки ID. LCD — отдельная известная ось; в этом ограниченном проходе не исследована, каталоговая метка flash ничего о ней не доказывает.

### Версии, доступность, пересборка

| Проект | Проверенный ref (короткий commit) | Локальный готовый firmware | Исходники / лицензия / пересборка |
|---|---|---|---|
| ZEN-1 | v1.2 = HEAD `ec9295233ea6` | Не найден; ссылка/hash в каталоге | Source есть; GPL-3.0-only; build.sh + tools/build.py. Дополнительный blocker platform guard: объектов FoMni `b81eb6b` и installer `6c32623` в clone нет |
| Fart | V1.1.0 = HEAD `5e49a216c18c` | Не найден; каталог заявляет package | Source есть; GPL-3.0-only; build scripts; docs/build-versions.json закрепляет compiler/SDK hashes |
| CS-1 | HEAD `5dce8fadd3aa`; каталог source/main без immutable tag | **Есть**, cs1.fwsc; SHA совпадает с каталогом | Source есть; GPL-3.0-only; build scripts; source и local binary добавлены текущим commit, воспроизводимость сборки не проверена |
| Golana | golana-v1.3 `472914d794fb`; HEAD `dbae4640fd28` | Не найден; каталог заявляет package | Source есть; GPL-3.0-only; build scripts; old-only gate подтверждён и в tag, и HEAD |
| ORBIT | v1.0.1B = HEAD `1dbb77d61236` | Не найден; каталог заявляет package | Source есть; GPL-3.0-only, отдельные asset notices/rights в LICENSING/README; build scripts |
| Mini-Tone | minitone-1.0.5 = HEAD `6803c6c29e34` | Не найден; каталог заявляет package | Source есть; GPL-3.0-only и notices компонентов; build scripts |
| MAKU | maku-v1.0 `5671198f1989`; HEAD `fa6d95aa4c28` | Не найден; каталог заявляет package | Source есть; GPL-3.0-only; build scripts; old-only gate подтверждён и в tag, и HEAD |

«Не найден» означает отсутствие tracked `.fwsc/.bin/.elf/.zip` в локальном clone (первичная inventory также проверяла архивы tar/gz); не утверждение отсутствия release в интернете. Ничего не скачивалось. Все пересборки **в принципе предусмотрены исходниками**, но **не выполнены**: нужен JieLi pi32v2 Linux toolchain и AC79 SDK, при Windows обычно Docker/WSL. В CS-1 build.py закреплены SDK file hashes; без этих зависимостей нельзя обещать воспроизводимый package. GPL-метка проекта не заменяет notices SDK/fonts/assets.

### Почему первым CS-1; точные бинарные точки

Локальный `upstream/CS-1/web/site/firmware/cs1.fwsc`: **610113 bytes**, SHA-256 `25179bef57f6136a36071647bbca6d6b82f718042d8ca6ccb5b13d1c9051110c`, catalog hash совпадает; identity `FM-1_950`; CRC app и updater прошли существующий parser. Source VERSION=0.3.4 отличается от календарной catalog version — обе сохранены, не смешаны.

| Компонент / система координат | Статическая точка | Декодированный смысл |
|---|---|---|
| xip.bin, XIP base `0x02000000` | `0x02007D4C` (offset `0x7D4C`) | После indirect call: R2=856014; R1=1; predicate R0!=R2 обнуляет R1; byte store gate |
| xip.bin, XIP | `0x02007E2A` (offset `0x7E2A`) | Та же семантика comparison→boolean→store; два app sites согласуются с normal/recovery source |
| updater.ram.bin, **RAM** base `0x01C0A800` | `0x01C0B98E` (offset `0x118E`) | После call R1=856014; при R0!=R1 branch; source ldr_flash_known запрещает путь до erase |

Native `fm1-emu --list` подтверждает инструкции, **CPU не исполнялся**. Его listing принимает только XIP-base: RAM-файл в сохранённом listing временно показан от `0x02000000` (точка `0x0200118E`), реальный адрес выше. Не переносить rebased адрес в патч. Поиск halfword-кандидатов сам не доказывает достижимость; нет полной CFG, symbol map или воспроизводимой сборки. Связь со source дополнительно подкрепляется тремя gate и package commit, но не заявлена как доказанное точное отображение всех функций.

Кандидат выбран по **проверяемому исходному артефакту + полным исходникам + небольшим именованным settings/bank + охвату трёх уровней**, а не по обещанию простейшего literal patch. Будущий эксперимент: получить/использовать закреплённый compiler и SDK, воспроизвести baseline, в отдельной копии source ввести двух-ID helper для трёх входов; не менять ROM/SPL, opcode/ranges/CRC и не spoof глобальный JEDEC. Затем только CS-1: baseline/derived × два ID, settings и bank edit→save→cold readback, diff разрешённых секторов, normal/recovery/staging/loader отдельно. Не считать staging успешной установкой. Сейчас blocker для такого source-патча — **непроверенная воспроизводимая toolchain/SDK сборка**, а не отсутствие адреса проверки. Патч не создан; физическая совместимость не установлена.

### Автоматическое распознавание: границы

1. Source: отделять production от web/tests, находить literal/helper и compile-time board branch, прослеживать flash_ok к load/save/OTA и независимым recovery/loader/host. Собранные сигнатуры охватывают все семь; это не автоматическое доказательство полного отказа firmware.
2. Binary: существующая распаковка → app и RAM loader отдельно → decode boundary/call-return → сравнение с ID → boolean/branch → storage/OTA consumer. CS-1 показывает узнаваемые **семантические** формы даже в разных регистрах и разных компонентах. Нужны normalized CFG/function fingerprints и отрицательные контроли на уже исправленных прошивках; literal bytes или отсутствие B36014 недостаточны.
3. До переноса патча обязательны точный hash/version, layout/CRC и все gate, место для новых инструкций/relocation, затем ограниченная CPU-проверка. Автодетектор реалистичен как evidence/risk classifier, **универсальный безопасный autopatcher пока не доказан**. Семь проектов не требуют гипотезы общего bootloader spoof: явная allowlist дешевле, локальнее и проверяема по исходникам.

Воспроизводимость: `python tools/classify_legacy.py` → `output/legacy/audit.json` (pins, tag/HEAD gates, binary hashes, source-reader fingerprints); `python tools/inspect_cs1_gates.py` → `output/legacy/cs1-gates.json`, короткие native listings и производная распаковка `output/unpacked/cs1/`. Скрипты не обращаются к устройствам/сети и не запускают CPU. Оригиналы не изменены. Ограниченный проход завершён; остальные прежние направления ниже оставлены как контекст, не как выполненные сейчас действия.

## Второй проход: обобщение адаптаций

Эксперименты отделили ёмкость/команды от admission policy. Felucca 1.7.0 и MODFM1 u65 действительно запрещают запись на UC при нормальной загрузке. В Felucca 1.8.2+ и MODFM1 1.66 тот же сценарий пишет и восстанавливает данные на обоих ID. V15/Baud тоже проходят выбранный save/restart без ID-патча. V16 выполняет NOR writes на обоих ID, но конкретное изменённое UI-значение не подтверждено.

Дополнительные checkout и их границы:

- **MODFM1 1.66**, `prebuilt/modfm1-1.66/README.md`: обновлён fm1-base **0a31f39**, старый был 2d8ed74. Внешнего fm1-base source в checkout нет: upstream declaration нельзя подменять анализом отсутствующего driver. Но обе локальные compiled версии исполнены; различие u65/1.66 в NOR SAVE подтверждено машинным кодом. Сам разработчик явно пишет, что 1.66 на физических FM-1 ещё не запускал. Ошибочно выдавать этот prerelease за hardware-certified.
- **Clipper 1.3.1**, commit **7bc15a9**, `firmware/hal/fm1_flash_id.h`: единый `FL_JEDEC_OK` используется `project.c:1100`, `recovery.c:59`, `loader/loader.c:74`. Это исправление трёх независимых входов, а не только app persist_boot. Старые/неизвестные ID не подменяются. В этом checkout LCD init остаётся минимальной — flash release не закрывает проблему панели.
- **BEETLE 1.8.3 / текущий source 1.9**: общая двух-ID policy в header; app проверяет ID на stopped write path, loader отдельно до первой записи. В 1.9 `beetle_nor_id_refresh_for_ota` дважды читает ID после остановки audio/LCD и отменяет устаревший отрицательный cache только при двух совпавших допустимых ID. Это исправление состояния/арбитража SPI, не расширение opcode driver. `docs/V1.8.3-UC25HQ80-DUAL-FLASH.md` прямо отмечает, что в BEETLE 1.8.2 активного Puya-only gate не было: нельзя переносить чужую причину на этот релиз. Физическая проверка нового loader автором не заявлена как завершённая.

BEETLE 1.9 также явно ограничивает app-only update образом до 0x93000 и отказывает более крупному V16. Это **ограничение layout/update route**, независимо от типа flash; новое разрешение ID не должно снимать такие проверки. В данной лаборатории этот сценарий проверен исходниками, не CPU replay BEETLE.

Общий процесс исправления: установить фактический ID → локализовать каждый writer/stager/recovery gate → разрешить известные 1 MiB parts → сохранить проверки range/CRC/ownership → синхронизировать LCD/audio/SPI перед JEDEC → отдельно проверить LCD initialization и целевой update layout. Универсальная подмена 9F сейчас не нужна: для доказанных старых gates уже существуют исправленные releases, а подмена не решает display и layout и может выбрать неправильный manufacturer-specific protection path.

## Felucca / Melodee

Архивы Felucca содержат `firmware/bsp/chip/fm1_flash.h`, отсутствующий в рабочем checkout: `firmware/bsp` там git submodule без содержимого. Нужный header уже получен **из локальных архивов**, повторное клонирование не требуется. Header SHA одинаков в 1.7.0/1.8.2/1.8.4; его code и notices сохранены в source-excerpts.

`fl_jedec_ram`: сохранить SFC/SPI config; дождаться cache/SFC idle; отключить XIP; передать владение выводами SPI0/GPIO; PD0 low; передать 0x9F; прочитать три byte; собрать `(b0<<16)|(b1<<8)|b2`; PD0 high; восстановить SFC. Выполняется из `.ram_text` с отключёнными IRQ. FL_FAR через volatile pointer предотвращает превращение вызова в недостижимый relative RAM call. Это объясняет, почему замена API на уровне загрузчика не перехватит его автоматически.

В Melodee `firmware/hal/fm1_flash.h:149` та же базовая схема; `firmware/src/project.c:1441` разрешает 856014 и B36014. Операции записи используют 06 WREN, 02 page-program, 20 4KiB erase; 05 status/WIP polling, 35 второй status. `fl_enter` отказывает для SFC continuous read modes 6/7. Этого ограничения добавление ID не исправляет. Механическая совместимость opcode не доказывает одинаковые QE, protection bits, timing и power-fail поведение реальных чипов.

App admission gate — persist_boot; update loader — отдельный RAM image. Во всех трёх Felucca OTA payload одинаков. Архивные loader.c/ldr_core.c не содержат проверки `fl_jedec_ram`/ID allowlist; реальное разрешение staging/сохранения в app зависит от flash_ok. Не смешивать SPL, OTA updater и приложение.

## SDK / V15 / Baud / V16

Локальный SDK предоставляет symbolized native library, а не полный C driver. Symbol extraction и наблюдения исходных бинарников — BINARY_ANALYSIS.md. У V15/Baud ID накоплен в RAM, затем capacity определяется из третьего byte. SPL и updater также имеют собственные чтения 9F; это самостоятельные точки, и app не обязан использовать bootloader service.

V16 классификатор возвращает 0x100/0x200/0; необходимо проследить потребителей прежде, чем трактовать его как ограничение совместимости. В SDK существуют `flash_write_protect`, `flash_write_protect_init`, `norflash_protect_suspend/resume`, `read_flash_id` — конкретные кандидаты следующего статического прохода. Совпадение команд/байтов между V15/Baud не доказывает остальные vendor driver paths.

## M-Bootloader и M-Flasher

`m-bootloader/rust/src/platform.rs:532` `flash_jedec` передаёт 9F и собирает 3 bytes big-endian. `flash_init` около :483 вычисляет capacity из low byte: exponent 16..24, иначе 0/failure; производителя в этом тесте не фильтрует. Для multi-line read сверяет данные с single-line и понижает ширину при расхождении. `flash_quad` около :508 пытается установить QE (status 35 bit1), используя два варианта записи status.

`m-flasher/src/boards.rs` содержит old-ID и `other_flash: &[0xB36014]`. Это **host identification policy**, а не доказательство машинного изменения stock/Baud. Стадии устройства используют предоставленные flash services; не следует переносить адреса/ABI оттуда в чужое app. В `m-flasher/docs/development.md:99` приведены сообщения пользователей об успешных backup/restore и bootloader на новом чипе и один невыясненный ранний отказ. В этом проходе проверено наличие этих сообщений в локальном тексте, а не сами аппаратные результаты.

## Что не доказано

- Не установлено, что Baud Girl V102 отказывает на UC25HQ80 именно из-за JEDEC gate.
- Не получены datasheets или аппаратные status/QE/SFDP measurements: работа только локальная.
- Нет дампов реальных старой/новой ревизий, поэтому известны package SPL, но не гарантированно установленный на конкретном устройстве SPL и config.
- Никакие операции записи устройств, команды установки bootloader и patch images не создавались.
