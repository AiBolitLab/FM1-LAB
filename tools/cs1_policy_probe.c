/* SPDX-License-Identifier: GPL-3.0-only
 * CPU unit probe for the exact shared header in the derived CS-1 source.
 * No flash driver is called. Volatile inputs prevent compile-time evaluation.
 * This is a policy test, not an unknown physical/virtual flash boot test. */
#include "fm1_flash.h"
void _start(void)
{
    volatile uint32_t *p = (volatile uint32_t *)0x01C70000u;
    p[32] = 0x856014u; p[33] = 0xB36014u;
    p[34] = 0; p[35] = 0xFFFFFFu; p[36] = 0xEB6014u;
    p[37] = 0x856015u; p[38] = 0xB36015u; p[39] = 0xB36013u;
    for (uint32_t i = 0; i < 8; ++i) p[i] = fl_jedec_known(p[32+i]);
    p[8] = 0x43533134u;
    for (;;) __asm__ volatile("nop");
}
