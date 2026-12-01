from pathlib import Path
import os,json,hashlib
os.environ['ORT_DISABLE_TELEMETRY']='1';os.environ['DO_NOT_TRACK']='1'
import numpy as np,soundfile as sf,onnxruntime as ort,espeakng_loader
from kokoro_onnx import Kokoro
from kokoro_onnx.config import EspeakConfig
P=Path(__file__).resolve().parent;M=Path('/workspace/models/kokoro-v1');o=ort.SessionOptions();o.intra_op_num_threads=3;o.inter_op_num_threads=1;o.log_severity_level=3
ort.disable_telemetry_events();session=ort.InferenceSession(str(M/'kokoro-v1.0.onnx'),sess_options=o,providers=['CPUExecutionProvider'])
k=Kokoro.from_session(session,str(M/'voices-v1.0.bin'),espeak_config=EspeakConfig(lib_path=espeakng_loader.get_library_path(),data_path=espeakng_loader.get_data_path()))
lines=["You finally start learning to draw.","Then someone walks into the room, and you close the tab.","You weren't doing anything wrong.","So why did it feel like getting caught?","A moment ago, you were excited.","Now you're hoping they didn't see the hand you drew with six fingers."]
rate=24000;pieces=[np.zeros(6000,dtype=np.float32)];cursor=.25;rows=[]
for i,t in enumerate(lines):
 cache=P/f'assets/cache-{hashlib.sha256(t.encode()).hexdigest()[:12]}.wav'
 if cache.exists():a,r=sf.read(cache,dtype='float32')
 else:
  a,r=k.create(t,voice='am_michael',speed=1.05,lang='en-us');sf.write(cache,a,r)
 assert r==rate
 sf.write(P/f'assets/utterance-{i}.wav',a,r);rows.append(dict(text=t,start=cursor,end=cursor+len(a)/r));pieces.extend([a,np.zeros(6000,dtype=np.float32)]);cursor+=len(a)/r+.25
 print(i,rows[-1],flush=True)
a=np.concatenate(pieces);assert len(a)/rate<=20, 'Use a shorter excerpt, never time-stretch narration to fit'
a=np.pad(a,(0,20*rate-len(a)));sf.write(P/'assets/narration.wav',a,rate)
(P/'assets/speech.json').write_text(json.dumps(dict(provider='Kokoro ONNX local CPU',voice='am_michael',speed=1.05,paid_calls=0,duration=20,utterances=rows,model_sha256=hashlib.sha256((M/'kokoro-v1.0.onnx').read_bytes()).hexdigest()),indent=2))
