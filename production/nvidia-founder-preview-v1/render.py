from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,json,subprocess,sys
P=Path(__file__).resolve().parent;D=P.parents[1]/'deliveries/nvidia-founder-preview-v1';W,H=1280,720
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';FONT=ImageFont.truetype(F,25);SMALL=ImageFont.truetype(F,16);BIG=ImageFont.truetype(F,45)
INK='#202b30';WHITE='#fff9ed';LOG=[]
def ease(v):v=max(0,min(1,v));return v*v*(3-2*v)
def mix(a,b,v):return tuple(x+(y-x)*v for x,y in zip(a,b))
def line(d,pts,w=6,col=INK):
 d.line(pts,fill=col,width=w,joint='curve')
 for x,y in pts:d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=col)
def ik(a,b,side):
 dx,dy=b[0]-a[0],b[1]-a[1];r=math.hypot(dx,dy);assert 10<r<170,(a,b,r)
 q=(80**2-90**2+r*r)/(2*r);h=math.sqrt(max(0,80**2-q*q))
 return(a[0]+dx/r*q-dy/r*h*side,a[1]+dy/r*q+dx/r*h*side)
def head(im,x,y,kind,t,mood=0):
 # Face is vector art, never distorted photograph; short collar overlap.
 d=ImageDraw.Draw(im);r=62 if kind==0 else 57
 if kind==2:d.ellipse((x+34,y-57,x+91,y+37),fill='#523c38',outline=INK,width=3)
 d.ellipse((x-r,y-r,x+r,y+r),fill=WHITE,outline=INK,width=4)
 if kind==0:
  hair=[(x-60,y-12),(x-66,y-49),(x-39,y-80),(x-22,y-67),(x+9,y-88),(x+32,y-70),(x+52,y-76),(x+65,y-42),(x+52,y-5),(x+38,y-34),(x+25,y-44),(x+6,y-30),(x-28,y-22)]
  d.polygon(hair,fill='#754b32',outline=INK);d.line(hair+[hair[0]],fill=INK,width=3)
 else:
  hair=[(x-56,y+1),(x-61,y-40),(x-40,y-65),(x-13,y-57),(x+5,y-72),(x+34,y-59),(x+57,y-31),(x+52,y+8),(x+36,y-32),(x+7,y-37),(x-23,y-14)]
  d.polygon(hair,fill='#292c31' if kind==1 else '#523c38',outline=INK)
 bt=t+kind*.27
 blink=any(a<bt<a+.13 for a in [2.8,7.1,10.8,16.3,18.4])
 for dx in [-22,22]:
  if blink:d.line((x+dx-4,y+4,x+dx+4,y+4),fill=INK,width=2)
  else:
   gx=4 if t>13.5 and kind==0 else 0;gy=5 if 6.2<t<13.5 else 0
   d.ellipse((x+dx-3+gx,y-2+gy,x+dx+3+gx,y+9+gy),fill=INK)
 if kind==1:
  for dx in [-25,24]:d.rounded_rectangle((x+dx-18,y-10,x+dx+18,y+18),radius=5,outline=INK,width=3)
  d.line((x-7,y,x+6,y),fill=INK,width=3)
 for dx in [-23,23]:
  tilt=(-4 if dx<0 else 4)*mood;d.line((x+dx-10,y-20+tilt,x+dx+10,y-23-tilt),fill=INK,width=3)
 if mood>.7:d.arc((x-13,y+29,x+13,y+47),180,350,fill=INK,width=3)
 else:d.arc((x-13,y+15,x+13,y+34),0,170,fill=INK,width=3)
def actor(im,x,y,kind,t,hands=None,mood=0):
 d=ImageDraw.Draw(im);bob=1.4*math.sin(t*2+kind);y+=bob
 shoulders=[(x-29,y+78),(x+29,y+78)]
 if hands is None:hands=[(x-65,y+200),(x+65,y+200)]
 elbows=[ik(shoulders[i],hands[i],-1 if i==0 else 1) for i in range(2)]
 # legs remain grounded; torso support shifts independently of the head.
 for dx in [-15,15]:line(d,[(x+dx,y+189),(x+dx+5,y+276),(x+dx,y+355)],6);d.ellipse((x+dx-10,y+349,x+dx+17,y+360),fill=INK)
 for i in range(2):line(d,[shoulders[i],elbows[i],hands[i]],6)
 d.rounded_rectangle((x-7,y+54,x+7,y+80),radius=3,fill=WHITE,outline=INK,width=2)
 col=['#3d7e78','#555a78','#b76e52'][kind]
 d.polygon([(x-29,y+70),(x-43,y+100),(x-30,y+106),(x-29,y+191),(x+29,y+191),(x+30,y+106),(x+43,y+100),(x+29,y+70)],fill=col,outline=INK)
 d.line((x-29,y+70,x-43,y+100,x-30,y+106,x-29,y+191,x+29,y+191,x+30,y+106,x+43,y+100,x+29,y+70),fill=INK,width=3)
 d.line((x-12,y+70,x,y+88,x+12,y+70),fill=INK,width=2)
 for hx,hy in hands:d.ellipse((hx-9,hy-8,hx+9,hy+8),fill=WHITE,outline=INK,width=3)
 head(im,x,y,kind,t,mood)
 LOG.append(dict(t=round(t,4),kind=kind,shoulders=shoulders,elbows=elbows,hands=hands))
 return hands

