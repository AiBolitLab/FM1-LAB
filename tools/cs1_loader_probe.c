/* SPDX-License-Identifier: GPL-3.0-only
 * Test-only entry: copy the UNMODIFIED built RAM loader and call its crt0.
 * Does not emulate ROM/SPL, and is never the deliverable adapted firmware. */
#include <stdint.h>
extern const uint8_t loader_blob[], loader_end[];
void probe_copy(void)
{
    volatile uint8_t *dst=(volatile uint8_t *)0x01C0A800u;
    const uint8_t *src=loader_blob;
    while (src<loader_end) *dst++=*src++;
    void (*volatile entry)(void)=(void (*)(void))0x01C0A800u;
    entry();
    for (;;) __asm__ volatile("nop");
}
