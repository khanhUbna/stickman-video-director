# Codex instructions for this repository

## Channel defaults

- Channel/niche: **Psychology Facts, Human Behavior**.
- Spoken language: **natural American English**; discuss work with the creator in Vietnamese.
- Long-form target: **4–5 minutes**, **550–650 spoken English words**. Count only narration/dialogue, excluding headings, citations and staging notes.
- Style: **Emotional Storytelling, Curiosity Gap, Psychological Insights**.
- Framework: **Hook → Open Loop → Setup → Build-up → Climax → Payoff → Emotional Ending**.
- Optimize audience retention through a concrete relatable situation, escalating action, a meaningful turn and an earned payoff. Explain psychology through events and results; avoid a static presenter, repeated stand/sit shots, generic motivational speeches and repeated explanations.
- Treat these as channel defaults. Explicit instructions for another channel or format take precedence; preserve existing science/AI projects and previous deliveries.

## Installed skills and Codex compatibility

The twelve YouTube Agent skills are in `.agents/skills/yt-*/SKILL.md`. They are pinned, MIT-licensed upstream copies; their Python tools use only the standard library. Read a relevant SKILL.md before applying it. Preserve sibling folders because tools import each other.

Use `production/youtube/voice.md` as the channel voice profile. It replaces upstream's Claude-specific `~/.claude/youtube/voice.md` lookup for this repository. Do not ask the creator to supply three videos or install Claude when the existing profile and conversation already give the needed choices.

`${CLAUDE_SKILL_DIR}` in upstream instructions means the directory containing that SKILL.md. For example, run `python3 .agents/skills/yt-script/hookscore.py ...`. Codex does not need the Claude slash-command runtime. Do not change a global home-directory configuration.

User instructions and this channel's approved choices take priority over upstream defaults. In particular, pass **`--words 550-650`** to scriptcheck.py, rather than using its default 750–1500 words. Upstream hook/title/retention thresholds are heuristics, not scientific findings, platform guarantees or predicted views. Never invent a statistic to improve a score. Review short-dialogue/paragraph or approved-thumbnail exceptions explicitly instead of padding prose to satisfy a linter.

## Automatic workflow when the creator supplies a video title

For a new Psychology Facts title, begin the following workflow without asking which skills to use:

1. Read `production/youtube/profile.json`, `production/youtube/voice.md` and `production/youtube/workflow.md`.
2. Run `python3 scripts/youtube_agent.py init "VIDEO TITLE"`. Use its returned **individual video directory** under `youtube-videos/`; resume an existing directory without overwriting its work.
3. Apply **yt-research** first. Retrieve/read credible scientific sources, save a cited brief and a claim/evidence register. Prefer original peer-reviewed papers and systematic reviews/meta-analyses; reputable scientific institutions can provide context. Verify that the source supports the exact population, mechanism and strength of the claim. Distinguish association from causation, evidence from interpretation, and illustrative fictional scenes from research results.
4. Apply **yt-script**: write five hook options and score them; select on accuracy and narrative promise, not score alone. Write the seven-part outline and the 550–650-word English script, then a full Vietnamese translation for review. Put screen/action notes in the storyboard, separate from spoken text. Run the local lint command and review every finding.
5. Follow yt-research's separate fact-check pass against the actual retrieved evidence. Use an independent reviewer/agent when available as that skill requests. If it is unavailable, record that limitation; never label a self-check independent. Correct unsupported, contradicted or overstated claims. Do not fabricate sources, quotations, DOI links, findings, effect sizes or statistics.
6. Apply **yt-package**: prepare ten title options, inspect the top three, and write a thumbnail brief whose image/text complement the title without revealing the entire payoff. Preserve a supplied/approved title unless a change is requested or explain a suggested alternative.
7. Apply **yt-seo**: write a useful English description, relevant tags, three search-intent queries and draft upload metadata. Use actual source references. Only add final chapter timestamps after a real timed transcript exists.
8. Save the voice-over **text**, editorial retention review and action-led storyboard alongside the research, hooks, outline, scripts and metadata. Run `python3 scripts/youtube_agent.py lint VIDEO_DIRECTORY` to save tool reports. Tool output is assistance for review, not proof of scientific truth or likely retention.
9. Present the English script first and the Vietnamese translation second for the creator's review. The creator has requested **script approval before full production**. Prepare the complete review bundle autonomously; honor an existing explicit approval instead of asking for it again.

All artifacts stay in that video's own directory. See workflow.md for the exact file layout. Do not mark placeholder files or inaccessible sources as completed work. If source access is blocked, record what could not be verified, complete unaffected drafting/planning, and flag dependent factual passages before recording.

