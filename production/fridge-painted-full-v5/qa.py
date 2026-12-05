from pathlib import Path
import json,subprocess,re,hashlib
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1];D=R/'deliveries/fridge-painted-full-v5';Q=D/'reports';Q.mkdir(exist_ok=True)
T=json.loads((P/'timeline.json').read_text());S=json.loads((P/'assets/speech.json').read_text());f=D/'fridge-painted-1080p-clean.mp4'
def run(a):return subprocess.run(a,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
x=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]).stdout)
v=next(a for a in x['streams'] if a['codec_type']=='video');a=next(a for a in x['streams'] if a['codec_type']=='audio')
assert [s['codec_type'] for s in x['streams']]==['video','audio'],'Unexpected subtitle or other stream'
assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'],a['codec_name'])==(1920,1080,'h264','yuv420p','aac')
assert v['avg_frame_rate']==v['r_frame_rate']=='30/1' and int(v['nb_frames'])==round(T['duration']*30)
assert abs(float(x['format']['duration'])-T['duration'])<.025
run(['ffmpeg','-v','error','-threads','2','-i',str(f),'-f','null','-'])
cmd=json.loads((P/'checks/render-command.json').read_text());assert not any('subtitles=' in z or 'ass=' in z for z in cmd)
report={'duration_seconds':float(x['format']['duration']),'width':v['width'],'height':v['height'],'fps':v['avg_frame_rate'],'frames':int(v['nb_frames']),'video':v['codec_name'],'audio':a['codec_name'],'full_decode':'PASS','bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'burned_subtitles':False,'subtitle_streams':0,'illustrations':34,'cuts':len(T['shots']),'source_is_native_1080':False,'source_note':'Originals are independently generated 1672×941 (or near-identical) full frames, normalized to 1920×1080; no small multi-panel crops.','speech_wpm':round(849/S['native_audio_seconds']*60,2),'hook_end':S['utterances'][0]['end']}
def audiohash(file):return run(['ffmpeg','-v','error','-i',str(file),'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-']).stdout.decode().strip()
ref=P/'assets/accepted-gemini-audio.m4a'
assert audiohash(f)==audiohash(ref),'Accepted audio differs'
report['accepted_gemini_audio_packet_identity']='EXACT';report['audio_hash']=audiohash(f)
log=run(['ffmpeg','-hide_banner','-i',str(f),'-af','volumedetect','-vn','-f','null','-']).stderr.decode();(Q/'audio.txt').write_text('\n'.join(l.rstrip() for l in log.splitlines())+'\n')
report['audio_levels']=re.findall(r'(?:mean_volume|max_volume):[^\n]+',log)
report['caption_sidecars']={}
for lang in ['en','vi']:
 txt=(D/f'captions-{lang}.srt').read_text();blocks=txt.strip().split('\n\n');prev=0;collected=[]
 for b in blocks:
  ls=b.splitlines();st,en=[int(h)*3600+int(m)*60+int(se)+int(ms)/1000 for h,m,se,ms in re.findall(r'(\d\d):(\d\d):(\d\d),(\d\d\d)',ls[1])]
  assert en>st and st>=prev-.002 and en<=T['duration'];prev=en;collected+=ls[2:]
 source=' '.join(t['text'] if lang=='en' else t['vi'] for t in S['utterances']);norm=lambda s:re.findall(r'\w+',s.lower().replace('’',"'"))
 assert norm(source)==norm(' '.join(collected))
 report['caption_sidecars'][lang]={'cues':len(blocks),'full_text':'EXACT','ordered_nonoverlap':True,'embedded_in_video':False}
report['decoded_shot_checks']=[]
for i,shot in enumerate(T['shots']):
 at=(shot['start']+shot['end'])/2
 run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(f),'-frames:v','1','-vf','scale=480:270','-threads','1',str(Q/f'shot-{i:02d}.png')])
 def proxy(path):
  raw=run(['ffmpeg','-v','error','-i',str(path),'-vf','scale=480:270','-frames:v','1','-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']).stdout
  return np.frombuffer(raw,dtype=np.uint8).reshape(270,480,3).astype(np.float32)
 actual=proxy(Q/f'shot-{i:02d}.png');expected=proxy(shot['image'])
 err=float(np.mean(np.abs(actual-expected))/255);bottom=float(np.mean(np.abs(actual[225:]-expected[225:]))/255)
 assert err<.045 and bottom<.045,(i,err,bottom)
 report['decoded_shot_checks'].append({'shot':i,'image_id':shot['image_id'],'midpoint':at,'whole_frame_error':round(err,5),'lower_frame_error':round(bottom,5)})
for page in range((len(T['shots'])+23)//24):
 first=page*24;n=min(24,len(T['shots'])-first)
 run(['ffmpeg','-v','error','-y','-framerate','1','-start_number',str(first),'-i',str(Q/'shot-%02d.png'),'-vf',f'tile=4x{(n+3)//4}:nb_frames={n}:color=black','-frames:v','1',str(Q/f'contact-{page}.jpg')])
for i,at in enumerate([1.7,13,99,160,200,275,335,336.9,339.3]):
 run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(f),'-frames:v','1','-threads','1',str(Q/f'full-{i:02d}.png')])
(Q/'qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='decoded_shot_checks'},indent=2))
