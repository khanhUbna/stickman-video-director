# 20-second 3D cel stick characters with 2D facial expressions

Creator requested an actual20s review video of a thin-limbed round-faced character in a3D frame, walking to a bench, sitting, receiving a folder and reacting toward another character. Two original procedural characters: yellow tunic/orange-spiked hair and purple tunic/brown bun. New geometric artwork; not the uploaded screenshot pasted into a moving camera. Body, hair, bun, limbs, bench, folder and room are Three.js meshes with inverted-hull outlines. Face ink is a transparent canvas texture on each head, with independent blink timing, authored brows/mouth and head yaw. Toon material, actual3D cameras and shadows. No generated still/video API or paid service.

Scene:0–4.6s floor walk with independent foot anchors;5–7.3s reposition feet and lower pelvis onto bench;8.7–11s giver extends folder, receiver reaches;11s ownership transfers at the shared wrist point;11–12s receiver lowers folder;13–17s head turn, surprised face and left-hand reaction;17–20s settle. Three authored camera shots. Pose evaluation is continuous at30fps, not the old clay engine's12Hz stepping. This source is a separate local Three.js browser/FFmpeg capture, not a remote HyperFrames render or a replacement of the pinned CLI gateway.

The character proportions and basic graphical direction follow the creator's references, not their exact named cast or source art. Walking, sit support and handoff are this shot's authored choreography; no universal natural-motion library or final creator acceptance is claimed. The video has original local footstep, seat/paper and reaction Foley, with no speech/voice cloning. No YouTube publication.

Reproduction from repository root (existing engine dependencies):
```
engines/hyperframes-clay3d/node_modules/esbuild/bin/esbuild engines/hyperframes-clay3d/films/cel-stick-preview-v1/src/scene.mjs --bundle --outfile=engines/hyperframes-clay3d/films/cel-stick-preview-v1/dist/scene.js
node engines/hyperframes-clay3d/films/cel-stick-preview-v1/render.mjs --preview
node engines/hyperframes-clay3d/films/cel-stick-preview-v1/render.mjs
python3 engines/hyperframes-clay3d/films/cel-stick-preview-v1/verify.py
```

Local Chromium/software WebGL, no paid GPU. Browser requests restricted to localhost. Three.js MIT license included; dependencies remain pinned in the engine package-lock. Runtime bundles/cache are ignored. Final MP4 and actual QA: deliveries/cel-stick-preview-v1/. Technical checks and encoded frame review are distinct from full-speed human playback and creator approval.
