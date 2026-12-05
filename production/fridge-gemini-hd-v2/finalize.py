from pathlib import Path
import json,shutil,zipfile,hashlib,math
P=Path(__file__).resolve().parent;R=P.parents[1];D=R/'deliveries/fridge-gemini-hd-v2';old=R/'deliveries/fridge-midnight-full-v1'
S=json.loads((P/'assets/speech.json').read_text());T=json.loads((P/'timeline.json').read_text());qa=json.loads((D/'reports/qa.json').read_text());plan=json.loads((P/'audio/record-plan.json').read_text())
assert all(v['full_decode']=='PASS' for v in qa['files'].values())
for n in ['sources.json','factcheck.md']:shutil.copy2(old/n,D/n)
shutil.copy2(old/'poster.jpg',D/'thumbnail.jpg')
for n in ['DejaVu-fonts.txt','faster-whisper-0-LICENSE']:shutil.copy2(old/'licenses'/n,D/'licenses'/n)
(D/'licenses/ATTRIBUTION.md').write_text('''# Rights and attribution

Original illustrated Maya/refrigerator story and artwork reused from the approved
fridge-midnight-full-v1 production. No stock footage or third-party song added.
The music and short tones are original locally synthesized arrangements.
Google Gemini Flash TTS / Puck generated synthetic English narration on the
creator's explicit request; no person is being impersonated. This is API output,
not an Apache/MIT voice model. No claim that a paid service is open source.
DejaVu caption font and local faster-whisper ASR license copies are included.
Prior Kokoro speech is absent from this revised soundtrack.
Scientific reference: FDA, Are You Storing Food Safely? See sources.json.
''')
rights={'images':'Approved original still illustrations retained from fridge-midnight-full-v1; output upscaled to 1920×1080.','voice_provider':'Google Gemini Flash TTS','model':plan['model'],'voice':'Puck','voice_roles':'One synthetic storyteller reads narrator, Maya and fridge dialogue.','music':'Original locally synthesized mystery/comedy plucks and tones.','paid_api_calls':S['paid_calls'],'estimated_voice_usd':S['estimated_usd'],'invoice_verified':False,'other_paid_services':False,'automatic_retries':False}
(D/'rights.json').write_text(json.dumps(rights,indent=2)+'\n')
chap_names=['The cold witness','The first honest witness','The missing airspace','The drawer with a past','The innocent-looking container','Before the refrigerator','An actual result','Case closed']
chap=[]
for i,n in enumerate(chap_names):
 at=0 if i==0 else next(t['start'] for t in S['utterances'] if t['scene']==i)
 sec=int(at);chap.append({'time_seconds':sec,'time':f'{sec//60}:{sec%60:02d}','title':n})
