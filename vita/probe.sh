#!/usr/bin/env bash
# Asset-free runtime compilation, not a game build or an emulator test.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
RADICAL="$(cd "$1" && pwd)"
PIN="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["radical"]["commit"])' "$ROOT/dependencies.json")"
test "$(git -C "$RADICAL" rev-parse HEAD)" = "$PIN"
test -z "$(git -C "$RADICAL" status --porcelain --untracked-files=no)"
OUT="$ROOT/work/probe"
mkdir -p "$OUT"
IMAGE="$(printenv VITA_IMAGE || echo vitasdk/vitasdk:latest)"
docker pull "$IMAGE"
ID="$(docker image inspect --format '{{.Id}}' "$IMAGE")"
docker image inspect --format '{{json .RepoDigests}}' "$IMAGE" > "$OUT/image-digests.json"
printf '%s\n' "$PIN" > "$OUT/radical-commit.txt"
docker run --rm -v "$RADICAL:/src:ro" -v "$OUT:/out" "$ID" bash -lc '
  set -euo pipefail
  arm-vita-eabi-g++ --version
  cmake -S /src -B /out/build -G Ninja \
    -DCMAKE_TOOLCHAIN_FILE="$VITASDK/share/vita.toolchain.cmake" -DCMAKE_BUILD_TYPE=Release
  cmake --build /out/build --parallel 2
' 2>&1 | tee "$OUT/build.log"
test -s "$OUT/build/radical_vita.vpk"
python3 - "$OUT/build/radical_vita.vpk" <<'PY'
import sys,zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
    assert z.testzip() is None
    assert z.getinfo("eboot.bin").file_size > 0
    assert z.getinfo("sce_sys/param.sfo").file_size > 0
PY
cp "$OUT/build/radical_vita.vpk" "$OUT/radical-engine-probe.vpk"
echo "COMPILED ENGINE PROBE ONLY — NOT A PLAYABLE GAME"
