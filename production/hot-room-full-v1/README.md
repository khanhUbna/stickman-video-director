# Source — hot-room full illustrated episode

See CHANNEL-IDENTITY.md, script-en.md, script-vi.md and research/.
Rebuild with the existing Python media environment:

    python assemble.py
    python qa.py

Paths resolve from this directory. FFmpeg, numpy and soundfile are required.
The accepted lossless master is assets/narration.flac. Per-turn speech timing is
assets/speech.json. assemble.py uses the accepted master if the temporary WAV is
absent; it does not call a TTS API. make_voice.py refuses to regenerate when this
master is present. align_audio.py is the original local ASR alignment step;
checks/alignment.json is preserved and already used by assembly.

Eight original illustration boards are in assets/board-0.png to board-7.png.
Mechanical panel extraction, static crop edits, original music, caption assembly
and actual timeline are in assemble.py/timeline.json. No external stock music.
Independent factcheck gate and final recheck are in research/factcheck.md.

Do not use another channel's cast or sets. No paid API, YouTube upload or cloud
configuration publication is part of this delivery.
