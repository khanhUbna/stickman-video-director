from pathlib import Path
import json,wave,numpy as np,os
os.environ['ORT_DISABLE_TELEMETRY']='1'
from faster_whisper import WhisperModel
P=Path(__file__).resolve().parent
with wave.open(str(P/'assets/align.wav')) as f:a=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768
m=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=1,download_root='/workspace/models/whisper',local_files_only=True)
segments,_=m.transcribe(a,language='en',beam_size=3,word_timestamps=True,vad_filter=False);words=[]
for s in segments:
 for w in s.words:words.append(dict(word=w.word,start=w.start,end=w.end))
 (P/'assets/asr-progress.json').write_text(json.dumps(words));print(round(s.end,1),flush=True)
(P/'assets/asr-words.json').write_text(json.dumps(words))
