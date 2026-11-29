#!/usr/bin/env bash
# One-time setup for the animated-shorts-studio skill. Safe to re-run.
set -e
cd "$(dirname "$0")"
command -v node >/dev/null || { echo "Node.js 18+ is required: https://nodejs.org"; exit 1; }
command -v ffmpeg >/dev/null || { echo "ffmpeg is required (mac: brew install ffmpeg, linux: apt install ffmpeg)"; exit 1; }
[ -d node_modules/three ] || npm install --silent
node -e "require('playwright')" 2>/dev/null || { npm install --silent playwright && npx playwright install chromium; }
python3 -c "import edge_tts" 2>/dev/null || pip install -q edge-tts || true
python3 -c "import numpy" 2>/dev/null || pip install -q numpy
python3 -c "import faster_whisper" 2>/dev/null || pip install -q faster-whisper || echo "(optional) faster-whisper not installed: give a --script when ingesting audio"
command -v piper >/dev/null || pip install -q piper-tts || true
echo "animated-shorts-studio ready"
