> Historical laboratory report. Read ../../README.md and ../COMPATIBILITY.md first.
> Paths refer to the reconstructed lab layout, not files shipped in this repository.
> Earlier status sections may have been superseded by CS1_ADAPTATION.md.

# Архитектура и координаты адресов

Источники: `fm1_open/sdk/config/linker.ld.in`, `Felucca/firmware/app.ld`, архивные `bsp/chip/crt0.S`, `fm1-emu/crates/fm1-soc/src/lib.rs`, manifest.json извлечённых пакетов.

| Пространство | Адрес / размер | Основание |
|---|---|---|
| SPI NOR | 0..0xFFFFF, 1 MiB | оба известных ID заканчиваются capacity 0x14; модель SPI и flash drivers |
| Верхний JLFS | flash 0..0x9F | flash header + 4 каталожных записи по 32 байта |
| SPL `uboot.boot` | flash 0xA0; BANKCB load 0x01C02000 | декодированные BANKCB header+payload CRC всех 6 пакетов |
| isd_config | конкретный offset в manifest top | ключ SFC и настройки начальной загрузки; не равен внешнему члену UFW того же имени |
| App area | flash 0x4000 → XIP 0x02000000 | JLFS app_dir_head во всех 6 пакетах |
| App V15/Baud/Felucca | flash 0x4120 → XIP 0x02000120 | app.bin offset 0x120 внутри area |
| App V16 | flash 0x4140 → XIP **0x02000140** | offset 0x140; нельзя автоматически применять базу 0x120 |
| Основная RAM | 0x01C00000..0x01C7FFFF | linker, startup, SoC model; 512 KiB |
| Дополнительные SRAM/cache banks | от 0x01F00000 | SoC model; устройство банков/доступность зависят от cache config |
| Boot info / mailbox / vectors | около 0x01C7FD50..0x01C7FFFF | SDK и linker Felucca; точные структуры зависят от firmware |
| OTA исполняемый код | RAM 0x01C0A800 | распакованный OTA header, проверенный CRC |
| SPI0 | 0x11C00 CON, 0x11C08 BUF | Melodee fm1_flash.h, SoC spiflash.rs |
| SFC / SFCENC | 0x40200 / 0x40300 | драйвер; отключаются/переключаются при прямом SPI |
| Flash CS | PD0, PORTD_OUT 0x500C0 | тот же driver |

Для V15/Baud startup копирует **0xA05C байт** из XIP **0x02084060** (app file offset **0x83F40**) в RAM **0x01C00000**. Основание: инструкции app offset 0x2C..0x46 (`r4=1c00000; r1=2084060; r2=a05c; ...`). Поэтому адрес RAM-кода = 0x01C00000 + (app_offset − 0x83F40). Называть этот код ROM по отрицательному relative call неверно.

## Разделы постоянных данных (дескрипторы пакетов)

| Пакет | VM | PRCT | BTIF | USR / другие |
|---|---|---|---|---|
| V15, Felucca 1.7/1.8 | 0x93000 + 0x56000 | 0 + 0x93000 | 0xE9000 + 0x1000 | USR 0xEA000 + 0x12000 |
| Baud V102 | **0xD9000 + 0x10000** | **0 + 0xD9000** | 0xE9000 + 0x1000 | USR 0xEA000 + 0x12000 |
| V16 | 0xBA000 + 0x20000 | 0 + 0xA9000 | 0xEC000 + 0x1000 | SEQ64 0xDA000 + 0x12000; DX7.bin offset 0x92267 внутри app area |

Это значения каталога, **не разрешённые диапазоны записи**. Например дескриптор VM Felucca наследует SDK layout, тогда как фактический store ограничен драйвером: 0x97000..0xE0000 и globals 0xFC000..0xFF000 (есть дополнительные диапазоны; см. архивный header). Нельзя переносить VM/store offsets из Felucca в Baud.

V16 также использует EXT_RESERVED/USER; локальный `fm1-emu/docs/stock-firmware.md` указывает USER 0xED000 + 0x12000. Это пока факт исходников/документации эмулятора; отдельное извлечение и верификация вложенного EXT_RESERVED каталога лабораторным скриптом остаётся следующим шагом.

Масочная ROM и полный boot-ROM handoff этим проходом не восстановлены. Сам эмулятор при --fwsc начинает с приложения и синтезирует boot info; запуск app в нём не проверяет физический ROM/SPL boot.
