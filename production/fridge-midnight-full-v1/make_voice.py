from pathlib import Path
import os,json,shutil,subprocess
os.environ['ORT_DISABLE_TELEMETRY']='1';os.environ['DO_NOT_TRACK']='1'
import numpy as np,soundfile as sf,onnxruntime as ort,espeakng_loader
from kokoro_onnx import Kokoro
from kokoro_onnx.config import EspeakConfig
P=Path(__file__).resolve().parent;ROOT=P.parents[1];M=Path('/workspace/models/kokoro-v1');A=P/'assets';A.mkdir(exist_ok=True)
turns=json.loads((P/'turns.json').read_text());prev=ROOT/'production/fridge-midnight-preview-v1';timing=json.loads((prev/'timing.json').read_text());rows=[dict(t,scene=0) for t in timing['speech']]
prefix_file=prev/'assets/mix-raw.wav'
if not prefix_file.exists():
 prefix_file=A/'intro.wav'
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(ROOT/'deliveries/fridge-midnight-preview-v1/fridge-20s-en.mp4'),'-t','20','-ar','24000','-ac','1',str(prefix_file)],check=True)
prefix,rate=sf.read(prefix_file,dtype='float32');assert rate==24000 and len(prefix)==20*rate
pieces=[prefix,np.zeros(7200,np.float32)];cursor=20.3
o=ort.SessionOptions();o.intra_op_num_threads=3;o.inter_op_num_threads=1;o.log_severity_level=3;ort.disable_telemetry_events();ss=ort.InferenceSession(str(M/'kokoro-v1.0.onnx'),sess_options=o,providers=['CPUExecutionProvider']);k=Kokoro.from_session(ss,str(M/'voices-v1.0.bin'),espeak_config=EspeakConfig(lib_path=espeakng_loader.get_library_path(),data_path=espeakng_loader.get_data_path()))
voices={'MAYA':'af_heart','FRIDGE':'am_adam','NARRATOR':'am_michael'}
for i,t in enumerate(turns[5:],start=5):
 f=A/f'voice-{i:02d}.wav'
 if f.exists():a,sr=sf.read(f,dtype='float32')
 else:a,sr=k.create(t['text'],voice=voices[t['speaker']],speed=1.0,lang='en-us');sf.write(f,a,sr)
 assert sr==rate
 rows.append(dict(t,id=i,start=cursor,end=cursor+len(a)/rate));gap=.38 if i+1<len(turns) and turns[i+1]['scene']==t['scene'] else .7
 pieces.extend([a,np.zeros(round(gap*rate),np.float32)]);cursor+=len(a)/rate+gap
 (A/'progress.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False));print(i,round(cursor,2),flush=True)
a=np.concatenate(pieces);sf.write(A/'narration.wav',a,rate)
(A/'speech.json').write_text(json.dumps(dict(provider='Kokoro ONNX local CPU',voices=voices,speed=1.0,paid_calls=0,preview_reused_seconds=20,duration=len(a)/rate,utterances=rows),indent=2,ensure_ascii=False))
