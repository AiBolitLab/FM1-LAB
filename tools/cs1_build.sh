#!/bin/bash
# Build local virtual-test artifacts only. Never invokes an installer.
set -euo pipefail
cd "$(dirname "$0")/.."
export JIELI_TOOLCHAIN="$PWD/output/cs1-stage4/deps/jieli-linux-toolchains-20260730.1"
export AC79_SDK="$PWD/output/cs1-stage4/deps/sdk"
export PYTHONDONTWRITEBYTECODE=1
python3 - <<'PY'
import hashlib, json, os
from pathlib import Path
pins=json.loads(Path('output/cs1-stage4/provenance.json').read_text())['sdk']
for rel,want in pins.items():
    p=Path(os.environ['AC79_SDK'])/'cpu/wl82/tools'/rel
    assert hashlib.sha256(p.read_bytes()).hexdigest()==want, p
PY
"$JIELI_TOOLCHAIN/pi32v2/bin/clang" --version
for variant in baseline adapted; do
  python3 "output/cs1-stage4/$variant/tools/build.py" >"output/cs1-stage4/$variant-build.log" 2>&1 || { tail -30 "output/cs1-stage4/$variant-build.log"; exit 1; }
  tail -6 "output/cs1-stage4/$variant-build.log"
done
sha256sum output/cs1-stage4/{baseline,adapted}/build/cs1.fwsc upstream/CS-1/web/site/firmware/cs1.fwsc
