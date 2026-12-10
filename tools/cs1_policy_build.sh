#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
tc="$PWD/output/cs1-stage4/deps/jieli-linux-toolchains-20260730.1"
out=output/cs1-stage4/policy-probe
mkdir -p "$out"
"$tc/pi32v2/bin/clang" -target pi32v2 -Os -ffunction-sections -fno-builtin -Ioutput/cs1-stage4/adapted/firmware/hal -c tools/cs1_policy_probe.c -o "$out/probe.o"
"$tc/pi32v2/bin/ld" --gc-sections -T tools/cs1_policy_probe.ld "$out/probe.o" -o "$out/probe.elf"
"$tc/common/bin/objcopy" -O binary -j .text "$out/probe.elf" "$out/probe.bin"
"$tc/common/bin/objdump" -d "$out/probe.elf" > "$out/probe.dis"
