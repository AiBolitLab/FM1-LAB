> Historical laboratory report. Read ../../README.md and ../COMPATIBILITY.md first.
> Paths refer to the reconstructed lab layout, not files shipped in this repository.
> Earlier status sections may have been superseded by CS1_ADAPTATION.md.

# Машинный код: подтверждённые фрагменты

Второй проход: полноценное исполнение исходных binaries и native --list подтвердили Felucca gates. Результаты, адрес palette и OTA record — `research/EMULATION.md`, `output/experiments/summary.json`. Описанный ниже самодельный decoder остаётся инструментом первого статического прохода, не заменяет CPU runner.

## Метод и доверие

Обычный objdump без backend pi32v2 непригоден. В PATH не найдены vendor/PI32 objdump/clang; Rust/Cargo также отсутствуют. Вместо скачивания применён `tools/pi32_lab.py`, читающий **локальную** таблицу `fm1-emu/crates/fm1-isa/src/generated_isa.rs`. Он декодирует class/length/операнды и не является независимым авторитетным дизассемблером.

Важное ограничение upstream table: `r_mov_i_l2` содержит constant-zero operand. В лабораторном декодере эта форма разобрана по битам (операнды также описаны в upstream work/derived.yaml); для `if_r_ne_r` / `if_r_eq_r` недостающие регистры извлечены из полей инструкции. Контрольные слова: 4121 → r1=1, 603f → r0=159, 783f → r0=255; crt0 сверялся с архивным assembly. Не считать пустые ops в других классах доказанным полным декодированием. FPU fallback из отдельного upstream fpu.rs не перенесён.

`scan_constants.py` ищет **декодированные immediate operands выбранных MOV forms** на halfword offsets; он не строит полный CFG. В данных тоже бывают инструкции-кандидаты. Факты ниже основаны на непрерывных целевых фрагментах и сопоставлении с source, RAM copy и вызовами, а не только на byte search. Все координаты `app+` относятся к извлечённому app.trim.bin.

## Felucca: persist_boot

| Версия | Начало фрагмента после вызова JEDEC, app+ | ID MOV, app+ | Store flash_ok в RAM |
|---|---|---|---|
| 1.7.0 | 0x31DFE | 856014: 0x31DFE | 0x01C15137 |
| 1.8.2 | 0x32898 | B36014: 0x3289A; 856014: 0x328A8 | 0x01C1519B |
| 1.8.4 | 0x32BE6 | B36014: 0x32BE8; 856014: 0x32BF6 | 0x01C151AC |

XIP address = app+ + 0x02000120. Например old-ID MOV в 1.8.2 находится по 0x020329C8. Байты `c3 ff 14 60 85 00` — **шестибайтовая инструкция r3 = 0x856014**, а не standalone 32-bit literal. Для нового ID `c3 ff 14 60 b3 00`.

Смысл фрагмента 1.8.2:

```text
r0 = результат fl_jedec_ram (предшествующий indirect call)
r1=1; r3=B36014; r2=1
if (r0 != r3) { r2=0 }
r3=856014
if (r0 != r3) { r1=0 }
r0=r1|r2
byte[0x01C1519B]=r0
```

1.7.0 использует одну такую предикатную проверку без OR. За store следует восстановление IRQ и conditional branch при flash_ok==0, соответствующий early return source persist_boot. При отрицательной проверке аппаратные записи из приложения через этот путь не включаются; это не доказывает невозможность исполнения остального приложения.

`check_felucca_predicate.py` исполнил **только этот декодированный фрагмент**, начав с заданного r0 и закончив store; это не CPU/boot simulation. Результаты для 856014/B36014/EB6014/0/FFFFFF:

| Версия | Значения flash_ok |
|---|---|
| 1.7.0 | 1 / 0 / 0 / 0 / 0 |
| 1.8.2, 1.8.4 | 1 / 1 / 0 / 0 / 0 |

Исходный эталон: `f4cbb6a2^..f4cbb6a2`, `firmware/src/project.c::persist_boot`; commit затронул только этот файл. Теги, содержащие его: v1.8.2, v1.8.3, v1.8.4. Изолированная сборка parent/commit отсутствует. Сравнение релизов не заменяет её, но конкретное изменение предиката в имеющихся бинарниках установлено.

