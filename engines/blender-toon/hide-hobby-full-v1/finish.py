from pathlib import Path
import json,re,math,subprocess,wave,hashlib,shutil,difflib
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;R=P.parents[2];D=R/'deliveries/blender-hide-hobby-full-v1';D.mkdir(exist_ok=True,parents=True)
speech=json.loads((P/'assets/speech.json').read_text());paras=speech['utterances'];duration=speech['duration'];N=math.ceil(duration*12)
def norm(s):return re.sub('[^a-z0-9]','',s.lower())
def ts(t):
 n=round(t*1000);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
words=(P/'script/script-en.txt').read_text().split();asr=json.loads((P/'assets/asr-words.json').read_text());matches=difflib.SequenceMatcher(None,[norm(w) for w in words],[norm(w['word']) for w in asr],autojunk=False);aligned=[None]*len(words);hits=0
for a,b,n in matches.get_matching_blocks():
 for k in range(n):aligned[a+k]=(asr[b+k]['start'],asr[b+k]['end']);hits+=1
cursor=0;vparas=(P/'script/script-vi.txt').read_text().strip().split('\n\n');ecues=[];vcues=[]
def chunks(ws):
 out=[];a=[]
 for w in ws:
  if a and (len(a)>=8 or len(' '.join(a+[w]))>48):out.append(a);a=[]
  a.append(w)
  if len(a)>=4 and w.endswith(('.', '?', '!', ',')):out.append(a);a=[]
 if a:out.append(a)
 return out
for j,p in enumerate(paras):
 ws=p['text'].split();local=aligned[cursor:cursor+len(ws)];cursor+=len(ws)
 for k in range(len(ws)):
  if local[k] is None:
   prev=next((local[z][1] for z in range(k-1,-1,-1) if local[z] is not None),p['start']);nxt=next((local[z][0] for z in range(k+1,len(ws)) if local[z] is not None),p['end']);local[k]=(prev,max(prev+.06,min(nxt,prev+(p['end']-p['start'])/len(ws))))
 k=0
 for ch in chunks(ws):
  a=max(p['start'],local[k][0]);b=min(p['end']+.05,max(a+.15,local[k+len(ch)-1][1]));
  if not (p['start']<=a<b<=p['end']+.051):a=p['start']+(p['end']-p['start'])*k/len(ws);b=p['start']+(p['end']-p['start'])*(k+len(ch))/len(ws)
  ecues.append([a,b,' '.join(ch)]);k+=len(ch)
 vw=vparas[j].split();k=0
 for ch in chunks(vw):
  a=p['start']+(p['end']-p['start'])*k/len(vw);k+=len(ch);b=p['start']+(p['end']-p['start'])*k/len(vw);vcues.append([a,b,' '.join(ch)])
for lang,cues in [('en',ecues),('vi',vcues)]:
 for k in range(len(cues)-1):cues[k][1]=min(cues[k][1],cues[k+1][0])
 assert all(b>a for a,b,_ in cues), 'Invalid caption interval'
 text='\n\n'.join(f'{i+1}\n{ts(a)} --> {ts(b)}\n{t}' for i,(a,b,t) in enumerate(cues) if b>a)+'\n';(D/f'captions-{lang}.srt').write_text(text)
with wave.open(str(P/'assets/narration.wav')) as f:rate=f.getframerate();voice=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768
mix=voice*.87;rng=np.random.default_rng(61)
for j,p in enumerate(paras):
 notes=[(196,247,294),(220,262,330),(175,220,262),(196,247,330)][j%4]
 for at in np.arange(p['start'],p['end'],4):
  n=min(int(rate*2),len(mix)-int(at*rate));x=np.arange(n)/rate;z=sum(np.sin(2*np.pi*h*x) for h in notes)/3*.009*np.exp(-x*2.2);i=int(at*rate);mix[i:i+n]+=z
 if j in [0,19]:
  at=p['start']+(p['end']-p['start'])*(.35 if j==0 else .25);n=int(rate*.35);x=np.arange(n)/rate;i=int(at*rate);mix[i:i+n]+=.012*np.sin(2*np.pi*(180*x+15*x*x))*np.sin(np.pi*x/.35)**2
with wave.open(str(P/'assets/mix.wav'),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes((mix.clip(-.98,.98)*32767).astype('<i2').tobytes())
if '--prepare-only' in __import__('sys').argv:print(json.dumps({'duration':duration,'words':len(words),'asr_match':hits/len(words),'en_cues':len(ecues),'vi_cues':len(vcues)}));raise SystemExit(0)
assert len(list((P/'frames').glob('*.jpg')))==N,('Incomplete render',N)
master=D/'master.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-framerate','12','-i',str(P/'frames/%05d.jpg'),'-i',str(P/'assets/mix.wav'),'-vf','fps=24','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','160k','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-t',str(duration),'-movflags','+faststart',str(master)],check=True)
for lang in ['en','vi']:
 v=D/('why-you-hide-things-full-english.mp4' if lang=='en' else 'why-you-hide-things-full-vietnamese-subs.mp4');style="FontName=DejaVu Sans,FontSize=16,Outline=1.5,Shadow=0,Alignment=2,MarginV=22"
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(master),'-vf',f"subtitles={D/f'captions-{lang}.srt'}:force_style='{style}'",'-c:v','libx264','-preset','fast','-crf','18','-c:a','copy','-movflags','+faststart',str(v)],check=True)
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(v),'-f','null','-'],check=True)
poses=json.loads((P/'reports/poses.json').read_text());assert len(poses)==N and not any(x['reach_errors'] for x in poses)
report=dict(duration_seconds=duration,spoken_words=len(words),renderer='Blender4.3.2 Workbench local',native_resolution=[1280,720],animation_pose_hz=12,output_fps=24,source_frames=N,paragraphs=len(paras),shots=60,paid_api_calls=0,voices='Kokoro am_michael, English in both versions',english_asr_exact_token_match=hits/len(words),caption_note='English times aligned to local ASR matched to exact script; unmatched tokens interpolated. Vietnamese semantic cues interpolated within measured paragraphs.',full_decode_both_versions=True,unreachable_poses=0,youtube_published=False,review_scope='Technical decode and source-pose audit; sampled encoded stills separate from human full-speed approval')
(D/'QA.json').write_text(json.dumps(report,indent=2)+'\n')
for page in range(2):
 sheet=Image.new('RGB',(1280,1030),'white');d=ImageDraw.Draw(sheet)
 for slot,j in enumerate(range(page*10,min((page+1)*10,20))):
  t=paras[j]['start']+.6*(paras[j]['end']-paras[j]['start']);f=P/f'reports/encoded-{j:02d}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(D/'why-you-hide-things-full-english.mp4'),'-frames:v','1',str(f)],check=True);im=Image.open(f);im.thumbnail((426,240));xy=((slot%3)*426,(slot//3)*255);sheet.paste(im,xy);d.text((xy[0]+5,xy[1]+240),f'Paragraph{j+1} {t:.1f}s',fill='black')
 sheet.save(D/f'preview-{page+1}.jpg')
S=Path('/workspace/shared/blender-hide-hobby-full-v1');S.mkdir(exist_ok=True)
for f in D.iterdir():
 if f.is_file():shutil.copyfile(f,S/f.name)
print(json.dumps(report,indent=2),flush=True)
