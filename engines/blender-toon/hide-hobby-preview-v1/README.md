# Hidden hobby: Blender 20-second motion study

A separate Blender 4.3.2 procedural project for the opening of **Why You Hide Things You’re Excited About**. Preserves Stickman Video Director, the existing Three.js/HyperFrames engine, scripts, skills and prior deliveries.

The user authorized this 20-second trial, using the current hobby-concealment script. This does not approve producing the full long film.

## Content and animation

Original gray-haired, green-waistcoat character sits at a tablet: traces a six-finger hand, hears the door, turns toward the visitor, taps away the drawing and hesitates. A second character opens the doorway, takes two authored steps and makes a small questioning gesture. The learner shrugs, glances back and lowers the held stylus. Four authored cameras show art, body action and expressions.

Meshes, room, art, choreography and Foley are original procedural work. Real 3D joints, fixed-length two-bone arms/legs, deterministic per-frame posing and explicit stylus-to-hand binding. The tablet changes from an actual hand-study image to a notes app. This is not a still-image zoom.

Native1280×720,24fps,480 distinct authored samples,20seconds. Blender Workbench studio shading is rendered via local software OpenGL; this is a fast stylized proof of motion, not a Cycles/Eevee photoreal forest benchmark. Real scene geometry and actual occlusion/shadows remain present. The static `.blend` is a scene checkpoint: animation is driven by `scene.py`, not baked keyframes or auto-run code embedded in the file. Re-run the script to reproduce the animation.

## Audio and subtitles

Original-rate English opening excerpt, locally synthesized by Kokoro ONNX, `am_michael`, speed1.05. The original sentence order/wording is retained; no OpenAI/HeyGen API and no voice cloning. Cached model was already available. The speech record stores exact per-utterance start/end times, model hash and provider. Original synthesized pencil, step, door and tap Foley. No third-party music.

English captions are burned into the primary MP4. Separate Vietnamese-captioned MP4 and SRTs support creator review. Utterance bounds follow actual generated speech; two long utterances use proportionally estimated semantic subphrase timings to keep captions on one line. These are not word-level forced alignment or final-film chapter timestamps.

## Reproduce

Run from the repository root. Cached free models and existing venv are used only for local speech; rendering needs Blender4.3.2 and FFmpeg.

```bash
python3 engines/blender-toon/hide-hobby-preview-v1/make_art.py
/workspace/.venvs/clay-narration/bin/python engines/blender-toon/hide-hobby-preview-v1/make_voice.py
LIBGL_ALWAYS_SOFTWARE=1 MESA_SHADER_CACHE_DIR=/workspace/scratch/blender-capability-check/mesa blender --background --threads 4 --python engines/blender-toon/hide-hobby-preview-v1/scene.py -- --preview
LIBGL_ALWAYS_SOFTWARE=1 MESA_SHADER_CACHE_DIR=/workspace/scratch/blender-capability-check/mesa blender --background --threads 4 --python engines/blender-toon/hide-hobby-preview-v1/scene.py -- --render
python3 engines/blender-toon/hide-hobby-preview-v1/finish.py
```

The preview and full render audit all480poses before capture. Complete frames live in ignored `frames/`; do not commit them. Source/model rights and actual review limits are separated from creator aesthetic approval. Blender software is GPL; it does not automatically make this original rendered output GPL. Kokoro model is Apache-2.0; wrapper and font notices are retained in `licenses/`. No redistribution of the full model is included.
