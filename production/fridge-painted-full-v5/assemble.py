from pathlib import Path
import json,subprocess,math,re,hashlib,struct,concurrent.futures
P=Path(__file__).resolve().parent;R=P.parents[1];A=P/'assets';D=R/'deliveries/fridge-painted-full-v5'
S=json.loads((A/'speech.json').read_text());U=S['utterances'];ALIGN=json.loads((P/'checks/alignment-reference.json').read_text())['utterances']
duration=340.8
def run(a):
 r=subprocess.run(a,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if r.returncode:raise RuntimeError(r.stderr.decode(errors='replace')[-3500:])
 return r
originals={int(f.name.split('-')[0]):f for f in A.glob('[0-9][0-9]-*.png')}
assert set(originals)==set(range(1,35)),f'Missing full-frame art: {set(range(1,35))-set(originals)}'
def normalize(item):
 i,f=item;b=f.read_bytes();w,h=struct.unpack('>II',b[16:24]);assert w>=1600 and h>=900,'No small storyboard panel crops allowed'
 out=A/f'frame-{i:02d}.jpg'
 run(['ffmpeg','-v','error','-y','-i',str(f),'-vf','scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1','-pix_fmt','yuvj420p','-q:v','1','-frames:v','1','-threads','1',str(out)])
 return {'id':i,'file':f.name,'native_width':w,'native_height':h,'output_width':1920,'output_height':1080,'resampled_to_output':(w,h)!=(1920,1080),'full_frame_source':True,'sha256':hashlib.sha256(b).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:manifest=list(ex.map(normalize,sorted(originals.items())))
(P/'checks/image-resolution.json').write_text(json.dumps(manifest,indent=2)+'\n')
# Image IDs are whole independent drawings. No new pans, zooms or panel crops.
M={0:[1],1:[4],2:[2],3:[2],4:[5],5:[1,6,2],6:[4],7:[5],8:[7,2],9:[4],10:[5],11:[8,5],12:[8],13:[4],14:[8],15:[9,10],16:[10,2],17:[10],18:[11],19:[11,12,13],20:[14,3],21:[3],22:[5],23:[14,3],24:[3],25:[5],26:[15,16],27:[17,18],28:[18],29:[19],30:[20,19],31:[20],32:[19],33:[22,23],34:[24],35:[25],36:[22,21,26],37:[27],38:[26],39:[28,29],40:[28],41:[29],42:[30,31,32],43:[31],44:[32],45:[32,29,32],46:[32],47:[33]}
CUES={5:['At midnight','She keeps','The thermometer'],8:['For food','Fifty is'],11:['Maya opens','There is'],15:['Cold air','She does'],19:['Maya arranges','Only food','Then she'],20:['Under','She checks'],23:['The receipt','It changes'],26:['Proper refrigeration','So the'],27:['She reaches','Finally'],30:['She stops','Maya cannot'],33:['Another photograph','Maya remembers'],36:['Foods that','Maya discards','The empty'],39:['After service','Thirty-eight'],42:['The old','Maya leaves','Those notes'],45:['Maya takes','The refrigerator','She stands']}
def norm(t):return re.sub(r'[^a-z0-9]','',t.lower())
def phrase(tid,query):
 words=ALIGN[tid]['words'];q=[norm(x) for x in query.split()];a=[norm(x['word']) for x in words]
 for j in range(len(a)-len(q)+1):
  if a[j:j+len(q)]==q:return words[j]['start']-.065
 raise ValueError((tid,query))
shots=[]
for tid,u in enumerate(U):
 start=0 if tid==0 else u['start']-.065;end=U[tid+1]['start']-.065 if tid+1<len(U) else u['end']+.1
 ids=M[tid]
 starts=[start+(end-start)*j/len(ids) for j in range(len(ids))]
 if tid in CUES:
  assert len(CUES[tid])==len(ids)
  starts=[phrase(tid,q) for q in CUES[tid]];starts[0]=start
 for at,i in zip(starts,ids):
  at=round(at*30)/30
  if not shots or shots[-1]['image_id']!=i:shots.append({'start':at,'turn':tid,'scene':u['scene'],'image_id':i,'image':str(A/f'frame-{i:02d}.jpg')})
shots.append({'start':round((U[-1]['end']+.10)*30)/30,'turn':47,'scene':7,'image_id':34,'image':str(A/'frame-34.jpg'),'ending_reaction':True})
for i,t in enumerate(shots):
 t['end']=shots[i+1]['start'] if i+1<len(shots) else duration
 assert t['end']>t['start']
T={'duration':duration,'shots':shots,'visual_mode':'Individual full-frame painted illustrations, cuts only; not articulated animation. No vector scenes or burned captions.'}
(P/'timeline.json').write_text(json.dumps(T,indent=2)+'\n')
(A/'frames.txt').write_text(''.join(f"file '{x['image']}'\nduration {x['end']-x['start']:.6f}\n" for x in shots)+f"file '{shots[-1]['image']}'\n")
# Copy the exact accepted Gemini/AAC soundtrack, with original speech speed.
if not (A/'accepted-gemini-audio.m4a').exists():
 run(['ffmpeg','-v','error','-y','-i',str(R/'deliveries/fridge-gemini-hd-v2/fridge-gemini-1080p-en.mp4'),'-map','0:a:0','-vn','-c:a','copy',str(A/'accepted-gemini-audio.m4a')])
cmd=['ffmpeg','-v','warning','-y','-progress',str(P/'checks/render.progress'),'-f','concat','-safe','0','-i',str(A/'frames.txt'),'-i',str(A/'accepted-gemini-audio.m4a'),'-map','0:v:0','-map','1:a:0','-vf','fps=30,scale=in_range=full:out_range=tv,format=yuv420p','-t',str(duration),'-fps_mode','cfr','-c:v','libx264','-preset','veryfast','-tune','stillimage','-crf','17','-pix_fmt','yuv420p','-color_range','tv','-threads','3','-c:a','copy','-movflags','+faststart',str(D/'fridge-painted-1080p-clean.mp4')]
assert not any('subtitles=' in c for c in cmd)
(P/'checks/render-command.json').write_text(json.dumps(cmd,indent=2)+'\n')
print('PREPARED',len(originals),'whole illustrations,',len(shots),'cuts;',duration,'seconds',flush=True)
subprocess.run(cmd,check=True)
print('COMPLETE CLEAN UPLOAD MASTER',flush=True)
