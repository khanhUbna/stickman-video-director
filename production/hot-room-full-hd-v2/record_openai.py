"""Explicitly requested OpenAI speech; persistent per-request guard, no retries."""
from pathlib import Path
import json,os,urllib.request,urllib.error,hashlib,subprocess
P=Path(__file__).resolve().parent;A=P/'audio';A.mkdir(exist_ok=True)
plan=json.loads((A/'record-plan.json').read_text());turns=json.loads((P/'turns.json').read_text())
assert plan['estimated_usd']<=plan['agent_execution_ceiling_usd'];assert os.environ.get('OPENAI_API_KEY'),'OpenAI key unavailable; do not print it.'
ledger=A/'tts-ledger.json';entries=json.loads(ledger.read_text()) if ledger.exists() else []
for i,t in enumerate(turns):
 f=A/f'turn-{i:02d}.wav';voice=plan['voices'][t['speaker']];digest=hashlib.sha256(t['text'].encode()).hexdigest()
 prev=next((x for x in entries if x['turn']==i),None)
 if prev:
  assert prev['text_sha256']==digest and prev['voice']==voice and prev['speed']==plan['speed'],'Request changed: review, do not automatically revoice.'
  assert prev['state']=='saved' and f.exists(),'Previous attempt incomplete: stop; no automatic retry.'
  print(i,'REUSED',flush=True);continue
 row=dict(turn=i,state='attempted',model=plan['model'],voice=voice,speed=plan['speed'],characters=len(t['text']),estimated_usd=len(t['text'])*30/1e6,text_sha256=digest,automatic_retry=False)
 entries.append(row);assert sum(x['estimated_usd'] for x in entries)<=plan['agent_execution_ceiling_usd']
 ledger.write_text(json.dumps(entries,indent=2)+'\n')
 data={'model':plan['model'],'voice':voice,'speed':plan['speed'],'input':t['text'],'response_format':'wav'}
 req=urllib.request.Request('https://api.openai.com/v1/audio/speech',data=json.dumps(data).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['OPENAI_API_KEY']})
 try:
  with urllib.request.urlopen(req,timeout=180) as response:content=response.read()
 except urllib.error.HTTPError as ex:
  row.update(state='failed',http_status=ex.code);ledger.write_text(json.dumps(entries,indent=2)+'\n');raise SystemExit(f'OpenAI TTS HTTP {ex.code}; stopped, no retry, no key logged.')
 except Exception as ex:
  row.update(state='failed',error_type=type(ex).__name__);ledger.write_text(json.dumps(entries,indent=2)+'\n');raise SystemExit('TTS transport failed; stopped, no automatic retry, no key logged.')
 f.write_bytes(content)
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-of','json',str(f)]));row.update(state='saved',bytes=len(content),duration=float(info['format']['duration']),wav_sha256=hashlib.sha256(content).hexdigest());ledger.write_text(json.dumps(entries,indent=2)+'\n');print(i,'SAVED',round(row['duration'],2),flush=True)
print('COMPLETE estimated USD',sum(x['estimated_usd'] for x in entries),'invoice not accessed',flush=True)
