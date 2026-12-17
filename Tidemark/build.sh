#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
blender -b -t 1 --python-exit-code 1 -P make.py
python3 vault.py
python3 score.py
bash encode.sh
bash finish.sh
