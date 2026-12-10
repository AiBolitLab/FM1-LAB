#!/bin/bash
# Offline check of user-supplied dependencies. No downloads or installations.
set -euo pipefail
cd "$(dirname "$0")/.."
deps=output/cs1-stage4/deps
archive="$deps/jieli-linux-toolchains.tar.xz"
expected=a1545cddbc451a06bac43eb5cd96d831470c42a97c5c0b1f98879a20fc7647bd
echo "$expected  $archive" | sha256sum -c -
test -x "$deps/jieli-linux-toolchains-20260730.1/pi32v2/bin/clang"
