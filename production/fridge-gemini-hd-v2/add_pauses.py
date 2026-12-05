from pathlib import Path
import json,shutil
import numpy as np,soundfile as sf
P=Path(__file__).resolve().parent;A=P/'assets';C=P/'checks';S=json.loads((A/'speech.json').read_text());R=json.loads((C/'alignment.json').read_text());assert not S.get('added_pause_edits'),'Already paused; reuse accepted master.'
a,sr=sf.read(A/'narration.wav',dtype='float32');shutil.copy2(A/'narration.flac',A/'narration-native.flac');shutil.copy2(C/'alignment.json',C/'alignment-native.json');edits=[]
U=S['utterances'];joke_turns={4,7,10,12,14,18,22,25,29,32,35,38,41,44,47}
for i,(u,v) in enumerate(zip(U,U[1:])):
 gap=v['start']-u['end'];target=.85 if v['id'] in joke_turns else .75;extra=min(.5,target-gap)
 if extra<=.015 or gap<.12:continue
 lo=round((u['end']+.025)*sr);hi=round((v['start']-.025)*sr);half=round(.018*sr)
 candidates=np.linspace(lo+half,hi-half,max(1,min(40,(hi-lo)//max(1,half))),dtype=int)
 if not len(candidates):continue
 def energy(k):return float(np.sqrt(np.mean(a[max(0,k-half):min(len(a),k+half)]**2)))
 k=min(candidates,key=energy)
 if energy(k)>.006:continue
 edits.append({'at_native_master_seconds':k/sr,'added_seconds':round(extra,6),'after_turn':u['id'],'reason':'Brief natural reaction/transition pause at verified low-energy gap','rms_at_cut':energy(k)})
parts=[];cursor=0
for e in edits:
 k=round(e['at_native_master_seconds']*sr);parts.extend([a[cursor:k],np.zeros(round(e['added_seconds']*sr),np.float32)]);cursor=k
parts.append(a[cursor:]);out=np.concatenate(parts)
def shift(t):return t+sum(round(e['added_seconds']*sr)/sr for e in edits if e['at_native_master_seconds']<=t)
for t in U:t['start']=shift(t['start']);t['end']=shift(t['end'])
for t in R['utterances']:
 for w in t['words']:w['start']=shift(w['start']);w['end']=shift(w['end'])
S.update(original_native_master_duration=S['duration'],duration=len(out)/sr,added_pause_edits=edits,added_silence_seconds=(len(out)-len(a))/sr,post_processing_time_stretch=False)
R['pause_edits']=edits;R['method']+=' Low-energy transition pauses inserted; global word times shifted accordingly.'
sf.write(A/'narration.wav',out,sr,subtype='PCM_16');sf.write(A/'narration.flac',out,sr,subtype='PCM_16');(A/'speech.json').write_text(json.dumps(S,indent=2,ensure_ascii=False)+'\n');(C/'alignment.json').write_text(json.dumps(R,indent=2)+'\n');(C/'pause-edits.json').write_text(json.dumps(edits,indent=2)+'\n');print('added',S['added_silence_seconds'],'seconds; master',S['duration'])
