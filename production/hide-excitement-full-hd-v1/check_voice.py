from pathlib import Path
import os,json
os.environ['DO_NOT_TRACK']='1'
import numpy as np,soundfile as sf
from faster_whisper import WhisperModel
p=Path(__file__).resolve().parent;m=WhisperModel('base',device='cpu',compute_type='int8',cpu_threads=3,download_root='/workspace/models/whisper',local_files_only=True);out=[]
for i in [2,3]:
 a,sr=sf.read(p/f'audio/chapter-{i:02d}.wav');b=np.interp(np.arange(round(len(a)*16000/sr))*sr/16000,np.arange(len(a)),a).astype(np.float32)
 segs,info=m.transcribe(b,language='en',beam_size=5,word_timestamps=True,condition_on_previous_text=False,vad_filter=False)
 words=[{'word':w.word.strip(),'start':w.start,'end':w.end} for s in segs for w in (s.words or [])]
 out.append({'chapter':i,'words':words});print(i,' '.join(w['word'] for w in words),flush=True)
(p/'checks/voice-second-pass.json').write_text(json.dumps(out,indent=2))
