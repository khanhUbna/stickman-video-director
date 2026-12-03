from pathlib import Path
import json,re,subprocess,math,shutil,textwrap
import numpy as np,soundfile as sf
P=Path(__file__).resolve().parent;ROOT=P.parents[1];D=ROOT/'deliveries/laundry-odor-full-v1';A=P/'assets';D.mkdir(parents=True,exist_ok=True);A.mkdir(exist_ok=True)
S=json.loads((A/'speech.json').read_text());turns=S['utterances'];duration=math.ceil((S['duration']+1.8)*30)/30
SCRIPT=ROOT/'production/laundry-odor-script-v1'
def run(args):subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
# Mechanical storyboard-panel extraction for static video assembly; preserve natural proportions.
for scene,source in enumerate(json.loads((P/'boards.json').read_text())):
 board=A/f'board-{scene}.png'
 if Path(source).exists() and Path(source).resolve()!=board.resolve():shutil.copy2(source,board)
 pp=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height','-of','json',str(board)]))['streams'][0];pw=pp['width']//2;ph=pp['height']//3
 for panel in range(6):run(['ffmpeg','-v','error','-y','-i',str(board),'-vf',f'crop={pw-6}:{ph-6}:{panel%2*pw+3}:{panel//2*ph+3},scale=1280:720:force_original_aspect_ratio=increase:flags=lanczos,crop=1280:720,setsar=1','-frames:v','1',str(A/f's{scene}-p{panel}.jpg')])
M={0:[0],1:[1,3],2:[3],3:[3],4:[4],5:[5],6:[0,1,2],7:[4],8:[3,4],9:[5],10:[4],11:[5],12:[0,1],13:[2],14:[3],15:[4],16:[5,3],17:[0],18:[1],19:[1],20:[2,3,4],21:[5],22:[5],23:[0,1],24:[1],25:[1],26:[2,3,4],27:[5,0,5,4],28:[0],29:[1],30:[0,1,2,3],31:[5],32:[5],33:[4,5],34:['3-3',1],35:[2,3],36:[4],37:[3],38:[4],39:[4,5]}
shots=[]
for i,t in enumerate(turns):
 start=0 if i==0 else t['start']-.12;end=turns[i+1]['start']-.12 if i+1<len(turns) else duration
 for j,panel in enumerate(M[i]):
  scene=t['scene']
  if isinstance(panel,str):scene,panel=map(int,panel.split('-'))
  at=round((start+(end-start)*j/len(M[i]))*30)/30;img=str(A/f's{scene}-p{panel}.jpg')
  if not shots or shots[-1]['image']!=img:shots.append(dict(start=at,image=img,turn=i,scene=scene,panel=panel))
# Semantic timing from the reviewed ASR passage: improvement before later warm/humid reversal.
study_start=turns[27]['start']-.12;study_end=turns[28]['start']-.12
shots=[s for s in shots if not (study_start-.01<=s['start']<study_end)]
for at,scene,panel in [(study_start,4,5),(208.0,3,5),(210.5,4,5),(216.0,4,4)]:
 shots.append(dict(start=round(at*30)/30,image=str(A/f's{scene}-p{panel}.jpg'),turn=27,scene=scene,panel=panel))
# Brief and visibly imagined judge cameo, preserving every approved spoken line.
judge_start=round((turns[2]['start']-.12)*30)/30;judge_end=judge_start+1.3
shots=[s for s in shots if not(judge_start<=s['start']<judge_end)]
shots.extend([dict(start=judge_start,image=str(A/'s0-p2.jpg'),turn=2,scene=0,panel=2,imagined_judge=True),dict(start=judge_end,image=str(A/'s0-p3.jpg'),turn=2,scene=0,panel=3)])
shots.sort(key=lambda s:s['start']);expanded=[]
for i,s in enumerate(shots):
 end=shots[i+1]['start'] if i+1<len(shots) else duration;expanded.append(s)
 if end-s['start']>10:
  f=A/f'detail-{i:03d}.jpg';run(['ffmpeg','-v','error','-y','-i',s['image'],'-vf','crop=1120:630:80:20,scale=1280:720:flags=lanczos','-frames:v','1',str(f)])
  expanded.append(dict(s,start=round((s['start']+end)/2*30)/30,image=str(f),detail=True))
shots=expanded
for i,s in enumerate(shots):s['end']=shots[i+1]['start'] if i+1<len(shots) else duration
(P/'timeline.json').write_text(json.dumps(dict(duration=duration,shots=shots,judge_cameo_seconds=1.3),indent=2))
(A/'frames.txt').write_text(''.join(f"file '{s['image']}'\nduration {s['end']-s['start']:.6f}\n" for s in shots)+f"file '{shots[-1]['image']}'\n")
a,sr=sf.read(A/'narration.wav',dtype='float32');N=round(duration*sr);voice=np.zeros(N,np.float32);voice[:len(a)]=a;music=np.zeros(N,np.float32);effects=np.zeros(N,np.float32);rng=np.random.default_rng(1251)
def add(stem,at,a,gain):
 k=round(at*sr);n=min(len(a),len(stem)-k)
 if k>=0 and n>0:stem[k:k+n]+=a[:n]*gain
