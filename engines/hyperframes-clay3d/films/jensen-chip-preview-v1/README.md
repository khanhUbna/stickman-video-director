# Jensen-inspired character: 20-second motion study

A procedural caricature with swept silver hair, rectangular glasses, a black jacket, thin legs and a simple animated face, staged in a 3D cel-shaded room. This is an approximation of the approved character direction, not a literal conversion of the concept image. It depicts no historical NVIDIA event, statement or endorsement.

## Action

- 0–6.1s: walk to the table, settle and anticipate the reach.
- 6.1–10.1s: reach, grip a chip, lift and tilt it toward the viewer.
- 10.1–15.4s: head turn, facial reaction and free-hand explanation gesture.
- 15.4–20s: flatten and replace the chip, release and withdraw the hand.

The black jacket uses articulated capsule sleeves with a connected elbow, not warped portrait cutouts. Leg and arm lengths are fixed; stance foot anchors remain fixed. A query parameter `?variant=stick` retains the head and substitutes thin stick arms as a fallback. The delivery uses the jacket version.

## Reproduce locally

Use the existing pinned parent engine dependencies; no additional packages or services are required. From the repository root:

```bash
engines/hyperframes-clay3d/node_modules/esbuild/bin/esbuild engines/hyperframes-clay3d/films/jensen-chip-preview-v1/src/scene.mjs --bundle --outfile=engines/hyperframes-clay3d/films/jensen-chip-preview-v1/dist/scene.js
python3 engines/hyperframes-clay3d/films/jensen-chip-preview-v1/sound.py
node engines/hyperframes-clay3d/films/jensen-chip-preview-v1/render.mjs --preview
node engines/hyperframes-clay3d/films/jensen-chip-preview-v1/render.mjs
python3 engines/hyperframes-clay3d/films/jensen-chip-preview-v1/verify.py
```

Output: `deliveries/jensen-chip-preview-v1/jensen-chip-motion-20s.mp4`, native 1280×720, 30fps, H.264/AAC. Frame rendering runs entirely in local Chromium/SwiftShader with request interception that blocks external browser requests. There is no HeyGen API, TTS or paid image service. Foley is locally synthesized from original noise and oscillators. There is no celebrity voice or spoken dialogue; mouth shapes demonstrate facial animation only.

## Rights and review scope

Original procedural model, scene, choreography and sound authored for this demo. Three.js is MIT; see `licenses/Three-MIT.txt`. The existing parent HyperFrames integration remains separate and unchanged; it is Apache-2.0. No third-party portraits, music or video clips are embedded.

Review all generated reports and the encoded video before adopting this character for a full story. A rig/codec pass does not prove natural acting or creator acceptance. The head is a simple stylization, sleeves are simplified, and the demo covers one walk/reach/prop interaction rather than a general-purpose motion system.
