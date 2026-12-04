from pathlib import Path
import os,json,shutil
os.environ['DO_NOT_TRACK']='1'
import numpy as np,soundfile as sf
P=Path(__file__).resolve().parent;A=P/'assets';ledger=json.loads((P/'audio/tts-ledger.json').read_text());plan=json.loads((P/'audio/record-plan.json').read_text());turns=json.loads((P/'turns.json').read_text())
assert len(ledger)==len(turns) and all(x['state']=='saved' for x in ledger),'Not all native TTS requests are saved; do not retry automatically.'
rate=24000;pieces=[np.zeros(round(rate*.25),np.float32)];cursor=.25;rows=[]
for i,t in enumerate(turns):
 f=P/f'audio/turn-{i:02d}.wav';a,sr=sf.read(f,dtype='float32');assert sr==rate and a.ndim==1,'Unexpected native audio format; inspect before modifying.'
 shutil.copy2(f,A/f'voice-{i:02d}.wav')
 rows.append(dict(t,id=i,start=cursor,end=cursor+len(a)/rate));gap=.38 if i+1<len(turns) and turns[i+1]['scene']==t['scene'] else .85
 pieces.extend([a,np.zeros(round(gap*rate),np.float32)]);cursor+=len(a)/rate+gap
master=np.concatenate(pieces);sf.write(A/'narration.wav',master,rate,subtype='PCM_16');sf.write(A/'narration.flac',master,rate,subtype='PCM_16')
S=dict(provider='OpenAI tts-1-hd',voices=plan['voices'],native_api_speed=plan['speed'],post_processing_time_stretch=False,paid_calls=len(ledger),estimated_usd=sum(x['estimated_usd'] for x in ledger),invoice_verified=False,duration=len(master)/rate,spoken_seconds=sum(x['duration'] for x in ledger),utterances=rows)
(A/'speech.json').write_text(json.dumps(S,indent=2,ensure_ascii=False)+'\n');print(json.dumps({k:v for k,v in S.items() if k!='utterances'},indent=2))
