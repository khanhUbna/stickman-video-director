"""Local demo voice only. No impersonation or paid API."""
from pathlib import Path
import os,json
os.environ['ORT_DISABLE_TELEMETRY']='1'
os.environ['DO_NOT_TRACK']='1'
import numpy as np
import soundfile as sf
import onnxruntime as ort
import espeakng_loader
from kokoro_onnx import Kokoro
from kokoro_onnx.config import EspeakConfig
P=Path(__file__).resolve().parent
opts=ort.SessionOptions();opts.intra_op_num_threads=4;opts.inter_op_num_threads=1
ort.disable_telemetry_events()
m=Kokoro.from_session(ort.InferenceSession('/workspace/models/kokoro-v1/kokoro-v1.0.onnx',sess_options=opts,providers=['CPUExecutionProvider']),'/workspace/models/kokoro-v1/voices-v1.0.bin',espeak_config=EspeakConfig(lib_path=espeakng_loader.get_library_path(),data_path=espeakng_loader.get_data_path()))
lines=["You have forty thousand dollars and two friends.","NVIDIA began with three founders and that much in the bank, according to Fortune.","You get the same starting budget.","But building the chip is only your first problem.","Would you fix it, or start again?"]
mix=np.zeros(480000,dtype=np.float32); cues=[];start=.25
for i,text in enumerate(lines):
 f=P/'assets'/f'line-{i}.wav'
 if f.exists():a,sr=sf.read(f,dtype='float32')
 else:
  a,sr=m.create(text,voice='am_michael',speed=.97,lang='en-us');sf.write(f,a,sr)
 assert sr==24000
 end=start+len(a)/sr
 assert end<19.8, end
 mix[round(start*sr):round(start*sr)+len(a)]+=a
 cues.append(dict(start=start,end=end,text=text));print(cues[-1],flush=True)
 start=end+.45
sf.write(P/'assets/demo-audio.wav',mix,24000,subtype='PCM_16')
(P/'assets/speech.json').write_text(json.dumps(dict(provider='Local Kokoro ONNX',voice='am_michael',paid_api_calls=0,cues=cues),indent=2))
