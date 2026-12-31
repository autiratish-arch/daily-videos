#!/usr/bin/env bash
# One-time setup for a fresh session. Safe to run again.
set -e
M=${MODELS:-$HOME/models}; mkdir -p "$M"
python3 -c "import kokoro_onnx, sherpa_onnx, soundfile, scipy, numpy, playwright" 2>/dev/null || \
  pip install -q --break-system-packages kokoro-onnx sherpa-onnx soundfile scipy numpy playwright
[ -f "$M/kokoro-v1.0.onnx" ] || curl -sSL -o "$M/kokoro-v1.0.onnx" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -f "$M/voices-v1.0.bin" ] || curl -sSL -o "$M/voices-v1.0.bin" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
if [ ! -d "$M/sherpa-onnx-zipformer-en-2023-06-26" ]; then
  curl -sSL -o /tmp/zip.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-en-2023-06-26.tar.bz2
  tar -xjf /tmp/zip.tar.bz2 -C "$M"
fi
python3 - <<'EOF'
import asyncio
from playwright.async_api import async_playwright
async def t():
    async with async_playwright() as p:
        b = await p.chromium.launch(); await b.close()
asyncio.run(t()); print("chromium ok")
EOF
which ffmpeg >/dev/null && echo "ffmpeg ok"
echo "MODELS=$M ready"
