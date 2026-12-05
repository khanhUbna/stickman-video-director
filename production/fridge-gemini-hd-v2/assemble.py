from pathlib import Path
import json,re,subprocess,math,shutil,textwrap
import numpy as np,soundfile as sf
P=Path(__file__).resolve().parent;ROOT=P.parents[1];D=ROOT/'deliveries/fridge-gemini-hd-v2';A=P/'assets';D.mkdir(parents=True,exist_ok=True)
S=json.loads((A/'speech.json').read_text());turns=S['utterances'];duration=math.ceil((S['duration']+1.8)*30)/30
ALIGN=json.loads((P/'checks/alignment.json').read_text())['utterances']
def run(args):subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
# Normalize every concat input before timeline assembly. Mixed source dimensions
# reset FFmpeg's fps filter and can leave missing frame intervals at chapter joins.
for panel in range(6):
 run(['ffmpeg','-v','error','-y','-i',str(A/f'opening-original-{panel}.jpg'),'-vf','scale=1920:1080:flags=lanczos,setsar=1','-pix_fmt','yuvj420p','-pix_fmt','yuvj420p','-frames:v','1',str(A/f's0-p{panel}.jpg')])
# Re-extract original boards; retain approved opening compositions.
for scene in range(1,8):
 board=A/f'board-{scene}.png'
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height','-of','json',str(board)]))['streams'][0];pw=probe['width']//2;ph=probe['height']//3
 for panel in range(6):run(['ffmpeg','-v','error','-y','-i',str(board),'-vf',f'crop={pw-6}:{ph-6}:{panel%2*pw+3}:{panel//2*ph+3},scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1','-pix_fmt','yuvj420p','-frames:v','1',str(A/f's{scene}-p{panel}.jpg')])
M={0:[0,1],1:[2],2:[3,4],3:[4],4:[5],5:[0,2,3],6:[1],7:[1],8:[4,2,5],9:[5],10:[5],11:[0,1],12:[2],13:[2],14:[2],15:[3,4],16:['0-4',4],17:[4],18:['3-0'],19:[0,1,2],20:[3,2],21:[5],22:[5],23:[3,5],24:[5],25:[5],26:['1-4',0],27:[1,2],28:[2],29:[3],30:[4,5],31:[5],32:[5],33:[0,1,2],34:[2],35:[3],36:[0,4,5],37:[5],38:[5],39:[0,1,2],40:[0],41:[2],42:[3,4,5],43:[5],44:[5],45:[0,1,3],46:[2],47:[4]}
shots=[]
for i,t in enumerate(turns):
 start=0 if i==0 else t['start']-.08;end=turns[i+1]['start']-.08 if i+1<len(turns) else t['end']+.15
 for j,panel in enumerate(M[i]):
  scene=t['scene']
  if isinstance(panel,str):scene,panel=map(int,panel.split('-'))
  at=round((start+(end-start)*j/len(M[i]))*30)/30;img=str(A/f's{scene}-p{panel}.jpg')
  if not shots or shots[-1]['image']!=img:shots.append(dict(start=at,image=img,turn=i,scene=scene,panel=panel))
shots.append(dict(start=round((turns[-1]['end']+.15)*30)/30,image=str(A/'s7-p5.jpg'),turn=47,scene=7,panel=5))
# Static detail cuts prevent long narration from holding one composition. No animated zooms.
expanded=[]
for i,s in enumerate(shots):
 end=shots[i+1]['start'] if i+1<len(shots) else duration;expanded.append(s)
 if end-s['start']>10:
  f=A/f'detail-{i:03d}.jpg';run(['ffmpeg','-v','error','-y','-i',s['image'],'-vf','scale=1920:1080,crop=1650:928:135:30,scale=1920:1080:flags=lanczos','-pix_fmt','yuvj420p','-frames:v','1',str(f)])
  expanded.append(dict(s,start=round((s['start']+end)/2*30)/30,image=str(f),detail=True))
shots=expanded
for i,s in enumerate(shots):s['end']=shots[i+1]['start'] if i+1<len(shots) else duration
(P/'timeline.json').write_text(json.dumps(dict(duration=duration,shots=shots),indent=2))
(A/'frames.txt').write_text(''.join(f"file '{s['image']}'\nduration {s['end']-s['start']:.6f}\n" for s in shots)+f"file '{shots[-1]['image']}'\n")
# Original quiet mystery/comedy score under all new narration.
a,sr=sf.read(A/'narration.flac',dtype='float32');N=round(duration*sr);voice=np.zeros(N,np.float32);voice[:len(a)]=a;music=np.zeros(N,np.float32);effects=np.zeros(N,np.float32)
def add(stem,at,a,gain):
 k=round(at*sr);n=min(len(a),len(stem)-k)
 if k>=0 and n>0:stem[k:k+n]+=a[:n]*gain