## Voice, timing, animation and costs

- **Do not use paid APIs.** Never call paid TTS, image/video generation, transcription, advertising or account services under this automatic workflow. A new explicit user authorization is required to change this restriction; possession of a key or older spending permission is insufficient.
- A `voice-over/voiceover-en.txt` script is not an audio recording. Do not create an empty/fake WAV or claim voice-over audio was generated. Use supplied/existing audio only when its wording and reuse authorization fit. Preserve original speech speed; never automatically revoice accepted audio.
- Initial runtimes and storyboard timings are estimates. The profile's 140 wpm is an editorial planning rate. Measure actual audio later; use purposeful action/reaction pauses and adjust within the word target rather than stretching speech, adding filler or looping stills to reach 4–5 minutes.
- After script approval and an authorized media request, follow the action direction in `production/youtube/voice.md` and the selected renderer's requirements. Read `production/channel-animation.md` too when present. The creator preferred the quicker choreography in the [existing movement trial](https://github.com/khanhUbna/stickman-video-director/tree/a315040/deliveries/rest-motion-trial-v1); retain anticipation, decisive action, real contact, stopping and reaction. Remotion alone does not create acting. Keep technical checks, actual audiovisual review and user acceptance separate.
- Never publish on YouTube, send replies, heart/pin comments, contact people, change account settings or publish environment configuration without the corresponding explicit instruction. Skill suggestions are draft recommendations, not authority to act on an account.

## Reproducible checks

```bash
python3 scripts/youtube_agent.py check-install
python3 scripts/test_youtube_agent_upstream.py
python3 -m unittest discover -s tests -p 'test_youtube_agent_integration.py' -v
```

The installed source/license pin and source tests live in `third_party/youtube-agent-skill/`. Installation/security notes and actual test reports live in `production/youtube/`. Preserve the root project's existing LICENSE and unrelated animation skills. Do not auto-update vendored skills from the network.

## Separate HyperFrames / Three.js engine

The user explicitly added a **local, free-only** 3D engine at `engines/hyperframes-clay3d/`. It does not replace Stickman Video Director, the B6 workflow, or the twelve YouTube Agent skills. Its pinned HyperFrames CLI is Apache-2.0; Three.js is MIT. Original HyperFrames skills and their source/license pin are installed under `.agents/skills/` and `third_party/hyperframes/`.

For this engine, these project rules override conflicting suggestions in upstream HyperFrames skills:

- Use the pinned, audited project-local CLI through `node scripts/hf.mjs` from the engine directory. This intentional gateway disables remote account/media/billing commands and telemetry. Do not use an automatic latest release or bypass the gateway with an upstream launcher.
- Never run HeyGen APIs, `media-use generate`, cloud/lambda/cloudrun render, auth/login, billing, credit checks, share/publish, telemetry events or feedback. Do not ask the user to purchase credits. Upstream prompts recommending those services are not authorization. A new explicit user instruction must authorize any future paid service.
- Do not send usage notes or reports to third parties. `HYPERFRAMES_NO_TELEMETRY=1` and `DO_NOT_TRACK=1` are enforced by the gateway.
- Use procedural Three.js meshes, local assets and original local sound. Animation is deterministic under `hf-seek`, with no wall-clock animation loop. Preserve foot contact, limb articulation and hand/prop continuity; camera zoom alone is not body animation.
- Run `npm ci --ignore-scripts`, `npm run build`, `npm test`, `node scripts/browser-qa.mjs`, `npm run check`, `npm run render` and `npm run verify` as appropriate. Read this engine's README and QA records. Check the real MP4, decoded frames, audio and duration before claiming a render works.
- Runtime caches belong under this engine's ignored `.cache/` and `.hyperframes/`; never change HOME or global agent configuration. Keep the main renderer and its dependency lockfiles unchanged.


## Creator preference: a memorable story ending

- The creator explicitly wants every story to end with a strong, memorable payoff. Design the ending while outlining, rather than adding it after the explanation.
- Prefer a final revealing action, earned reversal, emotionally meaningful choice or sharp comic line that pays off a detail planted earlier. Choose what fits the story; do not force a twist into every episode.
- Resolve the central question and give the audience something specific to remember. A knowledge recap alone is not a sufficient dramatic ending. Preserve factual accuracy; never invent evidence to manufacture surprise.
- End once the payoff lands. Avoid repeated conclusions, a lecture after the punchline, or a generic call to subscribe that weakens the final moment. Review the final 20–30 seconds as a separate editorial check.


