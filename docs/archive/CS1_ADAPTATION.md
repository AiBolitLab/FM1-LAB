> Historical laboratory report. Read ../../README.md and ../COMPATIBILITY.md first.
> Paths refer to the reconstructed lab layout, not files shipped in this repository.
> Earlier status sections may have been superseded by CS1_ADAPTATION.md.

# CS-1: первая source-адаптация двух SPI NOR, 2026-12-10

## Фактически полученный результат

Собраны оригинальный baseline и производный FWSC CS-1 0.3.4. Baseline **побайтно равен опубликованному оригиналу**. Исполнение pi32v2 в предоставленном fm1-live 0.5.1 подтвердило устранение UC admission defect в приложении, recovery и RAM-loader. Физических устройств и OS USB/MIDI transport не было. Остальные проекты не изменялись.

| Артефакт в `output/cs1-stage4/release/` | Размер | SHA-256 |
|---|---:|---|
| `cs1-0.3.4-baseline.fwsc` | 610113 | `25179bef57f6136a36071647bbca6d6b82f718042d8ca6ccb5b13d1c9051110c` |
| `cs1-0.3.4-dual-nor.fwsc` | 610138 | `82d506e454a4968c98d544a6c7f057dc68dd9347e3d10c19305ea3efee51bd45` |

Также сохранены минимальный `cs1-dual-nor.patch`, полные соответствующие исходники `cs1-0.3.4-dual-nor-source.zip`, GPL LICENSE, LICENSING, исходные asset notices внутри source ZIP, SDK-reference notices с полным Apache-2.0 и `SHA256SUMS.txt`. Название файла отличает адаптацию; VERSION=0.3.4 и package identity=FM-1_950 сохранены. Это лабораторная производная, не новый официальный release.

## Среда и точное воспроизведение baseline

- Исходник: `upstream/CS-1`, commit `5dce8fadd3aa86cf47a3290289ee1c10b7c102e4`; оригинальный git status после работы пустой. Источники скопированы через `git archive` в `output/cs1-stage4/{baseline,adapted}`. Сборка не пишет в upstream/web.
- Существующий WSL2 `Ubuntu-24.04`, Linux x86_64, Python 3.12. Лаборатория доступна по `/mnt/c/FM1-LAB`. Docker не установлен и не нужен. Системных установок и sudo не было.
- Официальный URL из `tools/get_toolchain.sh`: `https://pkgman.jieliapp.com/s/linux-toolchain`. Наблюдавшийся redirect: `https://jl-update.oss-cn-shenzhen.aliyuncs.com/jieli-linux-toolchains-20260730.1.tar.xz`. Архив 26027508 bytes; лабораторный SHA pin `a1545cddbc451a06bac43eb5cd96d831470c42a97c5c0b1f98879a20fc7647bd`; upstream-скрипт собственного checksum не содержит. Полученный pi32v2 clang сообщает **4.0.1**. Архив и распакованные файлы сохранены в `output/cs1-stage4/deps/`.
- SDK: **AC79NN_SDK_V1.2.1_2023-12-13**, как требует build.py. Сборке нужны только `uboot.boot`, `cfg_tool.bin`, `cfg/eq_cfg_hw.bin`. Все три уже находились в опубликованном локальном пакете; извлечены из ранее распакованного CS-1 и **каждый совпал с SDK_SHA256 проекта**. Полный SDK checkout не скачивался и не нужен этой сборке. Hash/provenance в `output/cs1-stage4/provenance.json`.
- Обёртка build.sh проверяет Pillow, но фактический `tools/build.py` не использует его и собирает committed generated assets. Выполнен непосредственно build.py; Pillow не установлен как ненужная зависимость. GCC в WSL имеется; сторонние host-компиляторы не понадобились.
- Сборочные логи: `baseline-build.log`, `adapted-build.log`. Оригинал app=82800 bytes, loader=8236; адаптация app=82832, loader=8260. `.ram_text` обеих app: 945 instructions, RAM-only calls. App RAM .data+.bss=34176/98304; pool=285228/344064. Loader base RAM `0x01C0A800`, новый bss end `0x01C0F420`, внутри linker LDR region `0x14000`, ниже собственных stacks `0x01C70000/0x01C72000`.

