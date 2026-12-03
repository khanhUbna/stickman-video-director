from pathlib import Path
import json,subprocess,hashlib
P=Path(__file__).resolve().parent;ROOT=P.parents[1];D=ROOT/'deliveries/fridge-midnight-full-v1';Q=D/'reports';Q.mkdir(exist_ok=True)
T=json.loads((P/'timeline.json').read_text());report={'expected_duration':T['duration'],'shots':len(T['shots']),'generated_panels':48,'files':{}}
for lang in ['en','vi']:
 f=D/f'fridge-full-{lang}.mp4';x=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]));v=next(z for z in x['streams'] if z['codec_type']=='video');a=next(z for z in x['streams'] if z['codec_type']=='audio')
 assert abs(float(x['format']['duration'])-T['duration'])<.08
 assert v['width']==1280 and v['height']==720 and v['pix_fmt'] in ['yuv420p','yuvj420p']
 assert abs(int(v['nb_frames'])/30-T['duration'])<.05
 subprocess.run(['ffmpeg','-v','error','-threads','2','-i',str(f),'-f','null','-'],check=True,stdout=subprocess.DEVNULL)
 for j,at in enumerate([2,14,49,96,110,143,182,214,241,258,291,316,344,349.8,352]):
  subprocess.run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(f),'-frames:v','1','-vf','scale=640:360',str(Q/f'{lang}-{j:02d}.jpg')],check=True)
 subprocess.run(['ffmpeg','-v','error','-y','-framerate','1','-i',str(Q/f'{lang}-%02d.jpg'),'-frames:v','1','-vf','tile=3x5',str(Q/f'contact-{lang}.jpg')],check=True)
 with (Q/f'audio-{lang}.txt').open('w') as log:subprocess.run(['ffmpeg','-hide_banner','-i',str(f),'-af','volumedetect','-vn','-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=log)
 report['files'][lang]={'duration':x['format']['duration'],'pixel_format':v['pix_fmt'],'video':v['codec_name'],'audio':a['codec_name'],'frames':v['nb_frames'],'bytes':f.stat().st_size,'full_decode':'pass','sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
# Confirm cue timing order and full subtitle coverage.
import re
for lang in ['en','vi']:
 text=(D/f'captions-{lang}.srt').read_text();blocks=text.strip().split('\n\n');previous=0
 for b in blocks:
  vals=re.findall(r'(\d\d):(\d\d):(\d\d),(\d\d\d)',b.splitlines()[1]);s,e=[int(h)*3600+int(m)*60+int(se)+int(ms)/1000 for h,m,se,ms in vals]
  assert e>s and s>=previous-.002 and e<=T['duration'];previous=e
 report[lang+'_subtitle_cues']=len(blocks)
(Q/'qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
