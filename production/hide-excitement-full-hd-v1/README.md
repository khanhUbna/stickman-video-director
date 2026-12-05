# Why You Hide Things You’re Excited About — full 1080p production

Current commission: complete approved plan with blue clothing, new bright home, natural-speed Gemini Algieba, and separate English/Vietnamese subtitles.587 spoken words. Target/final 241 seconds; no voice time stretch. The creator accepted the production recap and requested completion; this is not labelled approval of an unseen exact script.

Native 1920×1080 scene compositor,30fps. New shirt1254px, new normal face1339×1174 and worried face1254×1254. Head art used at or below source size. Background plates1672×941 are placed1:1 inside a new1920×1080 architectural surround/floor; they are not described as native 1080p generated paintings. Final props and ink paths draw at output coordinates. No enlargement of the720p preview MP4.

Free local rebuild from preserved accepted audio and timeline:

```sh
python3 production/hide-excitement-full-hd-v1/render.py
/workspace/scratch/dishwasher-still-venv/bin/python production/hide-excitement-full-hd-v1/mix.py
ffmpeg -y -i production/hide-excitement-full-hd-v1/assets/mix-raw.wav -af loudnorm=I=-16:TP=-2:LRA=9 -ar 48000 production/hide-excitement-full-hd-v1/assets/mix.flac
ffmpeg -y -i production/hide-excitement-full-hd-v1/output/silent.mp4 -i production/hide-excitement-full-hd-v1/assets/mix.flac -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 241 -movflags +faststart deliveries/hide-excitement-full-hd-v1/why-you-hide-things-1080p-en.mp4
```

The shell examples document the pipeline; use spaces between FFmpeg options and their values. Renderer needs Pillow/numpy; mixer additionally soundfile. FFmpeg/ffprobe must be on PATH. Actual environment paths may differ after downloading. Word alignment uses cached faster-whisper but is not needed to rebuild from the saved timeline. Preserve audio and source timings; do not rerun paid record_gemini.py to rebuild. The recording script/ledger are retained for provenance, not a request for new generation. No keys are included.

Scientific constraints and independent review are in research/. Full primary article text remains a local cache excluded from distribution; URLs, exact source locations and cache digests are retained. Skin/costume art remains creator project media rather than a claim that MIT applies to every provider asset. See rights.json and LICENSE.
