#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ -z "${GEMINI_API_KEY:-}" ]]; then
  echo "Missing user GEMINI_API_KEY; no API call made. Do not paste keys into chat." >&2
  exit 2
fi
node ../../skills/directing-stickman-videos/scripts/gemini-media.mjs speech \
  --allow-network --model gemini-3.8-flash-tts --voice Puck \
  --text speech-prompt.txt --output gemini-flash-20s.wav
ffprobe -v error -show_format -show_streams -of json gemini-flash-20s.wav > audio-probe.json
ffmpeg -v error -y -i gemini-flash-20s.wav -c:a libmp3lame -q:a 2 gemini-flash-20s.mp3
