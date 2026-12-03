from pathlib import Path
import json,re,difflib,subprocess
import numpy as np
from faster_whisper import WhisperModel
P=Path(__file__).resolve().parent
M=Path('/workspace/models/whisper/models--Systran--faster-whisper-base.en/snapshots')
model=WhisperModel(str(next(M.iterdir())),device='cpu',compute_type='int8',cpu_threads=3,local_files_only=True)
audio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(P/'assets/narration.wav'),'-ar','16000','-ac','1','-f','f32le','-']),dtype=np.float32)
segments,info=model.transcribe(audio,language='en',beam_size=3,vad_filter=False,condition_on_previous_text=False)
rows=[]
for seg in segments:
 rows.append({'start':seg.start,'end':seg.end,'text':seg.text});print(round(seg.end),seg.text,flush=True)
ref=' '.join(t['text'] for t in json.loads((P/'assets/speech.json').read_text())['utterances']);hyp=' '.join(x['text'] for x in rows)
def norm(s):return re.findall(r"[a-z]+",s.lower().replace('’',"'"))
a,b=norm(ref),norm(hyp);matcher=difflib.SequenceMatcher(None,a,b,autojunk=False)
issues=[]
for tag,i,j,k,l in matcher.get_opcodes():
 if tag!='equal':issues.append({'type':tag,'reference':' '.join(a[i:j]),'asr':' '.join(b[k:l])})
(P/'checks/speech-asr.json').write_text(json.dumps({'model':'faster-whisper-base.en local CPU int8','segments':rows,'reference_words':len(a),'asr_words':len(b),'token_similarity':matcher.ratio(),'differences':issues,'limitation':'Automatic recognition comparison, not human listening; transcription discrepancies are not by themselves proof of speech errors.'},indent=2))
print('SIMILARITY',matcher.ratio(),flush=True)
