from pathlib import Path
import json,subprocess,hashlib,re,concurrent.futures
P=Path(__file__).resolve().parent;D=P.parents[1]/'deliveries/hot-room-gemini-hd-v3';Q=D/'reports';Q.mkdir(exist_ok=True)
T=json.loads((P/'timeline.json').read_text());S=json.loads((P/'assets/speech.json').read_text());report={'duration':T['duration'],'shots':len(T['shots']),'panels':48,'hook_end':S['utterances'][0]['end'],'files':{},'caption_checks':{}}
def run(args):return subprocess.run(args,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def check(lang):
 f=D/f'hot-room-gemini-1080p-{lang}.mp4';x=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]).stdout);v=next(z for z in x['streams'] if z['codec_type']=='video');a=next(z for z in x['streams'] if z['codec_type']=='audio')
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
f=D/'hot-room-gemini-1080p-vi.mp4'
for i,s in enumerate(T['shots']):
 at=(s['start']+s['end'])/2;run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(f),'-frames:v','1','-vf','scale=480:270',str(Q/f'shot-{i:02d}.jpg')])
for page in [0,1]:
 first=page*32;count=min(32,len(T['shots'])-first)
 run(['ffmpeg','-v','error','-y','-framerate','1','-start_number',str(first),'-i',str(Q/'shot-%02d.jpg'),'-vf',f'tile={"4x8" if page==0 else "5x5"}:nb_frames={count}:color=black','-frames:v','1',str(Q/f'contact-{page}.jpg')])
# Larger caption/layout samples including the final payoff, both editions.
def turn_at(i):return (S['utterances'][i]['start']+S['utterances'][i]['end'])/2
for lang in ['en','vi']:
 for i,at in enumerate([1.8,15,turn_at(9),turn_at(16),turn_at(21),turn_at(23),turn_at(26),turn_at(29),turn_at(30),turn_at(31)]):
  run(['ffmpeg','-v','error','-y','-ss',str(at),'-i',str(D/f'hot-room-gemini-1080p-{lang}.mp4'),'-frames:v','1','-vf','scale=960:540',str(Q/f'{lang}-{i:02d}.jpg')])
(Q/'qa.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
