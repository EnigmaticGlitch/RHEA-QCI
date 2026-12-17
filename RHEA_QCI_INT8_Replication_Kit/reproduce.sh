#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
model="$(cd "${1:?Pass model directory}" && pwd)"
out="${2:-replication-output}"
mkdir -p "$out"
(cd "$model" && sha256sum -c "$here/weights.sha256")
python "$here/verify_layout.py"
cd "$out"
for p in time planned channel full; do
  python "$here/layout.py" "$model" "$p" --seed 925000 --documents 64 > "layout-$p.tmp"
  mv "layout-$p.tmp" "layout-$p.json"
  echo "$p completed"
done
python "$here/layout_analysis.py" > summary.json
