# Why You Hide Things You're Excited About — full Blender film

Creator-authorized expansion of the reviewed long English script, with a Vietnamese subtitle version using the same English voice. The original20-second trial and script versions are preserved.

## Production

1135English words across20paragraphs. Actual local Kokoro am_michael narration is464.031seconds (about7:44), speed0.86, without time-stretching. Both versions use this identical English audio; there is no Vietnamese voice recording.

Original procedural Blender4.3.2 character/scene: green-waistcoat learner, larger clearer eyes, brows/mouth/posture-driven emotions, teal/coral/gold palette, and home, café, bus and imagined kitchen setups. Art states include the hand, portrait, colorful practice, potato cat, and dragon with/without slippers. A three-dimensional dragon supplies the playful kitchen visualization. Cameras and acting are authored per narrative paragraph, not a repeated render of the20-second trial.

CPU rendering uses local Workbench studio shading, no paid service/GPU. Animation is deliberately sampled at12poses/sec and encoded at24fps (held twos), disclosed during production. Native1280×720. No optical-flow generation, frame interpolation, speech stretching or silent substitution of still-image pans. Studio shading uses no cast shadows/cavity passes for this colorful illustration style; do not market it as a photoreal Cycles result.

## Audio, captions and evidence

Kokoro model cached locally (Apache-2.0); wrapper/font notices retained. Original low-volume synthesized musical notes and door Foley. No stock music, paid API or voice cloning. Paragraph timestamps are actual generated durations. Local faster-whisper ASR is matched to the exact script for English subtitle timing; unrecognized tokens are interpolated. Vietnamese semantic phrases are proportionally timed within measured paragraph bounds. These are not clinical claims or a validated intervention: source-reviewed script and translation are in script/.

The source rig uses fixed-length two-bone limbs and evaluates reach for every authored frame. See reports/poses.json and delivery QA. Technical decode, source audits and sampled encoded images do not establish independent full-speed human approval or guarantee natural acting.

## Reproduce / resume

Cached narration/speech.json are authoritative; do not regenerate accepted audio to rerender. make_voice.py exists for provenance and authorized wording changes. Models/binaries are not distributed.

1. Run `python3 make_art.py` in this directory if rebuilding original texture assets.
2. `python3 render_workers.py` renders missing JPEG frames using three local Blender processes. It resumes existing numbered frames. Frames/cache directories are ignored by Git.
3. If repairing only opening, kitchen transition and closing: `HOBBY_REPAIR=1 python3 render_workers.py`.
4. `python3 finish.py` creates both subtitle versions and runs technical checks. It needs the local ASR word file already created by align.py.

The .blend is a packed scene checkpoint; acting is driven by scene.py, not baked keyframes or embedded auto-run code. Rendering source and reports stay separate from final delivery. Main Stickman Director, HyperFrames engine and installed skills are unchanged. No YouTube or environment publication authorized.
