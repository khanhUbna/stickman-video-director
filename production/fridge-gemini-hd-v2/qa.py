from pathlib import Path
import json,subprocess,hashlib,re,concurrent.futures
import numpy as np
P=Path(__file__).resolve().parent;D=P.parents[1]/'deliveries/fridge-gemini-hd-v2';Q=D/'reports';Q.mkdir(exist_ok=True)
T=json.loads((P/'timeline.json').read_text());S=json.loads((P/'assets/speech.json').read_text());report={'duration':T['duration'],'shots':len(T['shots']),'panels':48,'hook_end':S['utterances'][0]['end'],'files':{},'caption_checks':{}}
def run(args):return subprocess.run(args,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def check(lang):
 f=D/f'fridge-gemini-1080p-{lang}.mp4';x=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]).stdout);v=next(z for z in x['streams'] if z['codec_type']=='video');a=next(z for z in x['streams'] if z['codec_type']=='audio')
 assert abs(float(x['format']['duration'])-T['duration'])<.05
 assert (v['width'],v['height'],v['codec_name'],a['codec_name'])==(1920,1080,'h264','aac')
 assert v['r_frame_rate']=='30/1' and int(v['nb_frames'])==round(T['duration']*30)
 run(['ffmpeg','-v','error','-threads','2','-i',str(f),'-f','null','-'])
 audio=run(['ffmpeg','-hide_banner','-i',str(f),'-af','volumedetect','-vn','-f','null','-']).stderr.decode();(Q/f'audio-{lang}.txt').write_text(audio)
 return lang,{'duration':x['format']['duration'],'width':v['width'],'height':v['height'],'pixel_format':v['pix_fmt'],'video':v['codec_name'],'audio':a['codec_name'],'fps':v['r_frame_rate'],'frames':v['nb_frames'],'full_decode':'PASS','bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 for lang,data in ex.map(check,['en','vi']):report['files'][lang]=data
for lang in ['en','vi']:
 blocks=(D/f'captions-{lang}.srt').read_text().strip().split('\n\n');previous=0;mincue=100;content=[]
 for b in blocks:
  lines=b.splitlines();a=re.findall(r'(\d\d):(\d\d):(\d\d),(\d\d\d)',lines[1]);st,en=[int(h)*3600+int(m)*60+int(s)+int(ms)/1000 for h,m,s,ms in a]
  assert en>st and st>=previous-.002 and en<=T['duration']+.01
  mincue=min(mincue,en-st);previous=en;content+=lines[2:]
 ref=' '.join(t['text'] if lang=='en' else t['vi'] for t in S['utterances'])
 norm=lambda text:re.findall(r'\w+',text.lower().replace('’',"'"))
 assert norm(' '.join(content))==norm(ref),lang+' caption text differs from full script'
 report['caption_checks'][lang]={'cues':len(blocks),'source_text_coverage':'EXACT','ordered_nonoverlap':True,'minimum_cue_seconds':round(mincue,3)}
# Check every shot at a decoded mid-frame in the real Vietnamese MP4.
f=D/'fridge-gemini-1080p-vi.mp4'
for i,s in enumerate(T['shots']):
 at=(s['start']+s['end'])/2;run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(f),'-frames:v','1','-vf','scale=480:270',str(Q/f'shot-{i:02d}.jpg')])
# Compare actual decoded composition against the intended image above subtitles.
# A nominal frame count alone cannot detect a frozen/mistimed chapter join.
composition=[]
for i,shot in enumerate(T['shots']):
 def proxy(path):
  raw=run(['ffmpeg','-v','error','-i',str(path),'-vf','scale=480:270','-frames:v','1','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']).stdout
  return np.frombuffer(raw,dtype=np.uint8).reshape(270,480,3)[:205].astype(np.float32)
 actual=proxy(Q/f'shot-{i:02d}.jpg');expected=proxy(shot['image'])
 err=float(np.mean(np.abs(actual-expected))/255)
 composition.append({'shot':i,'midpoint':(shot['start']+shot['end'])/2,'normalized_mean_absolute_error':round(err,5)})
 assert err<.055, f'Shot {i} composition/timing mismatch: {err}'
report['decoded_composition_checks']=composition
for page in range((len(T['shots'])+23)//24):
 first=page*24;count=min(24,len(T['shots'])-first)
 run(['ffmpeg','-v','error','-y','-framerate','1','-start_number',str(first),'-i',str(Q/'shot-%02d.jpg'),'-vf',f'tile=4x{(count+3)//4}:nb_frames={count}:color=black','-frames:v','1',str(Q/f'contact-{page}.jpg')])
# Larger caption/layout samples including the final payoff, both editions.
def turn_at(i):return (S['utterances'][i]['start']+S['utterances'][i]['end'])/2
for lang in ['en','vi']:
 for i,at in enumerate([1.8,15,turn_at(8),turn_at(16),turn_at(19),turn_at(23),turn_at(26),turn_at(30),turn_at(33),turn_at(39),turn_at(45),turn_at(46),turn_at(47)]):
  run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(D/f'fridge-gemini-1080p-{lang}.mp4'),'-frames:v','1','-vf','scale=960:540',str(Q/f'{lang}-{i:02d}.jpg')])
audio_hashes={}
for lang in ['en','vi']:
 audio_hashes[lang]=run(['ffmpeg','-v','error','-i',str(D/f'fridge-gemini-1080p-{lang}.mp4'),'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']).stdout.decode().strip()
assert audio_hashes['en']==audio_hashes['vi'],'Edition audio differs'
report['identical_english_audio_in_both_editions']=True
report['native_voice_wpm']=round(849/S['native_audio_seconds']*60,2)
report['audio_stream_hashes']=audio_hashes
(Q/'qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
