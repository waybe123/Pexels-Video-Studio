#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$(realpath "$0")")"

echo "[1/5] Checking CUDA GPU..."
python -c "import torch; assert torch.cuda.is_available(), 'CUDA GPU required'; print(torch.cuda.get_device_name(0))"

echo "[2/5] Installing system dependencies..."
apt-get update
apt-get install -y ffmpeg curl ca-certificates

echo "[3/5] Installing Python dependencies..."
python -m pip freeze | grep -Ei '^(torch|torchvision|torchaudio)==' > /tmp/pexels-torch-constraints.txt
python -m pip install -r requirements-linux.txt -c /tmp/pexels-torch-constraints.txt

echo "[4/5] Preparing AI models..."
if ! sha256sum -c models.sha256 --quiet 2>/dev/null; then
    ARCHIVE="$(mktemp)"
    trap 'rm -f "$ARCHIVE"' EXIT
    curl -fL --retry 3 \
        https://github.com/waybe123/Pexels-Video-Studio/releases/download/models-v1.0.0/Pexels-Video-Studio-Models.tar.gz \
        -o "$ARCHIVE"
    echo "8c49fd050ddf65dcac5b8bde25831f18d220941c2b343a65bba50e99feb1c8de  $ARCHIVE" | sha256sum -c -
    tar -xzf "$ARCHIVE"
    sha256sum -c models.sha256
    rm -f "$ARCHIVE"
fi

echo "[5/5] Building frontend..."
cd frontend
npm ci
npm run build
cd ..

mkdir -p downloads/{automotive,aviation,marine,architecture,nature}

echo "Installation completed successfully."