Кандидат для исследовательского патча **старой Felucca**: загрузка старого ID app+0x31DFE и предикат app+0x31E06. Замена одного ID лишила бы поддержки старого чипа; расширение OR требует другого объёма/контроля переходов. Для Baud эти адреса неприменимы. Никаких патченных бинарников не создано.

## V15 и Baud Girl: read_flash_id

В `fm1_open/sdk/lib/libfm1_engine.a`, ELF member `engine_startup.S.o`, есть symbol `read_flash_id`, section `.spi_code.fm1_read_flash_id`, size 164. Извлечён `tools/sdk_symbols.py` (stdlib ar+ELF32 reader). Его последовательность 9F, 3 reads, 4B, 4 dummy bytes, 16 UID reads, final shift соответствует функции V15/Baud app+0x84440..0x844C4 (132 байта). Размеры отличаются из-за кодирования calls и loop; тождество SDK bytes не утверждается. Оригинальные vendor C sources norflash в этом checkout не найдены.

V15 и Baud между собой совпадают **точно**:

- app+0x84440..0x844C4: SHA-256 `55ccc61043aa6f13283d2efe01144e923659b275c76d7d16a294ad081a931c8c`;
- app+0x83F40..0x847D4: 2196 байт, SHA-256 `5ef1be9b2baa63acfc628f632efaa2d3eac68749f0515cd134f583b46843c06e`.

Адреса V15/Baud:

| Точка | app+ | XIP storage | Runtime RAM |
|---|---|---|---|
| read_flash_id entry | 0x84440 | 0x02084560 | **0x01C00500** |
| r0=0x9F | 0x84452 | 0x02084572 | **0x01C00512** |
| SPI transmit call | 0x84454 | 0x02084574 | 0x01C00514 |
| r0=0x4B | 0x84480 | 0x020845A0 | 0x01C00540 |
| accumulated ID | — | — | **0x01C225CC** (base 0x01C225B0 +28) |

Вызов в init-пути по app+0x2AA00 (XIP 0x0202AB20) действительно направлен long relative call в RAM 0x01C00500. После него app+0x2AA06 читает младший байт ID, вычитает 16, вызывает helper вычисления степени и сдвигает результат на 16: capacity path зависит от **0x14**, общего для обоих чипов. Похожий путь в norflash_ioctl app+0x38C2..0x38DA. Имена init/ioctl подтверждаются сопоставлением с SDK symbols/relocation refs, а не символами самого stripped app.

Это перспективные точки **наблюдения** и временной RAM-подмены в эмуляторе. Пока это не обоснованные места постоянного патча.

## V16: литерал не равен булевой проверке

App имеет базу **0x02000140**. Фрагмент app+0x7ECF8..0x7ED1C (XIP storage 0x0207EE38) классифицирует r0:

```text
EB6014 -> 0x100
856014 -> 0x200
прочие (в том числе B36014) -> 0
```

Литерал 856014 — app+0x7ED08, XIP storage **0x0207EE48**. Startup копирует из 0x0207D080 (app+0x7CF40) 0x15048 байт в 0x01C00000; runtime этого классификатора — **0x01C01DB8**. Влияние возвращаемого класса на protection/status ещё не прослежено. Нельзя заключить, что V16 не работает с UC25HQ80, или что замена 856014 на B36014 исправит её. Отдельная функция чтения 9F непосредственно перед классификатором подтверждает чтение ID, но полный call/dataflow ещё нужен.

## SPL / OTA

V15/Baud SPL payload одинаков. JEDEC command найден в SPL payload+0x5AC (RAM 0x01C025AC) и +0xF24 (0x01C02F24). Во втором пути три байта читаются в stack, capacity берётся из третьего байта (+0xF44), затем exponent-16. В одинаковом stock/Baud/V16 updater command найден payload+0x5138 (RAM 0x01C0F938), ID собирается из трёх байт и сохраняется по 0x01C115CC; capacity также использует третий байт.

Эти фрагменты не показывают строгого сравнения всего ID с 856014. Полный CFG SPL/updater, пути QE/protection и тайминги ещё не проверены. Отсутствие прямого MOV immediate full-ID в выполненном scan не доказывает отсутствие иной проверки.
