from pathlib import Path
import wave,json,subprocess,hashlib,shutil
P=Path(__file__).resolve().parent;D=P.parents[1]/'deliveries/gemini-voice-preview-v1';D.mkdir(parents=True,exist_ok=True)
with wave.open(str(P/'gemini-flash-20s.wav')) as w:
 rate=w.getframerate();channels=w.getnchannels();width=w.getsampwidth();raw=w.readframes(w.getnframes())
assert (rate,channels,width)==(24000,1,2)
start=33.55;end=len(raw)/(rate*channels*width);unit=channels*width
excerpt=raw[round(start*rate)*unit:]
def wav(path,pcm):
 with wave.open(str(path),'wb') as w:w.setnchannels(channels);w.setsampwidth(width);w.setframerate(rate);w.writeframes(pcm)
wav(D/'gemini-puck-story-native.wav',excerpt)
# All insertion points lie in measured silence, not inside spoken words.
# Only silence is added; each speech sample retains its original rate and pitch.
cuts=[37.8,42.25,43.6,45.5,47.1];extra=[.50,.50,.45,.45,.50];parts=[bytes(round(.25*rate)*unit)];cursor=round(start*rate)*unit
for at,pause in zip(cuts,extra):
 boundary=round(at*rate)*unit;parts.extend([raw[cursor:boundary],bytes(round(pause*rate)*unit)]);cursor=boundary
parts.append(raw[cursor:]);result=b''.join(parts);target=20*rate*unit;assert len(result)<target
result+=bytes(target-len(result));wav(D/'gemini-puck-20s.wav',result)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(D/'gemini-puck-20s.wav'),'-c:a','libmp3lame','-q:a','2',str(D/'gemini-puck-20s.mp3')],check=True)
for name in ['script-en.txt','script-vi.txt']:shutil.copy2(P/name,D/name)
receipt=json.loads((P/'gemini-flash-20s.wav.request.json').read_text())
qa={'provider':'Google Gemini API','model':receipt['model'],'voice':receipt['voice'],'requests':1,'automatic_retries':0,'native_return_duration':receipt['duration_seconds'],'excluded_leading_instruction_read_seconds':start,'native_story_excerpt_seconds':len(excerpt)/(rate*unit),'preview_seconds':len(result)/(rate*unit),'postprocessing':'Removed spoken setup directions. Added silence at measured sentence gaps and edges to make 20s; no time stretching, pitch changes, music or extra generation.','silence_insertion_points_in_native_audio':cuts,'extra_silence_seconds':extra,'sample_rate':rate,'channels':channels,'invoice_verified':False,'source_sha256':receipt['wav_sha256'],'preview_sha256':hashlib.sha256(result).hexdigest()}
for name in ['gemini-puck-20s.wav','gemini-puck-20s.mp3','gemini-puck-story-native.wav']:
 subprocess.run(['ffmpeg','-v','error','-i',str(D/name),'-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
qa['full_decode']='PASS';(D/'qa.json').write_text(json.dumps(qa,indent=2)+'\n');(P/'edit.json').write_text(json.dumps(qa,indent=2)+'\n')
plan=json.loads((P/'request-plan.json').read_text());plan.update(status='GENERATED AND DECODE-VERIFIED; 20s story preview available',paid_requests_made=1,actual_native_duration=receipt['duration_seconds'],delivered_preview_seconds=20);(P/'request-plan.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(qa,indent=2))