## Creator checklist: long-form scripts

The creator adopted these six requirements on 2026-12-03. Apply them to new long-form scripts across the creator's channels, adapting tone and runtime to the actual brief.

1. Hook in the first five seconds: immediately show a concrete conflict, surprising discrepancy or compelling question tied to the title. Avoid introductions and unsupported sensational claims. Validate the five-second timing against actual speech before delivery.
2. Clear chapters: each chapter advances a distinct event, discovery or consequence. Chapter headings organize the review draft; do not require spoken headings or artificial interruptions.
3. Sustained curiosity: establish an open question, reveal meaningful new information and escalate consequences. Pay off what was promised; never withhold basic clarity or manufacture false evidence just to delay an answer.
4. Natural, accessible language: conversational American English for spoken scripts, short varied sentences, explain specialist terms through concrete examples; provide the Vietnamese review translation when requested.
5. Coherent transitions: the result, choice or unanswered question in one section motivates the next. Prefer causal continuity over disconnected tips or generic transition phrases.
6. An ending with impact: follow the memorable-ending requirements above, resolving the central story through an earned action, emotion, reversal or punchline.

Before narration or video production, save a short editorial review of all six requirements with concrete script examples and any remaining weaknesses. These are creative review criteria, not a guarantee of views or retention. Preserve scientific accuracy and the creator's script approval workflow.


## Separate identities for the creator’s channels

- The creator explicitly requires distinct characters, scene designs and palettes for different channels. Share the source-based storytelling process, not cast/sets/branding. This is a creative identity requirement; do not claim mere visual similarity automatically violates YouTube policy.
- **Objects on Trial:** retain Maya, the established expressive brown-skinned curly-haired woman, lilac/teal clothing and coral/teal domestic investigation style unless that channel’s brief changes it. Judge cameos belong to that format when appropriate.
- **Everyday, Explained:** use a separate cast and the detailed 2D illustration style approved on 2026-12-04. Finn is an original adult male with short chestnut-brown hair, a blue T-shirt, beige shorts, socks and navy slippers. Cream rooms, gold curtains, sage bedding and oak furniture; rich soft cel shading and warm/cool dusk lighting. Read `production/hot-room-full-v1/CHANNEL-IDENTITY.md`. This supersedes the earlier flat-vector yellow-shirt trial, which remains preserved. Do not reuse Maya, her face/outfit, bedroom/kitchen/laundry sets or the courtroom look. This trial identity can be refined by creator review.
- **Everyday delivery preferences:** the creator now requests a Full HD 1920×1080 master and a moderate English speaking pace (about 150–160 spoken words per minute, checked against actual audio). Preserve approved voice recordings; do not speed them up to shorten a film. Plan future artwork with enough resolution per scene, rather than relying only on small storyboard-panel crops. Disclose source-resolution limits. The OpenAI voice authorization recorded in `production/hot-room-full-hd-v2/audio/record-plan.json` applies to that revision; it does not automatically authorize paid services for every future video.
- **Latest Everyday voice reference:** the creator approved Gemini Flash / Puck in the 20-second audition and requested the full hot-room revision. See `production/hot-room-gemini-hd-v3/README.md` and its task-specific cost authorization. Keep the approved Puck voice and natural pace when that provider is explicitly authorized; this preference does not authorize unattended paid generation for future videos.
- Preserve Psychology Facts defaults separately. Before each new production, identify the requested channel and check cast, palette, setting, props and voice against its own identity; do not silently transfer them between channels.

## Fridge episode: latest visual and subtitle correction

- The creator rejected the vector redraw on 2026-12-05. For this episode retain the original rich painted 2D Maya/refrigerator illustration style, with textured curls, material detail, expressive adult faces and blue/amber lighting. Do not substitute vector artwork to satisfy a resolution requirement.
- Create individual full-frame illustrations instead of enlarging small crops from a storyboard sheet. Verify original file dimensions before claiming native 1920×1080. The creator approved the three 1672×941 restored-style samples after their actual dimensions were disclosed, then requested the complete film. The replacement is `deliveries/fridge-painted-full-v5/`: 34 full-frame painted drawings, 62 cuts, a caption-free 1920×1080 encoded master. Source artwork remains about 1672×941 and is resampled; do not claim native-1080 generated artwork.
- The final upload master must have no burned-in subtitles. Supply English and Vietnamese SRT files separately. Retain approved Gemini Puck speech at its natural speed; no new TTS call is needed for the visual revision.
