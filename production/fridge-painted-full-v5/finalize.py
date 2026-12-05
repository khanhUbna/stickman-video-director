from pathlib import Path
import json,shutil,zipfile,hashlib,subprocess
P=Path(__file__).resolve().parent;R=P.parents[1];D=R/'deliveries/fridge-painted-full-v5';OLD=R/'deliveries/fridge-gemini-hd-v2'
Q=json.loads((D/'reports/qa.json').read_text());assert Q['full_decode']=='PASS'
for n in ['image-resolution.json','revision-plan.md','av-review.md']:shutil.copy2(P/'checks'/n,D/'reports'/n)
# Thumbnail is a downscaled copy of approved original artwork, never a small panel.
subprocess.run(['ffmpeg','-v','error','-y','-i',str(P/'assets/thumbnail-curiosity-v6.png'),'-vf','scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720','-frames:v','1','-q:v','2',str(D/'thumbnail.jpg')],check=True)
meta=json.loads((D/'youtube-metadata.json').read_text());meta.update(resolution='1920x1080',native_illustration_resolution=False,visual_format='Individual full-frame painted illustrations, story-led cuts. No burned-in subtitles.',illustrated_frames=34,cuts=Q['cuts'],subtitle_delivery='Separate English and Vietnamese SRT files, optional in YouTube player.',voice_provider='Google Gemini Flash TTS',voice='Puck',voice_speed='Original native speed, exact accepted AAC soundtrack reused.',new_paid_tts_calls=0)
(D/'youtube-metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
rights={'images':'31 newly generated individual full-frame painted illustrations plus 3 creator-approved review images; built-in image generation, no external paid image API. Original sources preserved in production/fridge-painted-full-v5/assets/.','native_image_dimensions':'1672×941 or approximately that aspect/size; 1920×1080 video output is resampled. Not native Full-HD artwork. No small multi-panel crops.','voices':'Approved Google Gemini Flash/Puck narration reused as the exact accepted AAC packet stream; single storyteller reads all roles.','new_paid_tts_calls':0,'new_other_paid_api_calls':0,'voice_time_stretch':False,'music':'Accepted original locally synthesized music and tones, unchanged.','subtitle_policy':'No burned subtitles. English/Vietnamese SRTs provided separately.'}
rights['thumbnail']='New original curiosity thumbnail created with the built-in image tool in the approved painted style; no new paid external image API.'
(D/'rights.json').write_text(json.dumps(rights,indent=2)+'\n')
shutil.copytree(OLD/'licenses',D/'licenses',dirs_exist_ok=True)
(D/'licenses/ATTRIBUTION.md').write_text('''# Attribution

New full-frame original painted illustration assets created with the built-in
image tool for the requested film, guided by the creator-approved original cast.
Approved Gemini/Puck synthetic English narration and original music reused;
no new paid speech/transcription/video service. No impersonation or stock song.
DejaVu font and local faster-whisper license copies retained for sidecar/check
provenance; final video has no rendered captions. FDA sources in sources.json.
''')
readme=f'''# Finished painted fridge episode — caption-free upload master

Your Fridge Is Cold. So Why Is Your Food Going Bad?

- fridge-painted-1080p-clean.mp4: {Q['duration_seconds']:.1f} s (5:41), 1920×1080,
  30 fps, H.264/AAC fast-start. English Gemini Flash/Puck speech.
- No burned-in subtitles and no embedded subtitle stream. The player is clean.
- captions-en.srt / captions-vi.srt: optional separate tracks for YouTube Studio.
- thumbnail.jpg, description-en.txt, youtube-metadata.json: draft upload assets.
- fridge-painted-upload-kit.zip: video, both SRTs, thumbnail and metadata.

34 independent full-frame painted illustrations, {Q['cuts']} story-led cuts. Same
approved Maya/refrigerator identity and rich blue/amber style. No vector scenes.
No small storyboard panels, new pans or zooms. This is still-image storytelling,
not a claim of articulated character animation. Pictures change with the story.

Actual originals are about 1672×941. The creator approved this restored style
after those dimensions were disclosed. Output is resampled to 1920×1080;
this is not native-1080 artwork and scaling does not invent original detail.

The 849-word story and translation remain unchanged. FDA sources and prior
independent scientific review retained. New visual review is an editorial
self-check, not another independent scientific review. Fictional readings,
service and household events are illustrative, not an actual repair diagnosis.

Gemini speech speed is native (~153 words/minute), no speed/pitch adjustment.
The entire encoded accepted audio stream is unchanged; no new paid voice calls.
Previous narration cost estimate $0.075483, not a new charge for this revision.
No external paid image API/transcription/HeyGen service and no YouTube upload.

## Thumbnail revision

Use thumbnail.jpg, text BOTH BAD?!, with the unchanged approved title.
See thumbnail-notes.md for the visual question and editorial rationale.

## Sources and rebuilding

All original full-frame PNGs, accepted audio, alignment, manifests, scripts and
build code are saved under production/fridge-painted-full-v5/ in this repository.
Run assemble.py to normalize full frames and render using saved accepted audio;
run qa.py to verify. Existing free Python environment with numpy is sufficient
for QA; FFmpeg is used for rendering. No API call is needed to rebuild.
The source script/translation and subtitle files are in this delivery folder.
Reports include full decode, exact audio identity, every-shot composition
comparison, optional-caption coverage and original image dimensions.
'''
(D/'README.md').write_text(readme);(P/'README.md').write_text(readme)
# Save a small source bundle; full PNG originals stay separately in the repo.
with zipfile.ZipFile(D/'rebuild-code-and-audio.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in ['assemble.py','qa.py','finalize.py','timeline.json','image-generation.json','script-en.md','script-vi.md','turns.json','README.md','checks/alignment-reference.json','assets/accepted-gemini-audio.m4a','assets/speech.json']:
  z.write(P/n,n)
 z.writestr('ORIGINAL-ARTWORK.txt','Original full-frame PNGs are in production/fridge-painted-full-v5/assets/ in the same repository. This small bundle contains code/audio, not the PNG originals.\n')
with zipfile.ZipFile(D/'fridge-painted-upload-kit.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in ['fridge-painted-1080p-clean.mp4','captions-en.srt','captions-vi.srt','thumbnail.jpg','description-en.txt','youtube-metadata.json','script-en.md','script-vi.md','sources.json','factcheck.md','rights.json','README.md','thumbnail-notes.md']:
  z.write(D/n,n)
 for folder in ['reports','licenses']:
  for f in (D/folder).rglob('*'):
   if f.is_file() and f.suffix not in ['.png','.jpg']:z.write(f,f.relative_to(D))
files=['fridge-painted-1080p-clean.mp4','captions-en.srt','captions-vi.srt','thumbnail.jpg','fridge-painted-upload-kit.zip','rebuild-code-and-audio.zip']
(D/'SHA256SUMS').write_text(''.join(hashlib.sha256((D/n).read_bytes()).hexdigest()+'  '+n+'\n' for n in files))
shared=Path('/workspace/shared/fridge-painted-full-v5');shared.mkdir(parents=True,exist_ok=True)
for n in files+['README.md','SHA256SUMS']:shutil.copy2(D/n,shared/n)
print(json.dumps({n:(D/n).stat().st_size for n in files},indent=2))