Первая попытка доступа к WSL в sandbox получила E_ACCESSDENIED; тот же существующий WSL запущен через разрешённый доступ вне sandbox. Это не административная установка. Пробный запрос двух SDK raw URL не дал используемых файлов; никаких скачанных SDK blobs в сборку не вошло. Все фактические SDK входы локальные и проверены проектными hashes.

## Минимальный патч и границы

`firmware/hal/fm1_flash.h`: `fl_jedec_known(uint32_t)` допускает только `0x856014` и `0xB36014`. Три прежних сравнения заменены вызовом helper:

| Компонент / функция | Source path | Compiled ID policy |
|---|---|---|
| app / `fm1_cstart` | `firmware/src/platform.c:436` | baseline XIP `0x02007E2A`; adapted XIP `0x02007E3E` (UC), `0x02007E4C` (Puya) |
| recovery / `recovery_main`, inlined в `fm1_cstart` | `firmware/src/recovery.c:59` | baseline XIP `0x02007D4C`; adapted XIP `0x02007D4C` (UC), `0x02007D5A` (Puya) |
| RAM-loader / `ldr_flash_known`, inlined в `ldr_main` / `ldr_pass` | `firmware/loader/loader.c:74` | baseline RAM `0x01C0B98E`; adapted RAM `0x01C0B992` (UC), `0x01C0B99E` (Puya) |

Здесь XIP base=`0x02000000`, соответствующий flash base=`0x4000`; RAM-loader offsets считаются от `0x01C0A800`. Это адреса двух конкретных сборок, не offsets универсального патчера. Disassembly в `baseline/build/cs1.dis`, `adapted/build/cs1.dis`, `*/build/loader/loader.dis`; ELF symbols в `*-symbols.json`.

Изменены только четыре указанных файла. `fl_jedec_ram`, SPI команды, тайминги, SPL/ROM, CRC, package validation, memory guards, flash key, range/size проверки не менялись. Flash head `[0,0x4000)` побайтно одинаков; SDK config, EQ и region descriptors после app slot также одинаковы. `LDR_APP_HI=0x93000` сохранён. Другие firmware/layout этим результатом не аттестованы.

## Сравнительные CPU-испытания сохранения

Результаты: `output/cs1-stage4/tests/persistence-summary.json`; каждый case сохраняет command/env/hash, RAM, исходную/изменённую/cold flash, лог и PNG. Начальная flash внутри каждой пары чипов побайтно одинакова; user regions одинаковы во всех четырёх случаях. `--midi none`, никаких физических портов.

Сценарий: чистый boot → в 1800 ms OCT+ (button 1), release 1900 → SAVE в 2400/release 2500 → SAVE в 2900/release 3000 → ждать до 6500 ms → новый процесс с той же backing flash, без нажатий. OCT+ меняет `settings_t.oct_plus2` с 2 на 3. Два SAVE сохраняют исходный звук в **U01**: magic A7, tone indices 04/05, layout 1. После холодного старта проверяются все 181 bytes настроек и все 4096 bytes банка, а не только картинка.

| Firmware | JEDEC | OCT boot → edit → cold | U01 после cold | Изменённые flash sectors |
|---|---|---|---|---|
| baseline | 856014 | 2 → 3 → 3 | восстановлен, весь банк равен | 0x98000, 0xFC000 |
| baseline | B36014 | 2 → 3 → 2 | отсутствует; изменение было только в RAM | нет |
| adapted | 856014 | 2 → 3 → 3 | восстановлен, весь банк равен | 0x98000, 0xFC000 |
| adapted | B36014 | 2 → 3 → 3 | восстановлен, весь банк равен | 0x98000, 0xFC000 |

