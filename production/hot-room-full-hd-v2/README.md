# Source for requested Full HD / OpenAI voice revision

The previous 720p/local-voice version is preserved. Script and science are unchanged.
Use assets/narration.flac, assets/speech.json and checks/alignment.json to rebuild
locally with assemble.py, followed by qa.py. Do not re-call TTS to change pictures.

record_openai.py is the original billable recording script. It writes a persistent
attempt ledger before each call and never automatically retries an incomplete
attempt. All 32 requests were saved. Native WAV responses, ledger and plan are
preserved in audio/openai-native-voices.zip; unpack into audio/ only if necessary.
combine_voice.py preserves native speech samples and adds short scene pauses.
No post-recording time stretching is used. align_audio.py uses local Whisper,
not paid transcription. Accepted lossless master and alignment are tracked.

Eight original boards are reused from the approved identity; individual panels
are scaled to 1920×1080 and captions are freshly rendered there. This is not
native-1080 illustration detail; source dimensions and fidelity limits are in
research/revision-note.md and delivery README. Tiny detail crops were removed.

User explicitly requested ChatGPT voice for this revision; default prohibition
on unrequested paid APIs remains. Estimated cost $0.12681; invoice not accessed.
No YouTube or environment configuration publication.
