# Hide excitement — 20-second opening trial

Commission: creator requested a 20-second review, not the full film.
Native 1280×720, 30fps; clean English Gemini Algieba voice; separate EN/VI SRT.

Free local rebuild from accepted audio (do not rerun record_gemini.py):

```sh
/workspace/.venvs/stickman/bin/python production/hide-excitement-20s-v1/render.py
/workspace/scratch/dishwasher-still-venv/bin/python production/hide-excitement-20s-v1/mix.py
ffmpeg -y -i production/hide-excitement-20s-v1/assets/mix-raw.wav -af loudnorm=I=-16:TP=-2:LRA=9 -ar 48000 production/hide-excitement-20s-v1/assets/mix.flac
ffmpeg -y -i production/hide-excitement-20s-v1/output/silent.mp4 -i production/hide-excitement-20s-v1/assets/mix.flac -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 20 -movflags +faststart deliveries/hide-excitement-20s-v1/hide-excitement-20s-en.mp4
```

Python renderer needs Pillow/numpy; mixer needs numpy/soundfile; FFmpeg on PATH. Environment-specific interpreter paths above document this successful run. Alignment used local faster-whisper base.en; it need not run for a rebuild. Provider recording script is retained for provenance only; rerunning it can incur charges and is outside current completed authorization.

Read checks/editorial-review.md and checks/motion.json for scope and limits.
