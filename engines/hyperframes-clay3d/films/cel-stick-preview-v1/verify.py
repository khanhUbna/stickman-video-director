from pathlib import Path
from PIL import Image,ImageDraw
import subprocess,json,math,hashlib
P=Path(__file__).resolve().parent;D=P.parents[3]/'deliveries/cel-stick-preview-v1';v=D/'cel-stick-3d-face2d-20s.mp4'
data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(v)]))
a=next(s for s in data['streams'] if s['codec_type']=='video');audio=next(s for s in data['streams'] if s['codec_type']=='audio')
assert a['width']==1280 and a['height']==720 and int(a['nb_frames'])==600 and a['r_frame_rate']=='30/1'
assert abs(float(data['format']['duration'])-20)<.04
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(v),'-f','null','-'],check=True)
rows=json.loads((P/'reports/poses.json').read_text());assert len(rows)==600 and not any(r['reachErrors'] for r in rows)
slide=0;seat=0;prop=0;bone=0
for i,row in enumerate(rows):
 if row['t']>=8:seat=max(seat,abs(row['protagonist']['hip'][1]-.12-.67))
 owner=row['friend'] if row['owner']=='giver' else row['protagonist'];expected=[x+y for x,y in zip(owner['hands'][0 if row['owner']=='giver' else 1],[.16,-.10,.06])]
 prop=max(prop,math.dist(row['folder'],expected))
 for person in ['protagonist','friend']:
  ch=row[person]
  for j in range(2):
   bone=max(bone,abs(math.dist(ch['shoulders'][j],ch['elbows'][j])-.45),abs(math.dist(ch['elbows'][j],ch['hands'][j])-.45))
   hip=ch['hip'].copy();hip[0]+=-.12 if j==0 else .12
   bone=max(bone,abs(math.dist(hip,ch['knees'][j])-.55),abs(math.dist(ch['knees'][j],ch['feet'][j])-.57))
 if i:
  for j in range(2):
   if rows[i-1]['footContacts'][j] and row['footContacts'][j]:slide=max(slide,math.dist(rows[i-1]['protagonist']['feet'][j],row['protagonist']['feet'][j]))
assert max(slide,seat,prop,bone)<.001,(slide,seat,prop,bone)
sheet=Image.new('RGB',(1280,780),'white');draw=ImageDraw.Draw(sheet)
for i,t in enumerate([1,4.3,6.8,9.8,11.5,15,18.5]):
 f=P/'reports'/f'encoded-{i}.jpg';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',str(v),'-frames:v','1','-q:v','2',str(f)],check=True)
 im=Image.open(f);im.thumbnail((426,240));sheet.paste(im,((i%3)*426,(i//3)*260));draw.text(((i%3)*426+5,(i//3)*260+242),f'{t:.1f}s',fill='black')
sheet.save(P/'reports/encoded-sheet.jpg')
report=dict(duration_seconds=20,resolution=[1280,720],fps=30,frames=600,video_codec=a['codec_name'],audio_codec=audio['codec_name'],full_decode_passed=True,pose_samples=600,unreachable_frames=0,maximum_stance_ankle_drift_world_units=slide,maximum_seated_body_to_seat_gap_world_units=seat,maximum_folder_to_owner_offset_error_world_units=prop,maximum_bone_length_error_world_units=bone,renderer='Local Three.js WebGL, software Chromium capture',animation_pose_rate_hz=30,voices=False,sound='Original synthesized Foley/reaction notes',paid_service_calls=0,youtube_published=False,bytes=v.stat().st_size,sha256=hashlib.sha256(v.read_bytes()).hexdigest(),review_scope='Technical full decode, all source poses and sampled encoded stills. Not independent human full-speed viewing or creator approval.')
for f in [P/'reports/QA.json',D/'QA.json']:f.write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