RAM addresses обеих сборок совпали; точные значения в symbol JSON. `set`=181 bytes, `bank`=4096. В положительных cases flash settings header DNGY/length/CRC32 проверен независимо; payload равен RAM set. Bank flash равен RAM bank. Положительные user regions **побайтно равны во всех трёх cases**. По полному byte diff вне двух разрешённых секторов изменений нет; cold boot не меняет flash. Logs: два sector erase и 18 page programs в каждом положительном edit; baseline/UC — ноль erase/program. CPU fault/unknown instruction не обнаружены.

## Normal OTA, recovery и staging

`admission-summary.json`: 8 cases (две сборки × два ID × normal/recovery). Recovery реально выбран удержанием OCT- от 0 до 1000 ms: RAM `recovery_active=1`, normal=0. Оригинал/UC отвечает на identity, но не делает ни одного package read; остальные три пары запрашивают logical 0/512 bytes и в normal, и в recovery. Сам вход не пишет flash.

`staging-summary.json`: тот же набор из 8 cases. Target — **собранный adapted CS-1**, не другая firmware. Один найденный USB transcript повторён без изменений во всех cases. В шести положительных cases:

- 19 package/read requests включая finish-check logical `0xE0000000`;
- staging loader payload в flash `0xE0020` совпадает с `adapted/build/loader/ota.bin[32:]`, 6950 bytes;
- update record по flash `0xE4F00`, CRC16 по bytes `[2:80]` верен;
- byte diff ограничен `[0xE0000,0xE5000)`, реально изменились sectors 0xE0000/0xE1000/0xE4000.

В обоих baseline/UC cases package reads и изменения flash отсутствуют. Все подробности и transcript в tests. **Это staging, не завершённая установка.** `chip_reset` данного runner снова входит в saved app entry; реальный ROM/SPL, выбирающий update record, этим не исполняется.

## RAM-loader: отдельный исполняемый тест

`tools/cs1_loader_probe.{S,c,ld}` — тестовый вход, который копирует **точный собранный loader.bin** в RAM `0x01C0A800` и вызывает его исходный crt0. Не меняет эмулятор, JEDEC или loader. Тестовые пакеты `*/build/loader-probe/TEST-ONLY.fwsc` не находятся среди готовых release FWSC.

`loader-summary.json`: четыре cases. Побайтное равенство RAM коду loader.bin подтверждено у каждого. Существующий внутренний USB host отвечает на запросы logical 0/512, 0x200/512, 0x4400/32: это header/list и проверка ключа app. Затем оригинал/Puya и адаптация/оба ID запрашивают logical **0x400/512**, то есть переходят за `ldr_flash_known` к чтению flash head пакета. Оригинал/UC останавливается после 0x4400. Flash во всех четырёх bounded probes не меняется.

Это CPU-доказательство устранения **самостоятельного loader admission gate**, но не проверка sector rewrite, итоговой CRC всего обновления или реального запуска loader из SPL. Полная перезапись требует дальнейшего отдельного harness/сценария; стенд не разрабатывался и не пересобирался. Recovery требует целого app: это application-level rescue, а не независимый boot bank. Вход в mask-ROM UBOOT присутствует в исходниках, но его ROM/physical USB recovery данным запуском не квалифицирован.

## Неизвестный JEDEC: отдельная проверка

CLI 0.5.1 поддерживает только p25q80/uc25hq80. Без подмены ID, патча firmware или эмулятора нельзя объявить проведённым полный boot третьего чипа. Вместо этого `tools/cs1_policy_probe.c` включает **тот же адаптированный header**, читает volatile ID inputs и выполняется как pi32v2 binary в fm1-emu. Результат в RAM `0x01C70000`: `[1,1,0,0,0,0,0,0]`, completion marker `0x43533134`.

Inputs: 856014, B36014, 000000, FFFFFF, EB6014, 856015, B36015, B36013. Известные допущены, все отрицательные отклонены. `policy-probe/probe.dis` содержит реальные comparisons; compile-time folding предотвращён volatile. Никакой flash driver не вызывается. Все три compiled gate проверены статически, что используют двух-ID условие. Это исполняемая unit-проверка общей policy, **не full-app unknown-chip case**. Прежнее поведение loader с удалением update records при неизвестном chip не изменялось.