for j,at in enumerate(np.arange(.2,duration,.72)):
 f=[[164.81,196,220],[146.83,185,220],[130.81,164.81,196],[146.83,174.61,220]][j//12%4][j%3];t=np.arange(round(sr*.45))/sr
 note=(np.sin(2*np.pi*f*t)+.12*np.sin(4*np.pi*f*t))*np.exp(-11*t)*np.minimum(1,t/.008);add(music,at,note,.005)
# Original comic gavel and recurring completion chime, intentionally quiet under speech.
t=np.arange(round(sr*.16))/sr;gavel=(np.sin(2*np.pi*160*t)+.15*rng.normal(size=len(t)))*np.exp(-28*t)*np.minimum(1,t/.005);add(effects,judge_start+.12,gavel,.021)
chime=np.zeros(round(sr*.38),np.float32)
for at,f in [(0,783.99),(.11,987.77),(.22,1174.66)]:
 t=np.arange(round(sr*.15))/sr;p=round(at*sr);note=np.sin(2*np.pi*f*t)*np.exp(-20*t)*np.minimum(1,t/.004);chime[p:p+len(note)]+=note.astype(np.float32)
add(effects,turns[30]['start']+3.6,chime,.025);add(effects,turns[38]['end']+.02,chime,.025)
fade=np.minimum(1,np.arange(N)/(sr*.5))*np.minimum(1,(N-1-np.arange(N))/(sr*1.5));music*=fade
sf.write(A/'mix-raw.wav',voice+music+effects,sr,subtype='PCM_24');run(['ffmpeg','-v','error','-y','-i',str(A/'mix-raw.wav'),'-af','loudnorm=I=-16:TP=-2:LRA=9','-ar','48000','-c:a','flac',str(A/'mix.flac')])
def stamp(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def chunks(text,limit,lang):
 if lang=='vi':tokens=re.findall(r'vi sinh vật|vải tổng hợp|vi khuẩn|nước giặt|máy giặt|chất liệu|quá trình|làm khô|mùi hôi|thời gian|nhắc lại|\S+',text)
 else:tokens=text.split()
 out=[];cur=[]
 for word in tokens:
  if cur and len(' '.join(cur+[word]))>limit:out.append(' '.join(cur));cur=[]
  cur.append(word)
  if re.search(r'[.!?]$',word) and len(' '.join(cur))>15:out.append(' '.join(cur));cur=[]
 if cur:out.append(' '.join(cur))
 return out
study_spans=[s for s in shots if s['scene']==4 and s['panel']==5]
enable='+'.join(f"between(t,{s['start']:.3f},{s['end']:.3f})" for s in study_spans)
for lang in ['en','vi']:
 rows=[]
 for t in turns:
  c=chunks(t['text'] if lang=='en' else t['vi'],65 if lang=='en' else 70,lang);total=sum(len(q) for q in c);cursor=t['start']
  for q in c:
   end=cursor+(t['end']-t['start'])*len(q)/total;rows.append((cursor,end,'\n'.join(textwrap.wrap(q,width=36 if lang=='en' else 40))));cursor=end
 (D/f'captions-{lang}.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(st)} --> {stamp(en)}\n{txt}' for i,(st,en,txt) in enumerate(rows))+'\n')
 note=('Study illustration: 72 h chamber drying\nTemperature AND humidity differed' if lang=='en' else 'Minh họa nghiên cứu: phơi buồng 72 giờ\nCả nhiệt độ và độ ẩm đều khác nhau')
 (A/f'study-{lang}.txt').write_text(note)
# Copy approved text and source notes without modifying narration.
for lang in ['en','vi']:shutil.copy2(SCRIPT/f'script/script-{lang}.md',D/f'script-{lang}.md')
shutil.copy2(SCRIPT/'research/sources.json',D/'sources.json');shutil.copy2(SCRIPT/'checks/editorial-review.md',D/'script-editorial-review.md')
(P/'checks/assembly.json').write_text(json.dumps(dict(duration=duration,shots=len(shots),generated_panels=42,judge_seconds=1.3,hook_complete_seconds=turns[0]['end'],paid_api_calls=0),indent=2));print('PREPARED',duration,len(shots),flush=True)
for lang in ['en','vi']:
 vf=f"fps=30,scale=in_range=full:out_range=tv,format=yuv420p,drawbox=x=8:y=10:w=810:h=65:color=black@0.62:t=fill:enable='{enable}',drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:textfile='{A/f'study-{lang}.txt'}':fontsize=22:fontcolor=white:x=20:y=18:enable='{enable}',subtitles='{D/f'captions-{lang}.srt'}':force_style='FontName=DejaVu Sans,FontSize=23,PrimaryColour=&H00FFFFFF,OutlineColour=&H00181218,BorderStyle=3,Outline=2,Shadow=0,MarginV=24'"
 subprocess.run(['ffmpeg','-v','warning','-y','-f','concat','-safe','0','-i',str(A/'frames.txt'),'-i',str(A/'mix.flac'),'-vf',vf,'-t',str(duration),'-c:v','libx264','-preset','veryfast','-tune','stillimage','-crf','21','-pix_fmt','yuv420p','-color_range','tv','-threads','3','-c:a','aac','-b:a','128k','-movflags','+faststart',str(D/f'laundry-full-{lang}.mp4')],check=True)
 print('RENDERED',lang,flush=True)
