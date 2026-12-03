from pathlib import Path
import json,re,subprocess,math,shutil,textwrap
import numpy as np,soundfile as sf
P=Path(__file__).resolve().parent;ROOT=P.parents[1];D=ROOT/'deliveries/fridge-midnight-full-v1';A=P/'assets';D.mkdir(parents=True,exist_ok=True)
S=json.loads((A/'speech.json').read_text());turns=S['utterances'];duration=math.ceil((S['duration']+1.8)*30)/30
preview=ROOT/'production/fridge-midnight-preview-v1'
def run(args):subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
# Unify all static assets to JPEG, preserving the approved opening compositions.
for panel in range(6):
 source=preview/f'assets/scene-{panel}.png'
 if source.exists():run(['ffmpeg','-v','error','-y','-i',str(source),'-frames:v','1',str(A/f's0-p{panel}.jpg')])
 else:
  sheet=ROOT/'deliveries/fridge-midnight-preview-v1/storyboard.png'
  pp=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height','-of','json',str(sheet)]))['streams'][0];ww=pp['width']//2;hh=pp['height']//3
  run(['ffmpeg','-v','error','-y','-i',str(sheet),'-vf',f'crop={ww-6}:{hh-6}:{panel%2*ww+3}:{panel//2*hh+3},scale=1280:720,setsar=1','-frames:v','1',str(A/f's0-p{panel}.jpg')])
boards=json.loads((P/'boards.json').read_text())
for scene,board in enumerate(boards,start=1):
 cached=A/f'board-{scene}.png'
 if Path(board).exists() and Path(board).resolve()!=cached.resolve():shutil.copy2(board,cached)
 board=str(cached)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height','-of','json',board]))['streams'][0];pw=probe['width']//2;ph=probe['height']//3
 for panel in range(6):run(['ffmpeg','-v','error','-y','-i',board,'-vf',f'crop={pw-6}:{ph-6}:{panel%2*pw+3}:{panel//2*ph+3},scale=1280:720:flags=lanczos,setsar=1','-frames:v','1',str(A/f's{scene}-p{panel}.jpg')])
M={5:[0,2,3],6:[1],7:[1],8:[4,2,5],9:[5],10:[5],11:[0,1],12:[2],13:[2],14:[2],15:[3,4],16:['0-4',4],17:[4],18:['3-0'],19:[0,1,2],20:[3,2],21:[5],22:[5],23:[3,5],24:[5],25:[5],26:['1-4',0],27:[1,2],28:[2],29:[3],30:[4,5],31:[5],32:[5],33:[0,1,2],34:[2],35:[3],36:[0,4,5],37:[5],38:[5],39:[0,1,2],40:[0],41:[2],42:[3,4,5],43:[5],44:[5],45:[0,1,3],46:[2],47:[4]}
prev=json.loads((preview/'timing.json').read_text());shots=[]
for i,start in enumerate(prev['cuts'][:-1]):shots.append(dict(start=round(start*30)/30,image=str(A/f's0-p{i}.jpg'),scene=0,panel=i,turn=0))
for i,t in enumerate(turns[5:],start=5):
 start=20 if i==5 else t['start']-.12;end=turns[i+1]['start']-.12 if i+1<len(turns) else t['end']+.15
 for j,panel in enumerate(M[i]):
  scene=t['scene']
  if isinstance(panel,str):scene,panel=map(int,panel.split('-'))
  at=round((start+(end-start)*j/len(M[i]))*30)/30;img=str(A/f's{scene}-p{panel}.jpg')
  if shots[-1]['image']!=img:shots.append(dict(start=at,image=img,turn=i,scene=scene,panel=panel))
shots.append(dict(start=round((turns[-1]['end']+.15)*30)/30,image=str(A/'s7-p5.jpg'),turn=47,scene=7,panel=5))
# Static detail cuts prevent long narration from holding one composition. No animated zooms.
expanded=[]
for i,s in enumerate(shots):
 end=shots[i+1]['start'] if i+1<len(shots) else duration;expanded.append(s)
 if end-s['start']>10:
  f=A/f'detail-{i:03d}.jpg';run(['ffmpeg','-v','error','-y','-i',s['image'],'-vf','crop=1100:618:90:20,scale=1280:720:flags=lanczos','-frames:v','1',str(f)])
  expanded.append(dict(s,start=round((s['start']+end)/2*30)/30,image=str(f),detail=True))
