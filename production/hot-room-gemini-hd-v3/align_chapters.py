from pathlib import Path
import os,json,re,difflib
os.environ['DO_NOT_TRACK']='1';os.environ['ORT_DISABLE_TELEMETRY']='1'
import numpy as np,soundfile as sf
from faster_whisper import WhisperModel
P=Path(__file__).resolve().parent;A=P/'assets';plan=json.loads((P/'audio/record-plan.json').read_text());T=json.loads((P/'turns.json').read_text());ledger=json.loads((P/'audio/tts-ledger.json').read_text())
assert len(ledger)==8 and all(x['state']=='saved' and 'MAX_TOKENS' not in x.get('finish_reasons',[]) for x in ledger),'Not all paid chapters saved completely; stop, never auto-retry.'
m=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=3,download_root='/workspace/models/whisper',local_files_only=True)
def norm(w):return re.sub(r"[^a-z0-9']",'',w.lower().replace('’',"'"))
rate=24000;pieces=[np.zeros(round(.25*rate),np.float32)];offset=.25;utterances=[];aligned=[];allref=[];allhyp=[];chapter_reports=[]
for ch in plan['chapters']:
 i=ch['chapter'];a,sr=sf.read(P/f'audio/chapter-{i:02d}.wav',dtype='float32');assert sr==rate and a.ndim==1
 b=np.interp(np.arange(round(len(a)*16000/sr))*sr/16000,np.arange(len(a)),a).astype(np.float32)
 segs,info=m.transcribe(b,language='en',beam_size=3,word_timestamps=True,condition_on_previous_text=False,vad_filter=False)
 hyp=[{'word':w.word.strip(),'start':w.start,'end':w.end} for s in segs for w in (s.words or []) if norm(w.word)]
 rows=[T[j] for j in ch['turn_ids']];source=[w for t in rows for w in t['text'].split()];aa=[norm(w) for w in source];bb=[norm(w['word']) for w in hyp];matcher=difflib.SequenceMatcher(None,aa,bb,autojunk=False)
 starts={};ends={}
 for block in matcher.get_matching_blocks():
  for j in range(block.size):starts[block.a+j]=hyp[block.b+j]['start'];ends[block.a+j]=hyp[block.b+j]['end']
 n=len(aa);dur=len(a)/rate;knots=[(-.5,0)]+[(float(k),v) for k,v in sorted(starts.items())]+[(n-.5,dur)]
 st=np.interp(np.arange(n),[x for x,y in knots],[y for x,y in knots]);en=np.array([ends.get(j,st[j+1] if j+1<n else dur) for j in range(n)])
 words=[]
 for j,w in enumerate(source):
  x=max(0,min(float(st[j]),dur-.01));y=max(x+.01,min(float(en[j]),dur));words.append({'word':w,'start':offset+x,'end':offset+y,'asr_matched':j in starts})
 cursor=0
 for t in rows:
  count=len(t['text'].split());ww=words[cursor:cursor+count];cursor+=count
  utterances.append(dict(t,start=ww[0]['start'],end=ww[-1]['end']));aligned.append({'id':t['id'],'chapter':i,'words':ww})
 diffs=[{'type':tag,'source':' '.join(aa[x:y]),'recognized':' '.join(bb[v:w])} for tag,x,y,v,w in matcher.get_opcodes() if tag!='equal']
 chapter_reports.append({'chapter':i,'similarity':matcher.ratio(),'recognized':' '.join(w['word'] for w in hyp),'differences':diffs,'native_duration':dur,'start':offset})
 print(i,round(dur,2),round(matcher.ratio(),4),chapter_reports[-1]['recognized'],flush=True)
 allref+=aa;allhyp+=bb;pieces.extend([a,np.zeros(round(.6*rate),np.float32)]);offset+=dur+.6
master=np.concatenate(pieces);sf.write(A/'narration.wav',master,rate,subtype='PCM_16');sf.write(A/'narration.flac',master,rate,subtype='PCM_16')
S={'provider':'Google Gemini API','model':plan['model'],'voices':{k:'Puck' for k in ['NARRATOR','FINN','WALL','FAN']},'voice_direction':'Same Puck storyteller for all characters; plain spoken text.','native_api_speed':'default; unsupported speakingRate control not sent','post_processing_time_stretch':False,'paid_calls':8,'estimated_usd':sum(x['estimated_usd'] for x in ledger),'invoice_verified':False,'duration':len(master)/rate,'native_audio_seconds':sum(x['duration'] for x in ledger),'utterances':utterances}
(A/'speech.json').write_text(json.dumps(S,indent=2,ensure_ascii=False)+'\n')
R={'model':'faster-whisper-base.en local CPU','method':'Native chapter audio recognized locally; exact script words mapped to matched timestamps; unmatched tokens interpolated. No TTS API or time stretching during alignment.','token_similarity':difflib.SequenceMatcher(None,allref,allhyp,autojunk=False).ratio(),'chapters':chapter_reports,'utterances':aligned,'limitation':'Automatic recognition comparison and estimated timestamps; not human listening or proof of every pronunciation.'}
(P/'checks/alignment.json').write_text(json.dumps(R,indent=2)+'\n');print('COMPLETE',R['token_similarity'],'DURATION',S['duration'],'COST',S['estimated_usd'],flush=True)
