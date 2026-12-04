"""One explicitly requested Gemini Flash voice sample; no automatic retries."""
from pathlib import Path
import os,json,urllib.request,urllib.error,base64,wave,re,hashlib
P=Path(__file__).resolve().parent;OUT=P/'gemini-flash-20s.wav';RECEIPT=P/'gemini-flash-20s.wav.request.json'
assert not OUT.exists() and not RECEIPT.exists(),'Prior result/attempt exists: inspect and reuse, never auto-retry.'
assert os.environ.get('GEMINI_API_KEY'),'Missing user Gemini key; never print credentials.'
plan=json.loads((P/'request-plan.json').read_text());prompt=(P/'speech-prompt.txt').read_text()
receipt={'state':'attempted','model':plan['model'],'voice':plan['voice'],'max_output_tokens':1536,'approx_target_seconds':20,'text_sha256':hashlib.sha256(prompt.encode()).hexdigest(),'automatic_retry':False,'authorization':'User explicitly requested a 20-second Gemini Flash sample; scope is one native recording.','invoice_verified':False}
RECEIPT.write_text(json.dumps(receipt,indent=2)+'\n')
body={'contents':[{'role':'user','parts':[{'text':prompt}]}],'generationConfig':{'responseModalities':['AUDIO'],'maxOutputTokens':1536,'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':plan['voice']}}}}}
req=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/'+plan['model']+':generateContent',data=json.dumps(body).encode(),headers={'Content-Type':'application/json','x-goog-api-key':os.environ['GEMINI_API_KEY']})
try:
 with urllib.request.urlopen(req,timeout=180) as r:result=json.load(r)
except urllib.error.HTTPError as ex:
 try:err=json.load(ex).get('error',{});reasons=[d.get('reason') for d in err.get('details',[]) if d.get('reason')]
 except Exception:err={};reasons=[]
 receipt.update(state='failed',http_status=ex.code,provider_status=err.get('status'),reasons=reasons);RECEIPT.write_text(json.dumps(receipt,indent=2)+'\n');raise SystemExit(f'Gemini HTTP {ex.code}; no retry and no key logged.')
except Exception as ex:
 receipt.update(state='failed_or_unknown',error_type=type(ex).__name__);RECEIPT.write_text(json.dumps(receipt,indent=2)+'\n');raise SystemExit('Gemini request failed/unknown; no automatic retry.')
receipt.update(usage=result.get('usageMetadata',{}),finish_reasons=[c.get('finishReason') for c in result.get('candidates',[])])
parts=[p for c in result.get('candidates',[]) for p in c.get('content',{}).get('parts',[])];audio=next((p.get('inlineData') or p.get('inline_data') for p in parts if (p.get('inlineData') or p.get('inline_data') or {}).get('mimeType','').startswith('audio/')),None)
if not audio:
 receipt.update(state='no_audio_returned');RECEIPT.write_text(json.dumps(receipt,indent=2)+'\n');raise SystemExit('Gemini returned no audio; inspect receipt, no automatic retry.')
raw=base64.b64decode(audio['data']);mime=audio['mimeType'];receipt['native_mime']=mime
if raw.startswith(b'RIFF') and raw[8:12]==b'WAVE':OUT.write_bytes(raw)
elif re.match(r'audio/(L16|pcm)',mime,re.I):
 match=re.search(r'rate=(\d+)',mime);rate=int(match[1]) if match else 24000
 with wave.open(str(OUT),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(raw)
else:
 receipt.update(state='unsupported_native_audio_format');RECEIPT.write_text(json.dumps(receipt,indent=2)+'\n');raise SystemExit('Unsupported returned audio format; no automatic retry.')
with wave.open(str(OUT)) as w:duration=w.getnframes()/w.getframerate();receipt.update(duration_seconds=duration,sample_rate=w.getframerate(),channels=w.getnchannels())
receipt.update(state='saved',wav_sha256=hashlib.sha256(OUT.read_bytes()).hexdigest(),bytes=OUT.stat().st_size);RECEIPT.write_text(json.dumps(receipt,indent=2)+'\n')
plan.update(status='GENERATED — native audio saved; verification pending',paid_requests_made=1);(P/'request-plan.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(receipt,indent=2))
