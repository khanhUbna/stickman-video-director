from pathlib import Path
import json,subprocess,textwrap,math,hashlib,shutil
import numpy as np,wave
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;R=P.parents[2];D=R/'deliveries/blender-hide-hobby-preview-v1';D.mkdir(parents=True,exist_ok=True)
speech=json.loads((P/'assets/speech.json').read_text());rows=speech['utterances'];vi=['Cuối cùng, bạn cũng bắt đầu học vẽ.','Rồi có người bước vào phòng, và bạn đóng tab.','Bạn đâu làm gì sai.','Vậy tại sao lại có cảm giác vừa bị bắt gặp?','Mới một lát trước, bạn còn hào hứng.','Giờ bạn chỉ mong họ chưa thấy bàn tay sáu ngón mình vừa vẽ.']
def ts(x):
 n=round(x*1000);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
# Exact utterance bounds; internal semantic splits are proportionally estimated.
phrases_en=[[rows[0]['text']],['Then someone walks into the room,','and you close the tab.'],[rows[2]['text']],[rows[3]['text']],[rows[4]['text']],["Now you're hoping they didn't see",'the hand you drew with six fingers.']]
phrases_vi=[[vi[0]],['Rồi có người bước vào phòng,','và bạn đóng tab.'],[vi[2]],[vi[3]],[vi[4]],['Giờ bạn chỉ mong họ chưa thấy','bàn tay sáu ngón mình vừa vẽ.']]
for lang,groups in [('en',phrases_en),('vi',phrases_vi)]:
 cues=[]
 for r,eng,texts in zip(rows,phrases_en,groups):
  weights=[len(t.split()) for t in eng];total=sum(weights);cursor=r['start']
  for text,w in zip(texts,weights):
   end=cursor+(r['end']-r['start'])*w/total;cues.append((cursor,end,text));cursor=end
 blocks=[f'{i+1}\n{ts(a)} --> {ts(b)}\n{t}' for i,(a,b,t) in enumerate(cues)]
 (D/f'captions-{lang}.srt').write_text('\n\n'.join(blocks)+'\n')
with wave.open(str(P/'assets/narration.wav')) as f:rate=f.getframerate();voice=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768
snd=np.zeros_like(voice);rng=np.random.default_rng(45)
def sound(at,n,fn):
 i=int(at*rate);x=np.arange(n)/rate;v=fn(x);snd[i:i+n]+=v[:len(snd[i:i+n])]
door=rows[1]['start']+.1
for t in [door+.9,door+1.45]:sound(t,int(rate*.16),lambda x:.045*np.sin(2*np.pi*90*x)*np.exp(-x*30)+.012*rng.normal(size=len(x))*np.exp(-x*50))
sound(door,int(rate*.7),lambda x:.008*np.sin(2*np.pi*(160*x+18*x*x))*(np.sin(np.pi*x/.7)**2))
sound(door+1.95,int(rate*.08),lambda x:.023*rng.normal(size=len(x))*np.exp(-x*90))
for t in [.6,1.2,1.8,2.25]:sound(t,int(rate*.2),lambda x:.004*rng.normal(size=len(x))*np.sin(np.pi*x/.2)**2)
mix=np.clip(voice*.85+snd,-.98,.98)
with wave.open(str(P/'assets/mix.wav'),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes((mix*32767).astype('<i2').tobytes())
if '--audio-only' in __import__('sys').argv:print('Audio and captions prepared');raise SystemExit(0)
frames=sorted((P/'frames').glob('*.png'));assert len(frames)==480,len(frames)
master=D/'master-no-captions.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-i',str(P/'frames/%04d.png'),'-i',str(P/'assets/mix.wav'),'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','160k','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-t','20','-movflags','+faststart',str(master)],check=True)
for lang in ['en','vi']:
 out=D/('hide-hobby-blender-20s.mp4' if lang=='en' else 'hide-hobby-blender-20s-vietnamese-subs.mp4')
 style="FontName=DejaVu Sans,FontSize=16,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BorderStyle=1,Outline=1.6,Shadow=0,Alignment=2,MarginV=22"
 filt=f"subtitles={D/f'captions-{lang}.srt'}:force_style='{style}'"
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(master),'-vf',filt,'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)],check=True)
video=D/'hide-hobby-blender-20s.mp4';meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]));v=next(x for x in meta['streams'] if x['codec_type']=='video');assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1280,720,'24/1',480);assert abs(float(meta['format']['duration'])-20)<.05
for f in [video,D/'hide-hobby-blender-20s-vietnamese-subs.mp4']:subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
poses=json.loads((P/'reports/poses.json').read_text());assert len(poses)==480 and not any(p['reach_errors'] for p in poses);boneerr=drift=0
for i,p in enumerate(poses):
 for a in p['arms']:boneerr=max(boneerr,abs(math.dist(a['shoulder'],a['elbow'])-.42),abs(math.dist(a['elbow'],a['wrist'])-.42))
 if i:
  for j,f in enumerate(p['visitor_feet']):
   prev=poses[i-1]['visitor_feet'][j]
   if f['planted'] and prev['planted']:drift=max(drift,math.dist(f['position'],prev['position']))
assert boneerr<1e-5 and drift<1e-8,(boneerr,drift)
sheet=Image.new('RGB',(1280,780),'white');draw=ImageDraw.Draw(sheet)
for i,t in enumerate([1,2.5,4.5,7.0,9.3,13.5,17.5,19.5]):
 f=P/f'reports/encoded-{i}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(video),'-frames:v','1','-q:v','2',str(f)],check=True);im=Image.open(f);im.thumbnail((426,240));sheet.paste(im,((i%3)*426,(i//3)*260));draw.text(((i%3)*426+8,(i//3)*260+242),f'{t:.1f}s',fill='black')
sheet.save(D/'preview.jpg');sheet.save(P/'reports/encoded-sheet.jpg')
report=dict(duration=20,width=1280,height=720,fps=24,frames=480,video_codec=v['codec_name'],audio_codec='AAC',full_decode=True,renderer='Blender4.3.2 Workbench local studio shading, software OpenGL',actual_pose_rate_hz=24,reach_errors=0,maximum_arm_bone_length_error=boneerr,maximum_planted_visitor_foot_drift=drift,narration='Kokoro ONNX am_michael local CPU',speech_end=rows[-1]['end'],new_paid_api_calls=0,youtube_uploaded=False,sha256=hashlib.sha256(video.read_bytes()).hexdigest(),review_scope='All source poses, full technical decode, sampled encoded frames. No independent human full-speed acceptance or guarantee of natural gait.')
(D/'QA.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
# Deliver chat-accessible copies without publishing user media or repository state.
shared=Path('/workspace/shared/blender-hide-hobby-preview-v1');shared.mkdir(parents=True,exist_ok=True)
for name in ['hide-hobby-blender-20s.mp4','hide-hobby-blender-20s-vietnamese-subs.mp4','captions-en.srt','captions-vi.srt','preview.jpg','QA.json']:shutil.copyfile(D/name,shared/name)
print('DELIVERY',shared)
