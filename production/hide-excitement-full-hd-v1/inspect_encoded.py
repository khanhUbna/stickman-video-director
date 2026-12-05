from pathlib import Path
import json,subprocess
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent;D=P.parents[1]/'deliveries/hide-excitement-full-hd-v1';M=D/'why-you-hide-things-1080p-en.mp4';SHOTS=json.loads((P/'timeline.json').read_text())['shots']
frames=[round((s['start']+s['end'])/2*30) for s in SHOTS]
selection='+'.join(f'eq(n\\,{x})' for x in frames)
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(M),'-vf',f'select={selection},scale=480:270','-vsync','0',str(D/'reports/decoded-%02d.jpg')],check=True)
files=sorted((D/'reports').glob('decoded-[0-9][0-9].jpg'));assert len(files)==len(SHOTS),(len(files),len(SHOTS))
for k in range(3):
 subset=files[k*24:(k+1)*24];sheet=Image.new('RGB',(1920,((len(subset)+3)//4)*295),'#f3ecd9');g=ImageDraw.Draw(sheet)
 for j,f in enumerate(subset):
  idx=k*24+j;im=Image.open(f);x=j%4*480;y=j//4*295;sheet.paste(im,(x,y));g.text((x+6,y+272),f"{idx:02d} {SHOTS[idx]['action']} @ {frames[idx]/30:.2f}s",fill='#20334b')
 sheet.save(D/f'reports/decoded-sheet-{k+1}.jpg')
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss','7','-i',str(M),'-frames:v','1',str(D/'poster.jpg')],check=True)
print('Decoded all',len(files),'shot midpoint samples and native poster')