shots=expanded
for i,s in enumerate(shots):s['end']=shots[i+1]['start'] if i+1<len(shots) else duration
(P/'timeline.json').write_text(json.dumps(dict(duration=duration,shots=shots),indent=2))
(A/'frames.txt').write_text(''.join(f"file '{s['image']}'\nduration {s['end']-s['start']:.6f}\n" for s in shots)+f"file '{shots[-1]['image']}'\n")
# Original understated mystery/comedy score. Opening already has accepted score, so don't double it.
a,sr=sf.read(A/'narration.wav',dtype='float32');N=round(duration*sr);voice=np.zeros(N,np.float32);voice[:len(a)]=a;music=np.zeros(N,np.float32);effects=np.zeros(N,np.float32)
def add(stem,at,a,gain):
 k=round(at*sr);n=min(len(a),len(stem)-k)
 if k>=0 and n>0:stem[k:k+n]+=a[:n]*gain
for j,at in enumerate(np.arange(20.3,duration,.8)):
 f=[[164.81,196,220],[146.83,174.61,220],[130.81,164.81,196],[146.83,185,220]][j//12%4][j%3];t=np.arange(round(sr*.5))/sr
 note=(np.sin(2*np.pi*f*t)+.15*np.sin(4*np.pi*f*t))*np.exp(-10*t)*np.minimum(1,t/.008);add(music,at,note,.0055)
for idx in [16,20,27,39]:
 t=np.arange(round(sr*.12))/sr;note=np.sin(2*np.pi*950*t)*np.exp(-30*t);add(effects,turns[idx]['start'],note,.018)
fade=np.minimum(1,np.arange(N)/(sr*.5))*np.minimum(1,(N-1-np.arange(N))/(sr*1.5));music*=fade
sf.write(A/'mix-raw.wav',voice+music+effects,sr,subtype='PCM_24')
run(['ffmpeg','-v','error','-y','-i',str(A/'mix-raw.wav'),'-af','loudnorm=I=-16:TP=-2:LRA=9','-ar','48000','-c:a','flac',str(A/'mix.flac')])
def stamp(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def chunks(text,limit):
 out=[];cur=[]
 for word in text.split():
  if cur and len(' '.join(cur+[word]))>limit:out.append(' '.join(cur));cur=[]
  cur.append(word)
  if re.search(r'[.!?]$',word) and len(' '.join(cur))>15:out.append(' '.join(cur));cur=[]
 if cur:out.append(' '.join(cur))
 return out
for lang in ['en','vi']:
 opening=(ROOT/f'deliveries/fridge-midnight-preview-v1/captions-{lang}.srt').read_text().strip().split('\n\n');rows=[]
 for t in turns[5:]:
  c=chunks(t['text'] if lang=='en' else t['vi'],65 if lang=='en' else 70);total=sum(len(q) for q in c);cursor=t['start']
  for q in c:
   end=cursor+(t['end']-t['start'])*len(q)/total;rows.append((cursor,end,'\n'.join(textwrap.wrap(q,width=36 if lang=='en' else 40))));cursor=end
 (D/f'captions-{lang}.srt').write_text('\n\n'.join(opening+[f'{i+len(opening)+1}\n{stamp(st)} --> {stamp(en)}\n{txt}' for i,(st,en,txt) in enumerate(rows)])+'\n')
for f in ['script-en.md','script-vi.md']:shutil.copy2(P/f,D/f)
shutil.copy2(P/'research/factcheck.md',D/'factcheck.md')
(P/'checks/assembly.json').write_text(json.dumps(dict(duration=duration,shots=len(shots),generated_panels=48,unused_panels=['s2-p5 countertop thermometer','s3-p4 ambiguous old photograph'],paid_api_calls=0),indent=2));print('PREPARED',duration,len(shots),flush=True)
for lang in ['en','vi']:
 vf=f"fps=30,scale=in_range=full:out_range=tv,format=yuv420p,subtitles='{D/f'captions-{lang}.srt'}':force_style='FontName=DejaVu Sans,FontSize=23,PrimaryColour=&H00FFFFFF,OutlineColour=&H00181218,BorderStyle=3,Outline=2,Shadow=0,MarginV=24'"
 subprocess.run(['ffmpeg','-v','warning','-y','-f','concat','-safe','0','-i',str(A/'frames.txt'),'-i',str(A/'mix.flac'),'-vf',vf,'-t',str(duration),'-c:v','libx264','-preset','veryfast','-tune','stillimage','-crf','21','-pix_fmt','yuv420p','-color_range','tv','-threads','3','-c:a','aac','-b:a','128k','-movflags','+faststart',str(D/f'fridge-full-{lang}.mp4')],check=True)
 print('RENDERED',lang,flush=True)
