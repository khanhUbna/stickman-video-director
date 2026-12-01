from pathlib import Path
import os,json,hashlib
os.environ['ORT_DISABLE_TELEMETRY']='1';os.environ['DO_NOT_TRACK']='1'
import numpy as np,soundfile as sf,onnxruntime as ort,espeakng_loader
from kokoro_onnx import Kokoro
from kokoro_onnx.config import EspeakConfig
P=Path(__file__).resolve().parent;M=Path('/workspace/models/kokoro-v1');o=ort.SessionOptions();o.intra_op_num_threads=3;o.inter_op_num_threads=1;o.log_severity_level=3
ort.disable_telemetry_events();session=ort.InferenceSession(str(M/'kokoro-v1.0.onnx'),sess_options=o,providers=['CPUExecutionProvider'])
k=Kokoro.from_session(session,str(M/'voices-v1.0.bin'),espeak_config=EspeakConfig(lib_path=espeakng_loader.get_library_path(),data_path=espeakng_loader.get_data_path()))
lines=(P/'script/script-en.txt').read_text().strip().split('\n\n')
rate=24000;pieces=[np.zeros(6000,dtype=np.float32)];cursor=.25;rows=[]
for i,t in enumerate(lines):
 cache=P/f'assets/paragraph-{i:02d}.wav'
 if cache.exists():a,r=sf.read(cache,dtype='float32')
 else:
  a,r=k.create(t,voice='am_michael',speed=.86,lang='en-us');sf.write(cache,a,r)
 assert r==rate
 rows.append(dict(id=i,text=t,start=cursor,end=cursor+len(a)/r));pieces.extend([a,np.zeros(12000,dtype=np.float32)]);cursor+=len(a)/r+.5
 (P/'assets/progress.json').write_text(json.dumps(rows,indent=2));print(i,round(cursor,2),flush=True)
a=np.concatenate(pieces);sf.write(P/'assets/narration.wav',a,rate)
(P/'assets/speech.json').write_text(json.dumps(dict(provider='Kokoro local CPU',voice='am_michael',speed=.86,paid_calls=0,duration=len(a)/rate,utterances=rows),indent=2))
