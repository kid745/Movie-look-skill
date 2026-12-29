#!/usr/bin/env bash
# Optional. Local project Python packages, no downloads.
if [[ -d "$HOME/codex-movie-look/chua-v3/lib" ]]; then
  export PYTHONPATH="$HOME/codex-movie-look/chua-v3/lib${PYTHONPATH:+:$PYTHONPATH}"
fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
