from pathlib import Path
import os,json,re,difflib
os.environ['DO_NOT_TRACK']='1';os.environ['ORT_DISABLE_TELEMETRY']='1'
import numpy as np,soundfile as sf
from faster_whisper import WhisperModel
P=Path(__file__).resolve().parent;A=P/'assets';S=json.loads((A/'speech.json').read_text())
m=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=3,download_root='/workspace/models/whisper',local_files_only=True)
def norm(w):return re.sub(r"[^a-z0-9']",'',w.lower().replace('’',"'"))
allref=[];allhyp=[];results=[]
for t in S['utterances']:
 a,sr=sf.read(A/f"voice-{t['id']:02d}.wav",dtype='float32');b=np.interp(np.arange(round(len(a)*16000/sr))*sr/16000,np.arange(len(a)),a).astype(np.float32)
 segs,info=m.transcribe(b,language='en',beam_size=3,word_timestamps=True,condition_on_previous_text=False,vad_filter=False)
 words=[{'word':w.word.strip(),'start':w.start,'end':w.end} for s in segs for w in (s.words or []) if norm(w.word)]
 source=t['text'].split();aa=[norm(w) for w in source];bb=[norm(w['word']) for w in words];match=difflib.SequenceMatcher(None,aa,bb,autojunk=False)
 starts={};ends={}
 for block in match.get_matching_blocks():
  for j in range(block.size):starts[block.a+j]=words[block.b+j]['start'];ends[block.a+j]=words[block.b+j]['end']
 n=len(aa);dur=t['end']-t['start'];knots=[(-.5,0)]+[(float(i),v) for i,v in sorted(starts.items())]+[(n-.5,dur)]
 st=np.interp(np.arange(n),[x for x,y in knots],[y for x,y in knots]);end=np.array([ends.get(i,st[i+1] if i+1<n else dur) for i in range(n)])
 out=[]
 for i,w in enumerate(source):
  x=max(0,min(float(st[i]),dur-.01));y=max(x+.01,min(float(end[i]),dur));out.append({'word':w,'start':t['start']+x,'end':t['start']+y,'asr_matched':i in starts})
 results.append(dict(id=t['id'],similarity=match.ratio(),recognized=' '.join(w['word'] for w in words),words=out))
 allref+=aa;allhyp+=bb;print(t['id'],round(match.ratio(),3),results[-1]['recognized'],flush=True)
report={'model':'faster-whisper-base.en local CPU','method':'Per utterance speech recognition; exact source words mapped to recognized timestamps, missing tokens interpolated. No speech time stretching.','token_similarity':difflib.SequenceMatcher(None,allref,allhyp,autojunk=False).ratio(),'utterances':results,'limitation':'ASR comparison and estimated timestamps, not a human listening panel.'}
(P/'checks/alignment.json').write_text(json.dumps(report,indent=2));print('COMPLETE',report['token_similarity'],flush=True)
