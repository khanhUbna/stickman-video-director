"""Check the encoded demo and every authored pose. Not a human acceptance test."""
from pathlib import Path
from PIL import Image, ImageDraw
import subprocess, json, math, hashlib
P=Path(__file__).resolve().parent
D=P.parents[3]/'deliveries/jensen-chip-preview-v1'
v=D/'jensen-chip-motion-20s.mp4'
data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(v)]))
a=next(s for s in data['streams'] if s['codec_type']=='video')
audio=next(s for s in data['streams'] if s['codec_type']=='audio')
assert (a['width'],a['height'],int(a['nb_frames']),a['r_frame_rate'])==(1280,720,600,'30/1')
assert a['codec_name']=='h264' and audio['codec_name']=='aac'
assert abs(float(data['format']['duration'])-20)<.04
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(v),'-f','null','-'],check=True)
rows=json.loads((P/'reports/poses.json').read_text())
assert len(rows)==600 and not any(r['reachErrors'] for r in rows)
assert not json.loads((P/'reports/browser.json').read_text())['errors']
slide=bone=prop=center=0
pickup=[.23,1.4575,.55]
for i,row in enumerate(rows):
 ch=row['protagonist']
 for j in range(2):
  bone=max(bone,abs(math.dist(ch['shoulders'][j],ch['elbows'][j])-.45),abs(math.dist(ch['elbows'][j],ch['hands'][j])-.45))
  hip=ch['hip'].copy();hip[0]+=-.12 if j==0 else .12
  bone=max(bone,abs(math.dist(hip,ch['knees'][j])-.55),abs(math.dist(ch['knees'][j],ch['feet'][j])-.57))
  if i and rows[i-1]['footContacts'][j] and row['footContacts'][j]:
   slide=max(slide,math.dist(rows[i-1]['protagonist']['feet'][j],ch['feet'][j]))
 expected=ch['hands'][1] if row['held'] else pickup
 prop=max(prop,math.dist(row['chipPivot'],expected))
 angle=row['chipAngle'];offset=[.13,.01*math.cos(angle)-.02*math.sin(angle),.01*math.sin(angle)+.02*math.cos(angle)]
 expected_center=[x+y for x,y in zip(row['chipPivot'],offset)]
 center=max(center,math.dist(expected_center,row['chipCenter']))
 if not row['held']:assert abs(row['chipCenter'][1]-.0175-1.45)<1e-9
assert max(slide,bone,prop,center)<.001,(slide,bone,prop,center)
sheet=Image.new('RGB',(1280,780),'white');draw=ImageDraw.Draw(sheet)
for i,t in enumerate([1,4.5,6.8,9.5,12.5,16.5,18.5]):
 f=P/'reports'/f'encoded-{i}.jpg'
 subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(v),'-frames:v','1','-q:v','2',str(f)],check=True)
 im=Image.open(f);im.thumbnail((426,240));sheet.paste(im,((i%3)*426,(i//3)*260));draw.text(((i%3)*426+5,(i//3)*260+242),f'{t:.1f}s',fill='black')
sheet.save(P/'reports/encoded-sheet.jpg')
sheet.save(D/'preview.jpg')
report=dict(duration_seconds=float(data['format']['duration']),resolution=[1280,720],fps=30,frames=600,video_codec=a['codec_name'],audio_codec=audio['codec_name'],full_decode_passed=True,pose_samples=600,unreachable_frames=0,maximum_stance_ankle_drift_world_units=slide,maximum_bone_length_error_world_units=bone,maximum_chip_to_owner_error_world_units=prop,maximum_chip_rigid_center_error_world_units=center,renderer='Local Three.js WebGL, software Chromium capture',variant=rows[0]['variant'],animation_pose_rate_hz=30,voices=False,sound='Original synthesized Foley and reaction notes',paid_service_calls=0,youtube_published=False,bytes=v.stat().st_size,sha256=hashlib.sha256(v.read_bytes()).hexdigest(),review_scope='Full technical decode, all source poses and sampled encoded stills. No independent human full-speed viewing or creator acceptance.')
for f in [P/'reports/QA.json',D/'QA.json']:f.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