## Проверки пакета, исходников и повторение без LLM

`python tools/cs1_audit.py` повторно проверяет сохранённые факты без CPU reruns: baseline equality, FWSC header/list/member CRC, app CRC, SPL/header/key blob CRC, loader decompression CRC, неизменность flash head/config tail, точный список изменённых source files, persistence payload/CRC/cold equality, OTA/recovery/staging/loader матрицы и CPU policy probe. Итог — `output/cs1-stage4/acceptance.json`; manifests — `output/unpacked/cs1-0.3.4-{baseline,dual-nor}/manifest.json`.

Из PowerShell в `C:\FM1-LAB` одна команда пересобирает и повторяет серию **в новом каталоге**:

```powershell
powershell -ExecutionPolicy Bypass -File tools/cs1_reproduce.ps1 -Destination output/cs1-stage4/replay-001
```

Имя destination должно отсутствовать. Скрипт отказывает при существующей destination, проверяет exit codes, не вызывает installer и не обращается к физическим портам. Сборочные inputs фиксированы в `output/cs1-stage4/`; только отсутствующий toolchain archive может скачиваться с закреплённого официального URL с проверкой лабораторного SHA pin. Исходники/SDK повторно используются. Если working copies ещё не созданы, `cs1_prepare.py` получает их из имеющегося commit и extracts SDK из уже имеющейся распаковки.

Отдельные команды, фактически выполненные в этом проходе:

```powershell
python tools/cs1_prepare.py
wsl -d Ubuntu-24.04 -- bash /mnt/c/FM1-LAB/tools/cs1_build.sh
wsl -d Ubuntu-24.04 -- bash /mnt/c/FM1-LAB/tools/cs1_policy_build.sh
wsl -d Ubuntu-24.04 -- bash /mnt/c/FM1-LAB/tools/cs1_loader_build.sh
tools/emulator/fm1-emu.exe --bin output/cs1-stage4/policy-probe/probe.bin --entry 0x02000000 --steps 2000 --dump 0x01c70000 9
python tools/cs1_virtual_suite.py persistence --destination output/cs1-stage4/tests
python tools/cs1_virtual_suite.py admission --destination output/cs1-stage4/tests
python tools/cs1_virtual_suite.py staging --destination output/cs1-stage4/tests
python tools/cs1_virtual_suite.py loader --destination output/cs1-stage4/tests
python tools/cs1_audit.py
```

Для ручного policy запуска сохранять stdout в `output/cs1-stage4/policy-probe/run.log`, как делает reproduce.ps1. Существующий `tests` повторно для persistence не использовать. Изначальный короткий boot/Puya повторён один раз из-за оптимизированного-out `bank_ok` symbol; скрипт исправлен читать только существующие symbols до завершения основной серии. Остальные уже выполненные исследования/прошивки не прогонялись.

## Переиспользование и следующий шаг

Переиспользуются: git-archive source isolation, JieLi toolchain/три hash-pinned SDK blobs при совпадении требований проекта, общий allowlist helper, обязательный поиск **всех** app/recovery/loader/host gates, exact-baseline check, cold persistence byte diff, внутренний USB transcript и независимый loader admission probe. Mini-Tone/MAKU имеют другой охват gates и иную семантику storage; ORBIT — общий macro; ZEN-1 — ещё host rescue policy. Их source сейчас не менялся. Адреса, user regions, loader boundaries и UI сценарий CS-1 переносить автоматически нельзя.

Завершены критерии: рабочая компиляция, точный baseline, минимальный source-патч, готовый производный FWSC, фактическое сравнение на обоих ID, исправление UC при сохранении Puya, автоматизированный рецепт и сохранение notices. Ограничения приёмки явно остаются: полный ROM/SPL→loader→rewrite→new-app маршрут, full-app неизвестный virtual chip и физические flash/LCD. На реальный синтезатор ничего не подключалось и не прошивалось. Следующий разрешённый шаг может быть только отдельной квалификацией этих границ; остальные проекты и универсальный патчер этим этапом не начаты.
