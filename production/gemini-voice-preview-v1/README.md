# Gemini Flash voice trial — generated

User Gemini binding is now ready; authenticated read-only model listing returned
HTTP 200 and included gemini-3.8-flash-tts. One explicitly requested generation
used Puck and returned native 24 kHz mono WAV; no automatic retry was made.

The provider read the directions as well as the intended story. Native response
was 50.36s. See asr-native.json and the preserved original response/receipt.
finish_preview.py removes the leading spoken setup directions, keeps the full
16.81s story excerpt, and adds silence at measured sentence gaps/edges to make
an exact 20s preview. No speech-rate change, pitch shift, music or re-generation.
The native story excerpt is delivered separately for a fair pacing comparison.

Do not repeat run-preview.sh or generate_preview.py; both guard an existing
receipt. Reuse paid audio. A future style test should use the provider's documented
style-control format or plain story text, since this prompt was spoken literally.
A successful API response does not prove the intended acting direction was obeyed.
No human listening or creator approval is claimed by ASR/technical checks.

Credentials are not printed/saved. No platform/infrastructure credential used.
No YouTube upload or environment publication was performed in this operation.
