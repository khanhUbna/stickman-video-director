from pathlib import Path
import json,re,subprocess,math,shutil,textwrap
import numpy as np,soundfile as sf
P=Path(__file__).resolve().parent;ROOT=P.parents[1];D=ROOT/'deliveries/hot-room-gemini-hd-v3';A=P/'assets';D.mkdir(parents=True,exist_ok=True)
S=json.loads((A/'speech.json').read_text());turns=S['utterances'];duration=math.ceil((S['duration']+1.8)*30)/30
ALIGN=json.loads((P/'checks/alignment.json').read_text())['utterances']
def run(args):
 r=subprocess.run(args,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 if r.returncode:raise RuntimeError(r.stderr.decode(errors='replace')[-3500:])
for scene in range(8):
 board=A/f'board-{scene}.png';pp=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height','-of','json',str(board)]))['streams'][0];pw=pp['width']//2;ph=pp['height']//3
 for panel in range(6):run(['ffmpeg','-v','error','-y','-i',str(board),'-vf',f'crop={pw-6}:{ph-6}:{panel%2*pw+3}:{panel//2*ph+3},scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1','-frames:v','1',str(A/f's{scene}-p{panel}.jpg')])
M={0:[0,1],1:[2,3],2:[4],3:[5],4:[0,1],5:[4],6:[2,3],7:[5,'0:4'],8:[5],9:[0,1,2],10:[3,2],11:[4],12:[4],13:[5,'6:5'],14:[0,4],15:[1],16:[2,3,4],17:[4,'2:5'],18:[5],19:[0,1,2],20:[3],21:[2,4],22:[5,'6:2'],23:[1,2],24:[0],25:[3,4,5],26:[0,1],27:[2,3,4],28:[5,2],29:[0,1,2],30:[3],31:[4]}
def image(t,panel):
 scene=t['scene'];crop=None
 if isinstance(panel,str):
  q=panel.split(':');scene,panel=int(q[0]),int(q[1]);crop=q[2] if len(q)>2 else None
 f=A/f's{scene}-p{panel}.jpg'
 if crop:
  out=A/f's{scene}-p{panel}-{crop}.jpg';x=0 if crop=='left' else 640
  run(['ffmpeg','-v','error','-y','-i',str(f),'-vf',f'crop=640:360:{x}:80,scale=1920:1080:flags=lanczos','-frames:v','1',str(out)]);f=out
 return str(f),scene,panel
shots=[]
for i,t in enumerate(turns):
 start=0 if i==0 else t['start']-.08;end=turns[i+1]['start']-.08 if i+1<len(turns) else duration
 for j,panel in enumerate(M[i]):
  at=round((start+(end-start)*j/len(M[i]))*30)/30;f,scene,p=image(t,panel)
  if not shots or shots[-1]['image']!=f:shots.append(dict(start=at,image=f,turn=i,scene=scene,panel=p))
# Set phrase-led cuts using actual mapped word onsets rather than arbitrary time division.
for tid,phrases in {27:['When','Turn','And'],29:['The','This','No']}.items():
 ts=ALIGN[tid]['words'];starts=[]
 for phrase in phrases:
  hit=next((w['start'] for w in ts if w['word'].strip('.,!?').lower()==phrase.lower()),None);assert hit is not None;starts.append(hit-.08)
 relevant=[s for s in shots if s['turn']==tid]
 for s,at in zip(relevant,starts):s['start']=round(at*30)/30
# The final wide is a single reaction after the final spoken payoff, not another ending.
f,sc,pa=image(turns[-1],5);shots.append(dict(start=round((turns[-1]['end']+.05)*30)/30,image=f,turn=31,scene=sc,panel=pa,ending_reaction=True))
expanded=shots
shots=sorted(expanded,key=lambda s:s['start'])
for i,s in enumerate(shots):s['end']=shots[i+1]['start'] if i+1<len(shots) else duration;assert s['end']>s['start']
(P/'timeline.json').write_text(json.dumps(dict(duration=duration,shots=shots,visual_mode='Static original illustrations with cuts; no articulated body animation.'),indent=2))
(A/'frames.txt').write_text(''.join(f"file '{s['image']}'\nduration {s['end']-s['start']:.6f}\n" for s in shots)+f"file '{shots[-1]['image']}'\n")
a,sr=sf.read(A/('narration.wav' if (A/'narration.wav').exists() else 'narration.flac'),dtype='float32');N=round(duration*sr);voice=np.zeros(N,np.float32);voice[:len(a)]=a;music=np.zeros(N,np.float32);effects=np.zeros(N,np.float32)
def add(stem,at,x,gain):
 k=round(at*sr);n=min(len(x),len(stem)-k)
 if k>=0 and n>0:stem[k:k+n]+=x[:n]*gain
# Original quiet curious plucks. No third-party music or paid service.
for j,at in enumerate(np.arange(.1,duration,.85)):
 freq=[[164.81,196,246.94],[146.83,185,220],[130.81,164.81,196],[146.83,174.61,220]][j//12%4][j%3];t=np.arange(round(sr*.48))/sr
 note=(np.sin(2*np.pi*freq*t)+.12*np.sin(4*np.pi*freq*t))*np.exp(-10*t)*np.minimum(1,t/.008);add(music,at,note,.006)
for at in [turns[3]['start']-.12,turns[20]['start']-.12,turns[31]['end']+.1]:
 t=np.arange(round(sr*.22))/sr;note=np.sin(2*np.pi*880*t)*np.exp(-16*t)*np.minimum(1,t/.006);add(effects,at,note,.014)
fade=np.minimum(1,np.arange(N)/(sr*.5))*np.minimum(1,(N-1-np.arange(N))/(sr*1.5));music*=fade
sf.write(A/'mix-raw.wav',voice+music+effects,sr,subtype='PCM_24');run(['ffmpeg','-v','error','-y','-i',str(A/'mix-raw.wav'),'-af','loudnorm=I=-16:TP=-2:LRA=9','-ar','48000','-c:a','flac',str(A/'mix.flac')])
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
for name in ['script-en.md','script-vi.md','CHANNEL-IDENTITY.md']:shutil.copy2(P/name,D/name)
for name in ['factcheck.md','sources.json']:shutil.copy2(P/'research'/name,D/name)
(P/'checks/assembly.json').write_text(json.dumps(dict(duration=duration,shots=len(shots),illustrated_panels=48,hook_complete_seconds=turns[0]['end'],paid_api_calls=len(json.loads((P/'audio/tts-ledger.json').read_text())),voice_provider='Gemini Flash',voice='Puck',speech_time_stretch=False),indent=2));print('PREPARED',duration,len(shots),flush=True)
for lang in ['en','vi']:
 vf=f"fps=30,scale=in_range=full:out_range=tv,format=yuv420p,subtitles='{D/f'captions-{lang}.srt'}':force_style='FontName=DejaVu Sans,FontSize=23,PrimaryColour=&H00FFFFFF,OutlineColour=&H00181218,BorderStyle=3,Outline=2,Shadow=0,MarginV=24'"
 subprocess.run(['ffmpeg','-v','warning','-y','-progress',str(P/f'checks/render-{lang}.progress'),'-f','concat','-safe','0','-i',str(A/'frames.txt'),'-i',str(A/'mix.flac'),'-vf',vf,'-t',str(duration),'-c:v','libx264','-preset','veryfast','-tune','stillimage','-crf','19','-pix_fmt','yuv420p','-color_range','tv','-threads','3','-c:a','aac','-b:a','128k','-movflags','+faststart',str(D/f'hot-room-gemini-1080p-{lang}.mp4')],check=True)
 print('RENDERED',lang,flush=True)
