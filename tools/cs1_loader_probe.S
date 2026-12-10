/* SPDX-License-Identifier: GPL-3.0-only */
.section .text.crt0,"ax",@progbits
.globl _start
_start:
    cli
    sp = 0x01C7F000
    ssp = 0x01C7E000
    call probe_copy
    goto .
.section .rodata.loader,"a",@progbits
.globl loader_blob, loader_end
loader_blob:
.incbin "build/loader/loader.bin"
loader_end:
