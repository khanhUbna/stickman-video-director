from pathlib import Path
from PIL import Image,ImageDraw
import subprocess,json,hashlib,math
P=Path(__file__).resolve().parent;D=P.parents[1]/'deliveries/nvidia-founder-preview-v1';v=D/'nvidia-startup-preview-20s.mp4'
def tc(t):
 n=round(t*1000);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
c=json.loads((P/'assets/speech.json').read_text())['cues']
vi=['Bạn có 40.000 đô và hai người bạn.','Theo Fortune, NVIDIA bắt đầu với ba nhà sáng lập và số tiền ấy trong ngân hàng.','Bạn được trao cùng mức ngân sách khởi đầu.','Nhưng làm ra con chip mới chỉ là vấn đề đầu tiên.','Bạn sẽ sửa tiếp, hay bắt đầu lại?']
for lang,texts in [('en',[r['text'] for r in c]),('vi',vi)]:
 (D/f'captions-{lang}.srt').write_text('\n\n'.join(f'{i+1}\n{tc(r["start"])} --> {tc(r["end"])}\n{text}' for i,(r,text) in enumerate(zip(c,texts)))+'\n')
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(v)]));vid=next(r for r in probe['streams'] if r['codec_type']=='video');aud=next(r for r in probe['streams'] if r['codec_type']=='audio');assert vid['nb_frames']=='600' and vid['r_frame_rate']=='30/1' and abs(float(probe['format']['duration'])-20)<.04
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(v),'-f','null','-'],check=True)
rows=json.loads((P/'reports/poses.json').read_text());err=0
for r in rows:
 for a,b,c in zip(r['shoulders'],r['elbows'],r['hands']):err=max(err,abs(math.dist(a,b)-80),abs(math.dist(b,c)-90))
assert err<.001
sheet=Image.new('RGB',(1280,550),'white')
for i,t in enumerate([2,5,8,11,14.5,18]):
 f=P/'reports'/f'encoded-{i}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(v),'-frames:v','1','-q:v','2',str(f)],check=True)
 im=Image.open(f);im.thumbnail((426,240));sheet.paste(im,((i%3)*426,(i//3)*275))
sheet.save(P/'reports/encoded-sheet.jpg')
qa=dict(duration=20,resolution=[vid['width'],vid['height']],fps=30,frames=600,full_decode_passed=True,articulated_poses_checked=len(rows),arm_length_error_max=err,voice='Kokoro am_michael local generic demo',paid_api_calls=0,creator_approved_static_board=True,creator_approved_motion=False,review='Encoded sample frames, full decode and fixed-length arm checks. Not independent full-speed human viewing or an assertion of perfect natural motion.',sha256=hashlib.sha256(v.read_bytes()).hexdigest(),bytes=v.stat().st_size)
for f in [P/'reports/QA.json',D/'QA.json']:f.write_text(json.dumps(qa,indent=2))
print(json.dumps(qa,indent=2))
