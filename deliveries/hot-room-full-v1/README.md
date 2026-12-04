# Why Is Your Room Still Hot After Sunset?

Everyday, Explained — complete detailed illustrated science story.

- Runtime: 3:59.4. 1280×720, 30 fps, H.264/AAC, fast-start MP4.
- English speech in both editions; EN or Vietnamese burned-in captions.
- The creator-approved adult male in a blue shirt and beige shorts; cream room,
  gold curtains and sage bed. 48 detailed panels, 57 cuts and static close-ups.
- Illustrated editing, not articulated animation. No YouTube publication.

## Files

hot-room-full-en.mp4: upload-ready English caption edition.
hot-room-full-vi.mp4: same English speech with Vietnamese captions for review.
captions-en.srt / captions-vi.srt: separate subtitle files for YouTube.
thumbnail.png: original 16:9 cover; description-en.txt and youtube-metadata.json
contain draft upload text and actual chapters. script-en.md / script-vi.md are
full scripts. sources.json, factcheck.md and reports/ contain evidence and QA.

## Audio and scope

Free local Kokoro voices, not OpenAI/ChatGPT TTS. No paid API calls or credits.
Original quiet procedural music and effects, no externally licensed soundtrack.
Characters/readings are fictional educational illustration, not a real experiment.
No universal cooling guarantee. Consult local hot-weather guidance as relevant.

## Rebuild

Source: production/hot-room-full-v1 on branch video-delivery-b1. Accepted narration
is preserved losslessly as assets/narration.flac with speech.json and alignment.
Run assemble.py using the existing Python media environment; do not regenerate
accepted speech. make_voice.py stops when the accepted master exists. The source
requires FFmpeg plus numpy/soundfile; source models are not bundled with delivery.
