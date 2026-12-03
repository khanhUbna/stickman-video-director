from pathlib import Path
import os,json,re,math,textwrap,subprocess,shutil
os.environ['ORT_DISABLE_TELEMETRY']='1';os.environ['DO_NOT_TRACK']='1'
import numpy as np,soundfile as sf,onnxruntime as ort,espeakng_loader
from kokoro_onnx import Kokoro
from kokoro_onnx.config import EspeakConfig
P=Path(__file__).resolve().parent;A=P/'assets';ROOT=P.parents[1];D=ROOT/'deliveries/hot-room-preview-v2';M=Path('/workspace/models/kokoro-v1')
A.mkdir(parents=True,exist_ok=True);D.mkdir(parents=True,exist_ok=True)
if not (A/'storyboard.png').exists():shutil.copy2(D/'storyboard.png',A/'storyboard.png')
o=ort.SessionOptions();o.intra_op_num_threads=3;o.inter_op_num_threads=1;o.log_severity_level=3;ort.disable_telemetry_events()
session=ort.InferenceSession(str(M/'kokoro-v1.0.onnx'),sess_options=o,providers=['CPUExecutionProvider']);k=Kokoro.from_session(session,str(M/'voices-v1.0.bin'),espeak_config=EspeakConfig(lib_path=espeakng_loader.get_library_path(),data_path=espeakng_loader.get_data_path()))
voices={'FINN':'am_fenrir','WALL':'am_puck','NARRATOR':'am_eric'};rate=24000;turns=json.loads((P/'turns.json').read_text());segments=[]
for i,t in enumerate(turns):
 f=A/f'voice-{i}.wav'
 if f.exists():a,sr=sf.read(f,dtype='float32')
 else:a,sr=k.create(t['text'],voice=voices[t['speaker']],speed=1.0,lang='en-us');sf.write(f,a,sr)
 assert sr==rate
 segments.append(a)
 print(i,len(a)/rate,flush=True)
spoken=sum(len(x)/rate for x in segments);assert spoken<18.2, 'Rewrite shorter; never time stretch voice.'
# Place purposeful pauses at the discovery and final reaction, total exactly20seconds.
budget=20-spoken;weights=[.06,.14,.25,.33,.22];gaps=[budget*x for x in weights];cursor=gaps[0];speech=[];voice=np.zeros(rate*20,np.float32)
for i,(t,a) in enumerate(zip(turns,segments)):
 start=cursor;end=start+len(a)/rate;at=round(start*rate);voice[at:at+len(a)]=a;speech.append(dict(t,id=i,start=start,end=end));cursor=end+gaps[i+1]
# Original low mystery plucks and a short discovery tone; no external music.
music=np.zeros_like(voice);effects=np.zeros_like(voice);rng=np.random.default_rng(311)
for j,at in enumerate(np.arange(.2,18,.8)):
 t=np.arange(round(rate*.45))/rate;f=[164.81,196,220,185][j%4];note=np.sin(2*np.pi*f*t)*np.exp(-10*t)*np.minimum(1,t/.01);p=round(at*rate);music[p:p+len(note)]+=.007*note
for at in [speech[2]['start']-.3]:
 t=np.arange(round(rate*.12))/rate;note=np.sin(2*np.pi*1100*t)*np.exp(-30*t);p=round(at*rate);effects[p:p+len(note)]+=.025*note
sf.write(A/'mix-raw.wav',voice+music+effects,rate,subtype='PCM_24')
def run(args):subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
run(['ffmpeg','-v','error','-y','-i',str(A/'mix-raw.wav'),'-af','loudnorm=I=-16:TP=-2:LRA=9','-ar','48000',str(A/'mix.wav')])
# Source6panel grid, each panel static; crop gridlines only.
board=A/'storyboard.png';x=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height','-of','json',str(board)]))['streams'][0];w=x['width']//2;h=x['height']//3
for i in range(6):run(['ffmpeg','-v','error','-y','-i',str(board),'-vf',f'crop={w-6}:{h-6}:{i%2*w+3}:{i//2*h+3},scale=1280:720:force_original_aspect_ratio=increase:flags=lanczos,crop=1280:720,setsar=1','-frames:v','1',str(A/f'scene-{i}.png')])
cuts=[0,round(speech[0]['start']+1.1,3),speech[1]['start']-.1,speech[1]['start']+(speech[1]['end']-speech[1]['start'])*.52,speech[2]['start']-.1,speech[3]['start']-.1,20]
assert cuts==sorted(cuts)
# A separate static reaction close-up for the last beat, not an animated zoom.
run(['ffmpeg','-v','error','-y','-i',str(A/'scene-5.png'),'-vf','crop=640:360:640:80,scale=1280:720:flags=lanczos','-frames:v','1',str(A/'scene-6.png')])
cuts=cuts[:-1]+[17.8,20]