def set_room():
 im=Image.new('RGB',(W,H),'#b2aaa1');d=ImageDraw.Draw(im)
 d.rectangle((0,570,W,H),fill='#796d60')
 for yy in range(580,720,45):d.line((0,yy,W,yy),fill='#6d6258',width=2)
 d.rectangle((30,75,360,410),fill='#6e7478',outline=INK,width=5)
 for yy,col in [(83,'#c7a0aa'),(160,'#dba8a0'),(240,'#edb68d'),(320,'#edc18f')]:d.rectangle((38,yy,352,yy+85),fill=col)
 for xx in range(50,350,50):d.rectangle((xx,330+(xx%35),xx+40,405),fill='#686677')
 for xx in [140,250]:d.line((xx,80,xx,408),fill='#4f575b',width=7)
 d.rectangle((950,80,1230,405),fill='#ac875c',outline='#544538',width=7)
 for i in range(6):
  x=972+(i%3)*80;y=105+(i//3)*140;d.rectangle((x,y,x+61,y+105),fill='#ede4cf',outline=INK,width=1);d.ellipse((x+25,y+3,x+31,y+9),fill='#495b64')
  d.rectangle((x+18,y+35,x+44,y+62),outline='#666b62',width=2)
  for dx in [18,31,44]:d.line((x+dx,y+25,x+dx,y+35),fill='#666b62',width=1)
 d.rectangle((420,80,780,112),fill='#61594f');d.rectangle((430,105,440,350),fill='#61594f');d.rectangle((765,105,775,350),fill='#61594f')
 for i in range(9):d.rectangle((450+i*32,120+(i%3)*7,472+i*32,194),fill=['#59636e','#ac8b6a','#6e7d6d'][i%3],outline='#443e39',width=2)
 d.rectangle((430,198,780,211),fill='#61594f');d.rectangle((450,225,605,309),fill='#a28a6f',outline='#594e40',width=2)
 d.line((470,244,585,244),fill='#72634e',width=3)
 d.rounded_rectangle((685,229,760,326),radius=5,fill='#e6dfca',outline=INK,width=3)
 return im
BG=set_room()
def table(d,y=452):
 d.rectangle((210,y+20,229,690),fill='#604b37');d.rectangle((1060,y+20,1079,690),fill='#604b37')
 d.polygon([(140,y),(1110,y),(1195,y+110),(75,y+110)],fill='#bd8c5d',outline=INK);d.line((75,y+110,1195,y+110),fill='#614b36',width=6)
 for i in range(6):d.line((160,y+10+i*17,1080+i*11,y+10+i*17),fill='#aa794d',width=1)
def paper(d,x,y):
 d.polygon([(x,y),(x+155,y),(x+174,y+72),(x-16,y+72)],fill='#f2e8d4',outline='#5b584f')
 d.rectangle((x+40,y+20,x+90,y+48),outline='#657075',width=2)
 for dx in [46,60,74,88]:d.line((x+dx,y+12,x+dx,y+20),fill='#657075',width=2)
def chip(d,hand):
 x,y=hand[0]+23,hand[1]-9
 d.rectangle((x-25,y-25,x+25,y+25),fill='#6e9dbe',outline=INK,width=3)
 d.rectangle((x-16,y-16,x+16,y+16),outline='#c6d9e2',width=2)
 for dx in [-18,-6,6,18]:
  for sign in [-1,1]:d.line((x+dx,y+sign*25,x+dx,y+sign*34),fill=INK,width=4)
 d.ellipse((hand[0]-10,hand[1]-8,hand[0]+9,hand[1]+8),fill=WHITE,outline=INK,width=2)
def frame(t):
 im=BG.copy();d=ImageDraw.Draw(im)
 if t<6.2:
  a=actor(im,375,232,1,t,[(335,418),(425,407)],.3)
  actor(im,930,233,2,t,[(896,415),(978,412)],.3)
  q=ease((t-1.5)/.8);r=mix((718,419),(742,365),q)
  h=actor(im,655,213,0,t,[(608,430),r],.15+.6*ease((t-4)/2))
  table(d);d.rounded_rectangle((565,409,650,470),radius=3,fill='#614a37',outline=INK,width=3)
  d.line((577,422,636,422),fill='#e3d7c3',width=3)
  for yy in [435,447,459]:d.line((577,yy,627,yy),fill='#ac9678',width=2)
  d.rounded_rectangle((454,25,826,103),radius=8,fill='#eee3ce',outline=INK,width=4);d.text((501,36),'$40,000',font=BIG,fill='#242827')
 elif t<13.5:
  # Real arm contact: pencil follows the writing wrist over the blueprint.
  pen=(510+19*math.sin((t-6.2)*1.8),469+6*math.sin((t-6.2)*2.8))
  actor(im,440,240,0,t,[(391,462),pen],.1)
  actor(im,800,238,1,t,[(750+3*math.sin(t*8),455),(845+3*math.sin(t*7),455)],0)
  actor(im,1080,230,2,t,[(1036,365),(1178,315+8*math.sin(t))],0)
  table(d);paper(d,438,458);d.line((pen[0],pen[1],pen[0]+12,pen[1]-26),fill='#333c42',width=4)
  d.rounded_rectangle((660,325,843,440),radius=8,fill='#c5bca5',outline=INK,width=4);d.rectangle((679,342,825,418),fill='#294540',outline=INK,width=3)
  for i in range(4):d.line((690,355+i*13,700+int(85*ease((t-6.4-i*.3)/.8)),355+i*13),fill='#a4c882',width=2)
  d.rectangle((676,449,858,465),fill='#c9bda6',outline=INK,width=2)
  for i in range(13):d.line((684+i*13,451,687+i*13,462),fill='#777b70',width=1)
 else:
  actor(im,355,237,1,t,[(319,410),(400,410)],.5)
  actor(im,1000,235,2,t,[(961,412),(1045,415)],.6)
  u=ease((t-13.5)/1.1);rh=mix((745,439),(788,356),u)
  lh=mix((607,410),(605,270),ease((t-14.9)/.8))
  actor(im,655,210,0,t,[lh,rh],.85)
  table(d);paper(d,545,460)
  d.line((635,480,635,510,545,531),fill='#626762',width=4);d.line((635,510,742,531),fill='#626762',width=4)
  d.rounded_rectangle((460,512,585,551),radius=5,fill='#d6a165',outline=INK,width=2)
  d.rounded_rectangle((713,512,843,551),radius=5,fill='#85b3bb',outline=INK,width=2)
  d.text((488,520),'REVISE',font=SMALL,fill=INK);d.text((731,520),'RESTART',font=SMALL,fill=INK)
  chip(d,rh)
 if 6.2<=t<13.5:im=im.crop((220,110,1240,680)).resize((W,H),Image.Resampling.LANCZOS)
 elif t>=13.5:im=im.crop((250,60,1150,640)).resize((W,H),Image.Resampling.LANCZOS)
 d=ImageDraw.Draw(im)
 d.text((24,18),'YOUR TEAM  /  A WHAT-IF SCENARIO',font=SMALL,fill=INK)
 cues=json.loads((P/'assets/speech.json').read_text())['cues']
 # Sentence-aware captions, no long line overflowing frame.
 cap=next((r['text'] for r in cues if r['start']<=t<r['end']),None)
 if cap:
  if len(cap)>85:
   cap=cap.replace('and that much','\nand that much')
  lines=cap.split('\n');y=650 if len(lines)==1 else 615
  for txt in lines:
   ww=d.textlength(txt,font=FONT);d.rounded_rectangle(((W-ww)/2-12,y-3,(W+ww)/2+12,y+34),radius=5,fill='#fff8e9');d.text(((W-ww)/2,y),txt,font=FONT,fill=INK);y+=40
 return im
if __name__=='__main__':
 D.mkdir(exist_ok=True,parents=True)
 if '--sheet' in sys.argv:
  sh=Image.new('RGB',(1280,720),'white')
  for i,t in enumerate([1,4,7,10,14,18]):sh.paste(frame(t).resize((426,240)),((i%3)*426,(i//3)*360))
  sh.save(P/'reports/draft-sheet.jpg');sys.exit()
 out=D/'nvidia-startup-preview-20s.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','pipe:0','-i',str(P/'assets/demo-audio.wav'),'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t','20','-movflags','+faststart',str(out)]
 pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(600):pr.stdin.write(frame(i/30).tobytes())
 pr.stdin.close();assert pr.wait()==0
 (P/'reports/poses.json').write_text(json.dumps(LOG));print(out)
