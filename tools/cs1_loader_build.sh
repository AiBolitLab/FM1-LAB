#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
root="$PWD"
tc="$root/output/cs1-stage4/deps/jieli-linux-toolchains-20260730.1"
export AC79_SDK="$root/output/cs1-stage4/deps/sdk" PYTHONDONTWRITEBYTECODE=1
for variant in baseline adapted; do
 cd "$root/output/cs1-stage4/$variant"
 mkdir -p build/loader-probe
 "$tc/pi32v2/bin/clang" -target pi32v2 -c "$root/tools/cs1_loader_probe.S" -o build/loader-probe/start.o
 "$tc/pi32v2/bin/clang" -target pi32v2 -Os -ffunction-sections -fno-builtin -c "$root/tools/cs1_loader_probe.c" -o build/loader-probe/copy.o
 "$tc/pi32v2/bin/ld" --gc-sections -T "$root/tools/cs1_loader_probe.ld" build/loader-probe/start.o build/loader-probe/copy.o -o build/loader-probe/probe.elf
 "$tc/common/bin/objcopy" -O binary -j .text build/loader-probe/probe.elf build/loader-probe/probe.bin
 python3 tools/fm1pkg_make.py build/loader-probe/probe.bin build/loader/ota.bin build/loader-probe/TEST-ONLY.fwsc --product FM-1_950
done
