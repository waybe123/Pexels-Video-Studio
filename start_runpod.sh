#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$(realpath "$0")")"

read -rs -p "Set Studio access password: " STUDIO_ACCESS_PASSWORD
echo

if [ -z "$STUDIO_ACCESS_PASSWORD" ]; then
    echo "Access password cannot be empty."
    exit 1
fi

export STUDIO_ACCESS_PASSWORD
export PYTHONPATH=src:.

python -m uvicorn backend.main:app \
    --host 0.0.0.0 \
    --port 7860 \
    --workers 1
