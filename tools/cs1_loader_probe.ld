ENTRY(_start)
SECTIONS { . = 0x02000120; .text : { *(.text.crt0) *(.text*) *(.rodata*) } }