(A/'frames.txt').write_text(''.join(f"file '{A/f'scene-{i}.png'}'\nduration {cuts[i+1]-cuts[i]:.6f}\n" for i in range(7))+f"file '{A/'scene-6.png'}'\n")
def stamp(t):
 ms=round(t*1000);return f'00:00:{ms//1000:02},{ms%1000:03}'
for lang in ['en','vi']:
 rows=[]
 for t in speech:
  text=t['text'] if lang=='en' else t['vi'];sent=re.split(r'(?<=[.!?])\s+',text);total=sum(len(q) for q in sent);cursor=t['start']
  for q in sent:
   end=cursor+(t['end']-t['start'])*len(q)/total;rows.append((cursor,end,'\n'.join(textwrap.wrap(q,width=40 if lang=='en' else 44))));cursor=end
 (D/f'captions-{lang}.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(st)} --> {stamp(en)}\n{txt}' for i,(st,en,txt) in enumerate(rows))+'\n')
 vf=f"fps=30,scale=in_range=full:out_range=tv,format=yuv420p,subtitles='{D/f'captions-{lang}.srt'}':force_style='FontName=DejaVu Sans,FontSize=23,PrimaryColour=&H00FFFFFF,OutlineColour=&H001A1218,BorderStyle=3,Outline=2,Shadow=0,MarginV=24'"
 run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(A/'frames.txt'),'-i',str(A/'mix.wav'),'-vf',vf,'-t','20','-c:v','libx264','-crf','18','-preset','fast','-pix_fmt','yuv420p','-color_range','tv','-threads','3','-c:a','aac','-b:a','128k','-movflags','+faststart',str(D/f'hot-room-20s-{lang}.mp4')])
for f in ['script-en.md','script-vi.md']:shutil.copy2(P/f,D/f)
shutil.copy2(P/'research/factcheck.md',D/'factcheck.md');shutil.copy2(board,D/'storyboard.png')
(P/'timing.json').write_text(json.dumps({'duration':20,'speech':speech,'cuts':cuts,'spoken_duration':spoken,'voices':voices,'paid_calls':0},indent=2,ensure_ascii=False))
(D/'README.md').write_text("""# Everyday, Explained — Finn identity revision

A 20-second illustrated preview for “Why Is Your Room Still Hot After Sunset?”
Original male character Finn, navy hair, yellow tee and cobalt shorts. Sky-blue,
lemon-yellow, offwhite and navy bedroom. Six new illustrations plus a static
reaction close-up; hard cuts, not body animation. No Maya or courtroom assets.

Both MP4 editions have English speech; choose English or Vietnamese captions.
1280×720, 30 fps, H.264/AAC. Free local Kokoro voices: am_fenrir (Finn), am_eric
(narrator), am_puck (wall), speed 1.0. Original procedural music. No paid API/TTS.

The 86°F (30°C) room reading and talking wall are fictional. This scene illustrates
sun-warmed masonry releasing stored energy after sunset. The indoor fan moves
room air over Finn; it is not a window or exhaust fan. This is not a measured
experiment, an explanation for every hot room, or universal heatwave advice.
Scientific scope: OpenStax sources in research/urls.json and the preserved
independent review, followed by a cast/visual-only revision. No YouTube upload.
""")
print('COMPLETE',json.dumps({'spoken_seconds':spoken,'speech':speech,'cuts':cuts}),flush=True)
