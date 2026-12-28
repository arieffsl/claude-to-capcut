#!/bin/bash
# Sekali per Mac: ffmpeg + transkrip lokal (Apple Silicon).
set -e
cd "$(dirname "$0")/.."
command -v ffmpeg >/dev/null || brew install ffmpeg
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q mlx-whisper
echo "Setup selesai."
