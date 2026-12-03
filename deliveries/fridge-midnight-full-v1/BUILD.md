# Rebuild notes
Use project-local free Kokoro ONNX environment and existing model at/workspace/models/kokoro-v1. The same free Python dependencies are pinned by the dishwasher-still-full-v1 runtime requirements; no API credential needed.

1. Run make_voice.py (reuses approved opening; falls back to delivered preview MP4 if raw opening cache absent).
2. Run assemble.py with supplied board images under production/fridge-midnight-full-v1/assets/board-1.png through board-7.png. Crops are for static shot assembly, no animated zoom.
3. Run qa.py. Independent source review and supplied source text in research/.

Runtime audio caches are local build artifacts; final MP4s and caption sidecars delivered separately. No YouTube upload performed.