for j,at in enumerate(np.arange(.25,duration,.8)):
 f=[[164.81,196,220],[146.83,174.61,220],[130.81,164.81,196],[146.83,185,220]][j//12%4][j%3];t=np.arange(round(sr*.5))/sr
 note=(np.sin(2*np.pi*f*t)+.15*np.sin(4*np.pi*f*t))*np.exp(-10*t)*np.minimum(1,t/.008);add(music,at,note,.0055)
for idx in [16,20,27,39]:
 t=np.arange(round(sr*.12))/sr;note=np.sin(2*np.pi*950*t)*np.exp(-30*t);add(effects,turns[idx]['start'],note,.018)
fade=np.minimum(1,np.arange(N)/(sr*.5))*np.minimum(1,(N-1-np.arange(N))/(sr*1.5));music*=fade
sf.write(A/'mix-raw.wav',voice+music+effects,sr,subtype='PCM_24')
run(['ffmpeg','-v','error','-y','-i',str(A/'mix-raw.wav'),'-af','loudnorm=I=-16:TP=-2:LRA=9','-ar','48000','-c:a','flac',str(A/'mix.flac')])
def stamp(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def chunks(tokens,limit):
 out=[];cur=[]
 for i,w in enumerate(tokens):
  if cur and len(' '.join(tokens[j] for j in cur+[i]))>limit:
   weak={'the','a','an','of','to','with','and','or','their','its','your','than','from','in','on','at','for'} if lang=='en' else {'và','của','với','để','từ','khi','trong','ngoài','nhưng','mà','bên'}
   carry=[]
   while len(cur)>1 and tokens[cur[-1]].lower().strip(',') in weak:carry.insert(0,cur.pop())
   out.append(cur);cur=carry
  cur.append(i)
  if re.search(r'[.!?]$',w):out.append(cur);cur=[]
 if cur:out.append(cur)
 return out
for lang in ['en','vi']:
 rows=[]
 for t,ali in zip(turns,ALIGN):
  if lang=='en':
   words=ali['words'];tokens=[w['word'] for w in words]
   for group in chunks(tokens,64):
    st=words[group[0]]['start'];en=words[group[-1]]['end'];txt=' '.join(tokens[j] for j in group);rows.append((st,en,'\n'.join(textwrap.wrap(txt,width=36))))
  else:
   # Translate complete sentences using actual English sentence boundaries. Long
   # translated sentences are split proportionally inside their spoken interval.
   enwords=ali['words'];egroups=[];cur=[]
   for i,w in enumerate(enwords):
    cur.append(i)
    if re.search(r'[.!?]$',w['word']):egroups.append(cur);cur=[]
   if cur:egroups.append(cur)
   vi=re.split(r'(?<=[.!?])\s+',t['vi'])
   if len(vi)!=len(egroups):vi=[t['vi']];egroups=[list(range(len(enwords)))]
   for text,g in zip(vi,egroups):
    st=enwords[g[0]]['start'];en=enwords[g[-1]]['end'];tokens=text.split();parts=chunks(tokens,70);total=sum(len(' '.join(tokens[j] for j in z)) for z in parts);cursor=st
    for z in parts:
     q=' '.join(tokens[j] for j in z);end=cursor+(en-st)*len(q)/total;rows.append((cursor,end,'\n'.join(textwrap.wrap(q,width=40))));cursor=end
  # speech order is fixed; small ASR overlaps are clamped without changing words.
 rows.sort(key=lambda r:r[0])
 # Merge short/fast cues within the same speaker turn and retain words verbatim.
 def owner(at):return next((t['id'] for t in turns if t['start']-.03<=at<=t['end']+.03),-1)
 merged=[];i=0;limit=70 if lang=='en' else 80
 while i<len(rows):
  st,en,txt=rows[i];txt=txt.replace('\n',' ');who=owner(st);i+=1
  while i<len(rows) and (en-st<.8 or len(txt)/max(.05,en-st)>(22 if lang=='en' else 25)):
   ns,ne,nt=rows[i];nt=nt.replace('\n',' ')
   if owner(ns)!=who or len(txt+' '+nt)>limit:break
   txt+=' '+nt;en=ne;i+=1
  merged.append((st,en,txt))
 clean=[]
 for i,(st,en,txt) in enumerate(merged):
  nxt=merged[i+1][0]-.025 if i+1<len(merged) else duration
  en=min(nxt,max(en,min(en+.35,st+.85)))
  if clean:st=max(st,clean[-1][1])
  en=max(st+.02,en);clean.append((st,min(en,duration),'\n'.join(textwrap.wrap(txt,width=36 if lang=='en' else 40))))
 (D/f'captions-{lang}.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(st)} --> {stamp(en)}\n{txt}' for i,(st,en,txt) in enumerate(clean))+'\n')
for f in ['script-en.md','script-vi.md']:shutil.copy2(P/f,D/f)
shutil.copy2(P/'research/factcheck.md',D/'factcheck.md')
(P/'checks/assembly.json').write_text(json.dumps(dict(duration=duration,shots=len(shots),generated_panels=48,unused_panels=['s2-p5 countertop thermometer','s3-p4 ambiguous old photograph'],paid_api_calls=len(json.loads((P/'audio/tts-ledger.json').read_text())),voice_provider='Gemini Flash',voice='Puck',speech_time_stretch=False,hook_end=turns[0]['end']),indent=2));print('PREPARED',duration,len(shots),flush=True)
for lang in ['en','vi']:
 vf=f"scale=1920:1080:flags=lanczos,setsar=1,fps=30,scale=in_range=full:out_range=tv,format=yuv420p,subtitles='{D/f'captions-{lang}.srt'}':force_style='FontName=DejaVu Sans,FontSize=23,PrimaryColour=&H00FFFFFF,OutlineColour=&H00181218,BorderStyle=3,Outline=2,Shadow=0,MarginV=24'"
 subprocess.run(['ffmpeg','-v','warning','-y','-progress',str(P/f'checks/render-{lang}.progress'),'-f','concat','-safe','0','-i',str(A/'frames.txt'),'-i',str(A/'mix.flac'),'-vf',vf,'-t',str(duration),'-fps_mode','cfr','-c:v','libx264','-preset','veryfast','-tune','stillimage','-crf','19','-pix_fmt','yuv420p','-color_range','tv','-threads','3','-c:a','aac','-b:a','128k','-movflags','+faststart',str(D/f'fridge-gemini-1080p-{lang}.mp4')],check=True)
 print('RENDERED',lang,flush=True)