description='''The fridge feels cold. The strawberries disagree.

Maya opens a midnight investigation into a refrigerator with an alibi. A
thermometer, a crowded shelf and an old receipt keep changing the case.
But fixing the temperature is only part of the answer.

A funny illustrated story about refrigerator temperature, air circulation,
food storage history, and why looking fine does not prove food is safe.

CHAPTERS
'''+ '\n'.join(c['time']+' '+c['title'] for c in chap)+'''

Source: FDA — Are You Storing Food Safely?
https://www.fda.gov/consumers/consumer-updates/are-you-storing-food-safely

Fictional educational storytelling. Characters, temperature readings and service
outcomes are illustrative, not a real product test or a diagnosis of your fridge.
Follow your appliance instructions and the storage instructions for your food.

AI-generated English narration: Google Gemini Flash TTS, Puck.
Original illustrated story and original background music.

#FoodScience #Explained #FoodStorage
'''
(D/'description-en.txt').write_text(description)
meta={'title':'Your Fridge Is Cold. So Why Is Your Food Going Bad?','description':description,'language':'en-US','category_id':'27','category_name':'Education','made_for_kids':False,'audience_note':'General educational audience; creator retains final upload settings.','duration_seconds':T['duration'],'resolution':'1920x1080','native_illustration_resolution':False,'visual_format':'Still original illustrations with story-led cuts, not articulated body animation.','voice_provider':'Google Gemini Flash TTS','voice':'Puck','voice_speed':'Native default, no time-stretch; brief verified low-energy reaction pauses.','tags':['refrigerator','why food spoils in fridge','food storage','fridge temperature','food safety','refrigerator air circulation','illustrated science','funny explainer','mold in fridge','food spoilage'],'chapters':chap,'status':'Draft upload metadata; no YouTube upload performed.'}
(D/'youtube-metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
readme=f'''# Complete fridge episode — Gemini Flash / Puck

Your Fridge Is Cold. So Why Is Your Food Going Bad?

Runtime {T['duration']:.3f} seconds. 1920×1080, 30 fps, H.264/AAC,
yuv420p, fast-start MP4. Keep the English edition for YouTube publication.

- fridge-gemini-1080p-en.mp4: English speech and English burned captions.
- fridge-gemini-1080p-vi.mp4: English speech and Vietnamese burned captions.
- captions-en.srt / captions-vi.srt: separate subtitle tracks.
- thumbnail.jpg: retained approved illustration, 1280×720, under 2 MB.
- description-en.txt and youtube-metadata.json: ready-to-copy draft upload text.
- fridge-gemini-upload-kit.zip: English MP4 plus thumbnail, captions and metadata.

The approved story, Maya/refrigerator cast, scientific caveats and final door
punchline are unchanged. New Gemini Puck narration replaces all previous voices.
A single storyteller reads every role; no voice imitation. Native speed/pitch
preserved. Eight successful audio calls; estimated ${S['estimated_usd']:.6f},
invoice not accessed. No paid image/transcription/video API or automatic retry.

{len(T['shots'])} static illustrated cuts. The encoded file is Full HD, while original
storyboard panel detail is below native 1080p. Scaling does not recover detail.
This revision preserves the approved still-image storytelling style.

Scientific source and prior independent fact check retained; no new claim or
repair diagnosis. The revoice is not a new independent scientific review.
ASR/text checks and decoder/audio meters are recorded under reports/. These are
not a claim of a human listening review. No YouTube upload was performed.

## Rebuild without paying again

Extract source-project.zip into a folder. Use the free Python environment in
requirements-runtime.txt. Accepted native chapter WAVs and lossless narration
are included. The renderer accepts the saved speech.json/alignment and artwork.
The included paths reflect the production workspace; adapt ROOT/path constants
when rebuilding elsewhere. Do not run record_gemini.py again: it can incur cost.
'''
(D/'README.md').write_text(readme);(P/'README.md').write_text(readme)
shutil.copy2(R/'production/fridge-midnight-full-v1/requirements-runtime.txt',P/'requirements-runtime.txt')
for n in ['record-plan.json','tts-ledger.json']:shutil.copy2(P/'audio'/n,D/'reports'/n)
for n in ['alignment.json','targeted-asr.json','pause-edits.json','revision-review.md','script-equivalence.json','av-review.md']:shutil.copy2(P/'checks'/n,D/'reports'/n)
# Preserve full local rebuild assets, excluding temporary raw/render caches.
with zipfile.ZipFile(D/'source-project.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in P.rglob('*'):
  if not f.is_file() or '__pycache__' in f.parts:continue
  rel=f.relative_to(P)
  if rel.as_posix() in ['assets/mix-raw.wav','assets/narration.wav','assets/narration-native.flac','assets/mix.flac','assets/frames.txt']:continue
  if f.suffix=='.log' or f.suffix=='.progress':continue
  if rel.parts[0]=='assets' and f.suffix=='.jpg' and not f.name.startswith('opening-original-'):continue
  z.write(f,rel)
with zipfile.ZipFile(D/'fridge-gemini-upload-kit.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in ['fridge-gemini-1080p-en.mp4','captions-en.srt','captions-vi.srt','thumbnail.jpg','description-en.txt','youtube-metadata.json','script-en.md','script-vi.md','README.md','rights.json','sources.json','factcheck.md']:
  z.write(D/n,n)
 for folder in ['licenses','reports']:
  for f in (D/folder).rglob('*'):
   if f.is_file() and f.suffix not in ['.jpg','.png']:z.write(f,f.relative_to(D))
files=['fridge-gemini-1080p-en.mp4','fridge-gemini-1080p-vi.mp4','fridge-gemini-upload-kit.zip','source-project.zip','thumbnail.jpg','captions-en.srt','captions-vi.srt']
(D/'SHA256SUMS').write_text(''.join(hashlib.sha256((D/n).read_bytes()).hexdigest()+'  '+n+'\n' for n in files))
shared=Path('/workspace/shared/fridge-gemini-hd-v2');shared.mkdir(parents=True,exist_ok=True)
for n in files+['SHA256SUMS']:shutil.copy2(D/n,shared/n)
print(json.dumps({'runtime_seconds':T['duration'],'cuts':len(T['shots']),'cost_estimate_usd':S['estimated_usd'],'files':{n:(D/n).stat().st_size for n in files}},indent=2))
