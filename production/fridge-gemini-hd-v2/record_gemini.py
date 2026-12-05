from pathlib import Path
import os,json,urllib.request,urllib.error,hashlib,base64,wave
P=Path(__file__).resolve().parent;A=P/'audio';plan=json.loads((A/'record-plan.json').read_text());L=A/'tts-ledger.json';rows=json.loads(L.read_text()) if L.exists() else []
assert os.environ.get('GEMINI_API_KEY'),'Missing user Gemini binding; do not print keys.'
def save():L.write_text(json.dumps(rows,indent=2)+'\n')
for ch in plan['chapters']:
 i=ch['chapter'];f=A/f'chapter-{i:02d}.wav';text=(A/f'chapter-{i:02d}.txt').read_text().strip();digest=hashlib.sha256(text.encode()).hexdigest();prev=next((x for x in rows if x['chapter']==i),None)
 if prev:
  assert prev['state']=='saved' and f.exists() and prev['text_sha256']==digest,'Prior attempt/result must be inspected; no automatic revoice/retry.'
  print(i,'REUSED',flush=True);continue
 spent=sum(x.get('estimated_usd',0) for x in rows);remaining=plan['agent_execution_ceiling_usd']-spent-.005
 maxout=min(ch['max_output_tokens'],int(remaining*1e6/plan['usd_per_million_audio_tokens']));assert maxout>=ch['words']*9,'Insufficient remaining execution ceiling; stop before billing.'
 row={'chapter':i,'state':'attempted','model':plan['model'],'voice':plan['voice'],'text_sha256':digest,'characters':len(text),'max_output_tokens':maxout,'automatic_retry':False};rows.append(row);save()
 body={'contents':[{'role':'user','parts':[{'text':text}]}],'generationConfig':{'responseModalities':['AUDIO'],'maxOutputTokens':maxout,'speechConfig':{'languageCode':'en-US','voiceConfig':{'prebuiltVoiceConfig':{'voiceName':plan['voice']}}}}}
 req=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/'+plan['model']+':generateContent',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','x-goog-api-key':os.environ['GEMINI_API_KEY']})
 try:
  with urllib.request.urlopen(req,timeout=180) as r:result=json.load(r)
 except urllib.error.HTTPError as ex:
  try:e=json.load(ex).get('error',{});reasons=[d.get('reason') for d in e.get('details',[]) if d.get('reason')]
  except Exception:e={};reasons=[]
  row.update(state='failed',http_status=ex.code,provider_status=e.get('status'),reasons=reasons);save();raise SystemExit(f'Gemini HTTP {ex.code}; stopped, no automatic retry or key log.')
 except Exception as ex:
  row.update(state='failed_or_unknown',error_type=type(ex).__name__);save();raise SystemExit('Gemini transport failed/unknown; stopped without retry.')
 usage=result.get('usageMetadata',{});row['usage']=usage;row['finish_reasons']=[c.get('finishReason') for c in result.get('candidates',[])]
 audio=next((p.get('inlineData') or p.get('inline_data') for c in result.get('candidates',[]) for p in c.get('content',{}).get('parts',[]) if (p.get('inlineData') or p.get('inline_data') or {}).get('mimeType','').startswith('audio/')),None)
 if not audio:row.update(state='no_audio');save();raise SystemExit('No audio returned. Inspect result before any further charge.')
 raw=base64.b64decode(audio['data']);mime=audio['mimeType'];row['native_mime']=mime
 if raw.startswith(b'RIFF') and raw[8:12]==b'WAVE':f.write_bytes(raw)
 elif mime.lower().startswith('audio/l16') or mime.lower().startswith('audio/pcm'):
  import re
  match=re.search('rate=(\\d+)',mime);rate=int(match[1]) if match else 24000
  with wave.open(str(f),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(raw)
 else:row.update(state='unsupported_audio');save();raise SystemExit('Unexpected native audio format; no automatic retry.')
 with wave.open(str(f)) as w:seconds=w.getnframes()/w.getframerate();row.update(duration=seconds,sample_rate=w.getframerate(),channels=w.getnchannels())
 audio_tokens=sum(x.get('tokenCount',0) for x in usage.get('candidatesTokensDetails',[]) if x.get('modality')=='AUDIO') or usage.get('candidatesTokenCount',0)
 row.update(state='saved',estimated_usd=(usage.get('promptTokenCount',0)*plan['usd_per_million_text_tokens']+audio_tokens*plan['usd_per_million_audio_tokens'])/1e6,invoice_verified=False,wav_sha256=hashlib.sha256(f.read_bytes()).hexdigest());save()
 print(i,'SAVED',round(seconds,2),'seconds, estimate',round(row['estimated_usd'],6),'USD',flush=True)
 if 'MAX_TOKENS' in row['finish_reasons']:raise SystemExit('Output token limit reached; stop and inspect completeness, no automatic retry.')
print('COMPLETE',sum(x['duration'] for x in rows),'native seconds; estimated USD',sum(x['estimated_usd'] for x in rows),flush=True)
