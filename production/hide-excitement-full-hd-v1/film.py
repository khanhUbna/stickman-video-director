"""Native 1920x1080 story-specific painted stickman performance.
No frame-level enlargement. Camera views redraw art/props at final coordinates.
"""
from pathlib import Path
from functools import lru_cache
import json,math,bisect
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import rig
P=Path(__file__).resolve().parent
W,H=1920,1080;FPS=30;INK='#20334b';C=(1.5,0.,0.)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
S=json.loads((P/'assets/speech.json').read_text()) if (P/'assets/speech.json').exists() else None
TL=json.loads((P/'timeline.json').read_text()) if (P/'timeline.json').exists() else {'shots':[],'duration':250}
SHOTS=TL['shots'];STARTS=[s['start'] for s in SHOTS];DURATION=TL['duration']
def ease(t):return rig.ease(t)
def phase(t,a,b):return ease((t-a)/max(.001,b-a))
def mix(a,b,u):return rig.mix(a,b,u)
def pt(p):return np.array(p)*C[0]+C[1:]
def xy(p):return tuple(round(float(v)) for v in pt(p))
def bbox(b):return (*xy(b[:2]),*xy(b[2:]))
def line(im,points,color=INK,width=3):ImageDraw.Draw(im).line([xy(x) for x in points],fill=color,width=max(1,round(width*C[0])),joint='curve')
def poly(im,points,fill,outline=INK,width=2):
 g=ImageDraw.Draw(im);pp=[xy(x) for x in points];g.polygon(pp,fill=fill)
 if outline:g.line(pp+[pp[0]],fill=outline,width=max(1,round(width*C[0])),joint='curve')
def ellipse(im,b,fill,outline=None,width=2):ImageDraw.Draw(im).ellipse(bbox(b),fill=fill,outline=outline,width=max(1,round(width*C[0])))
def rect(im,b,fill,outline=None,width=2,r=0):
 g=ImageDraw.Draw(im);bb=bbox(b)
 if r:g.rounded_rectangle(bb,round(r*C[0]),fill=fill,outline=outline,width=max(1,round(width*C[0])))
 else:g.rectangle(bb,fill=fill,outline=outline,width=max(1,round(width*C[0])))
def txt(im,p,s,size=24,color=INK,bold=False):ImageDraw.Draw(im).text(xy(p),s,font=ImageFont.truetype(BOLD if bold else FONT,round(size*C[0])),fill=color)
def camera(name):
 global C
 C={'wide':(1.5,0.,0.),'medium':(1.85,-180.,-40.),'face':(2.65,-690.,-135.),'desk':(2.7,-1160.,-650.),'insert':(1.5,0.,0.)}[name]
@lru_cache(maxsize=3)
def background(name):
 source=Image.open(P/'art'/('living-day.png' if name=='living' else 'studio-day.png')).convert('RGBA')
 # Native 1:1 painting in a 1920x1080 architectural surround. No enlargement.
 im=Image.new('RGBA',(W,H),'#eadbc1');g=ImageDraw.Draw(im);x=(W-source.width)//2
 im.alpha_composite(source,(x,0))
 # Foreground oak planks are authored directly at output resolution.
 floor=source.height
 g.rectangle((0,floor,W,H),fill='#d8ae76')
 for yy in range(floor+4,H,37):
  g.line([(0,yy),(W,yy)],fill='#b68c5b',width=2)
  for xx in range((yy%3)*110,W,370):g.line([(xx,yy),(xx+70,yy+37)],fill='#c59b67',width=1)
 # Architectural framing masks the joins without rescaling the painting.
 for xx in [0,W-x]:
  g.rectangle((xx,0,xx+x,H),fill='#c6dae0');g.rectangle((xx+14,0,xx+24,H),fill='#e9f0e6');g.rectangle((xx+x-15,0,xx+x-7,H),fill='#8eafbe')
 g.rectangle((0,0,W,16),fill='#91b0bd')
 return im

def pose(x=620,lean=0,crouch=0,expr='normal',head=0):
 a={'hip':np.array([float(x),426.+crouch]),'feet':{'left':np.array([x-25.,590.]),'right':np.array([x+28.,590.])},'wr':{},'lean':lean,'head':head,'expr':expr,'plants':{'left':True,'right':True}}
 rest(a);return a
def rest(a):
 for side in ['left','right']:a['wr'][side]=a['hip']+rig.rotate([-68 if side=='left' else 72,-6],a['lean'])
def fixed_pose(x=620,lean=0,crouch=0,expr='normal',head=0):
 a=pose(x,lean,crouch,expr,head);a['feet']={'left':np.array([595.,590.]),'right':np.array([648.,590.])};return a
def walk(t,start=420,end=620,duration=2.2):
 n=max(4,math.ceil(abs(end-start)/70));n+=n%2;dt=duration/n;feet={};plants={}
 for side in ['left','right']:
  off=-25 if side=='left' else 28;x=start+off;moving=False
  for i in range(n):
   if ('left' if i%2==0 else 'right')!=side:continue
   target=start+(end-start)*min(1,(i+1)/(n-1))+off;begin=i*dt
   if t>=begin+dt:x=target
   elif t>=begin:u=(t-begin)/dt;feet[side]=np.array([x+(target-x)*ease(u),590-19*math.sin(math.pi*u)]);moving=True;break
   else:break
  if not moving:feet[side]=np.array([float(x),590.])
  plants[side]=not moving
 x=(feet['left'][0]+feet['right'][0])/2;a=pose(x);a['feet']=feet;a['plants']=plants
 a['hip'][1]=max(feet[side][1]-math.sqrt(174**2-(feet[side][0]-(x+(-18 if side=='left' else 18)*1.1))**2) for side in feet)
 a['hip'][1]+=8
 swing=math.sin(t/dt*math.pi)
 for side in ['left','right']:a['wr'][side]=a['hip']+[(-68+12*swing) if side=='left' else (72-12*swing),-5]
 return a

def actor(im,a,prop=None,held=None,who='hero'):
 # All bone lengths and sprite transforms are evaluated in output pixels.
 rig.S=1.1*C[0];rig.FLOOR=xy([0,590])[1]
 rig.LINE_SCALE=C[0]
 row=rig.actor(im,pt(a['hip']),view='front',angle=a['lean'],head_angle=a['head'],expression=a['expr'],feet={k:pt(v) for k,v in a['feet'].items()},wrists={k:pt(v) for k,v in a['wr'].items()},who=who,prop_draw=prop,held={k:{**v,'point':pt(v['point'])} for k,v in (held or {}).items()})
 for side in row['legs']:row['legs'][side]['planted']=a['plants'][side]
 # Convert metrics back to story coordinates for stable-foot checks across cameras.
 row['world_feet']={k:list(map(float,v)) for k,v in a['feet'].items()};return row

def table(im,drawer=0):
 poly(im,[(682,454),(1123,454),(1164,489),(650,489)],'#d8b17e','#876d50',3)
 poly(im,[(658,489),(1155,489),(1150,515),(663,515)],'#b78e60','#81664b',2)
 for x in [680,1110]:poly(im,[(x,515),(x+15,515),(x+12,614),(x-3,614)],'#a98760','#75634d',2)
 if drawer>=0:
  dx=-42*drawer;poly(im,[(781+dx,504),(1004+dx,504),(1004+dx,543),(781+dx,543)],'#c6a478','#7f6b53',2);line(im,[(866+dx,522),(906+dx,522)],'#7b715b',3)
 # Painted prop detail belongs to the desk surface.
 ellipse(im,(1055,466,1110,478),'#b79a70');rect(im,(1062,402,1100,468),'#b4d6d9','#698d9a',2,5)
 for i in range(4):line(im,[(1069+i*7,426),(1067+i*8,384-i*3)],['#6d9b7b','#bf6e5e','#d7af5d','#7b9fc4'][i],3)

def art(im,box,progress=1,bird=True,blank=False):
 x,y,w,h=box;rect(im,(x,y,x+w,y+h),'#fff8df','#bba982',1)
 if blank:return
 path=[(x+w*.42,y+h*.84),(x+w*.43,y+h*.34),(x+w*.26,y+h*.16),(x+w*.43,y+h*.36),(x+w*.66,y+h*.18),(x+w*.43,y+h*.43),(x+w*.73,y+h*.53)]
 n=(len(path)-1)*max(0,min(1,progress));k=int(n)
 if k:line(im,path[:k+1],'#786d54',2)
 if k<len(path)-1:line(im,[path[k],mix(path[k],path[k+1],n-k)],'#786d54',2)
 if progress>.45:
  for a,b in [(.25,.18),(.58,.13),(.63,.46)]:ellipse(im,(x+w*a,y+h*b,x+w*(a+.17),y+h*(b+.24)),'#84ac88',None)
 if bird and progress>.78:
  ellipse(im,(x+w*.76,y+h*.63,x+w*.91,y+h*.82),'#ccb389','#7f6e59',1);ellipse(im,(x+w*.845,y+h*.66,x+w*.865,y+h*.69),INK);poly(im,[(x+w*.91,y+h*.69),(x+w*.96,y+h*.72),(x+w*.91,y+h*.74)],'#d5a14c',None)

def board(im,center=(680,354),angle=0,progress=1,blank=False):
 # Perspective is front-facing; grips are on its left/right physical edges.
 x,y=center;rect(im,(x-90,y-58,x+90,y+64),'#587d88',INK,2,3);art(im,(x-82,y-48,164,102),progress,blank=blank)
 for i in range(6):ellipse(im,(x-82+i*29,y-62,x-76+i*29,y-55),'#e1d6b8',INK,1)

def sketch(im,closed=0,slide=0,progress=1,blank=False):
 x=750+70*slide;y=446+57*slide
 poly(im,[(x-36,y),(x+122,y),(x+146,y+30),(x-18,y+33)],'#f0e2c1','#917854',2)
 fy=352+121*closed+57*slide
 poly(im,[(x-36,y),(x+122,y),(x+146,fy),(x-45+27*closed,fy)],'#78a9b2','#426e7f',3)
 if closed<.65:art(im,(x-24,fy+6,125,max(8,78*(1-closed))),progress,blank=blank)
 if slide>.05:
  # The real apron and drawer face occlude the descending book.
  poly(im,[(658,489),(1155,489),(1150,515),(663,515)],'#b78e60','#81664b',2)
  if slide>.94:
   poly(im,[(781,504),(1004,504),(1004,543),(781,543)],'#c6a478','#7f6b53',2);line(im,[(810,522),(850,522)],'#7b715b',3)
 return np.array([x+45,fy+2])

def hold(im,a,progress=1):
 center=np.array([a['hip'][0]+60,353.]);a['wr']['left']=center+[-86,43];a['wr']['right']=center+[86,43]
 return actor(im,a,lambda z:board(z,center,progress=progress),{'board-left':{'arm':'left','point':a['wr']['left']},'board-right':{'arm':'right','point':a['wr']['right']}})

def pencil(im,grip):
 p=np.array(grip);line(im,[p+[-13,-18],p+[9,15]],'#d7ad55',5);line(im,[p+[9,15],p+[12,20]],INK,2)

def drawing(im,t,mode='tree',blank=False):
 table(im);a=pose(650,10,28,'normal',5);q=phase(t,.2,2.7)
 # Pen nib follows the actually revealed diagonal branch, rather than waving.
 path=[np.array([768.,424.]),np.array([774.,393.]),np.array([754.,371.]),np.array([779.,399.]),np.array([807.,379.])]
 v=q*(len(path)-1);i=min(len(path)-2,int(v));tip=mix(path[i],path[i+1],v-i);grip=tip-[12,20]
 a['wr']['right']=grip;a['wr']['left']=[615,425]
 def props(z):
  sketch(z,progress=q if mode=='tree' else 1,blank=blank and q<.2);pencil(z,grip)
 row=actor(im,a,props,{'pencil':{'arm':'right','point':grip}})
 return row,{'kind':'draw','pen_tip':tip.tolist(),'progress':q}

def phone(im,t,mode='delete'):
 # Native-resolution physical close view with connected cropped stick arms.
 rect(im,(0,0,1280,720),'#d9bb8d')
 for yy in range(35,720,120):line(im,[(0,yy),(1280,yy+60)],'#c6a779',1)
 poly(im,[(0,565),(184,514),(285,649),(74,720),(0,720)],'#69b6e0',INK,3);poly(im,[(1280,575),(1107,513),(1008,654),(1215,720),(1280,720)],'#69b6e0',INK,3)
 line(im,[(185,581),(330,544),(452,480)],INK,10);line(im,[(1100,585),(964,540),(827,480)],INK,10)
 rect(im,(438,57,842,650),'#344f67',INK,4,32);rect(im,(454,78,826,628),'#f6f2e5',None,1,17);rect(im,(455,98,825,155),'#c9e1e7');txt(im,(484,111),'Sam',25,bold=True)
 delete=phase(t,3.05,3.65)
 if mode in ['delete','send','photo'] and not (mode=='delete' and delete>.98):art(im,(555,192,220,155))
 rect(im,(470,390,810,459),'#fffdf2','#9bb3c0',1,13)
 if mode=='delete':
  n=round(len('I made this.')*phase(t,.2,1.7));n=round(len('I made this.')*(1-delete)) if t>3.05 else n;txt(im,(487,410),'I made this.'[:n],26)
 elif mode=='send':
  n=round(42*phase(t,.3,2.3));text='Want to draw something terrible together?'[:n]
  txt(im,(485,399),text[:23],18);txt(im,(485,426),text[23:],18)
  if t>3.0:
   rect(im,(470,390,810,459),'#d4e7d5',None,1,13);txt(im,(485,405),'Invitation sent',24)
 else:txt(im,(488,412),'' if mode=='empty' else 'Photo ready',24)
 rect(im,(455,478,825,628),'#d9e3e6')
 for r,row in enumerate(['QWERTYUIOP','ASDFGHJKL','ZXCVBNM']):
  for j,c in enumerate(row):
   x=477+r*13+j*32;rect(im,(x,493+r*34,x+27,521+r*34),'#f8f6eb','#b5c7ca',1,4);txt(im,(x+7,497+r*34),c,14)
 rect(im,(759,561,809,590),'#eef3eb','#849eae',1,5);txt(im,(773,562),'←',24)
 for x,y in [(450,480),(830,481)]:ellipse(im,(x-12,y-22,x+12,y+22),INK)
 thumb=mix([829,488],[785,574],phase(t,2.6,3.0));thumb=mix(thumb,[829,490],phase(t,3.5,3.9))
 line(im,[(829,481),(thumb[0]+10,thumb[1]-15),thumb],INK,11)
 return {'kind':'phone','mode':mode,'sent':mode=='send' and t>3,'delete_phase':delete if mode=='delete' else None}

def laptop(im,t,mode='shop',close=0):
 table(im);yy=300+151*close
 poly(im,[(725,yy),(1000,yy),(1000,452),(725,452)],'#648caa',INK,3)
 if close<.7:
  rect(im,(737,yy+14,988,439),'#f7f3e6')
  if close<.2:
   txt(im,(754,yy+24),'Your art shop' if mode=='shop' else 'Draft project',21,bold=True)
   if mode=='shop':
    for i,s in enumerate(['Originals','Prints','Create shop']):rect(im,(751,yy+61+i*25,972,yy+81+i*25),'#d7e8df',None,1,3);txt(im,(761,yy+63+i*25),s,14)
   else:
    for i in range(3):line(im,[(752,yy+65+i*25),(958,yy+65+i*25)],'#bfd0d6',3)
 poly(im,[(716,452),(1006,452),(1034,479),(695,479)],'#a8c0cd',INK,3)
 for y in [460,469]:
  for x in range(727,998,21):rect(im,(x,y,x+14,y+4),'#e6ece9')
 if close>.9:poly(im,[(725,452),(1000,452),(1034,479),(695,479)],'#648caa',INK,3)

def imagined(im,t):
 # Fictional audience is clearly a thought visualization, never research footage.
 rect(im,(40,55,225,98),'#fff4dc','#9daeb5',1,8);txt(im,(55,65),'IMAGINED',19,'#7b7770')
 for i in range(3):
  x=865+i*90;y=300-20*math.sin(t+i);ellipse(im,(x-23,y-23,x+23,y+23),'#e5e6dc','#a1a7a2',2);poly(im,[(x-25,y+30),(x+25,y+30),(x+30,y+115),(x-30,y+115)],'#cad7d4','#a1a7a2',2)
  line(im,[(x-23,y+50),(x-43,y+75),(x-12,y+88)],'#9daaa9',4);rect(im,(x-20,y+75,x+34,y+105),'#f6e9c6','#b5a688',1)


def frame(t):
 si=max(0,bisect.bisect_right(STARTS,t)-1);s=SHOTS[si];l=t-s['start'];dur=s['end']-s['start'];action=s['action'];camera(s['camera']);im=background(s['set']).copy();rows=[];event={'shot':si,'action':action,'camera':s['camera'],'set':s['set'],'chapter':s['chapter']}
 if action in ['phone_delete','phone_empty','phone_photo','phone_send']:
  camera('insert');event.update(phone(im,l,'delete' if action=='phone_delete' else 'empty' if action=='phone_empty' else 'send' if action=='phone_send' else 'photo'))
 elif action in ['proud_hold','inspect_art','enjoy_hold']:
  table(im);a=pose(620,2*math.sin(l),0,'worried' if action=='inspect_art' else 'normal',-6 if action=='inspect_art' else 4+2*math.sin(l));rows.append(hold(im,a));event['kind']='hold_drawing'
 elif action in ['hide_book','drawer_close','reopen_drawer']:
  rev=action=='reopen_drawer';physical=dur-l if rev else l;q=phase(physical,0,dur*.42);slide=phase(physical,dur*.42,dur*.78);cl=q;sl=slide
  table(im,1-sl);a=fixed_pose(620+60*cl,20*cl,65*cl+35*sl,'worried' if not rev else 'relieved',-5);a['wr']['right']=[795+70*sl,354+121*cl+57*sl]
  rows.append(actor(im,a,lambda z:sketch(z,cl,sl),{'cover':{'arm':'right','point':a['wr']['right']}}));event.update(kind='book_contact',close=cl,slide=sl)
 elif action in ['relief','hesitate','judge_self','boundary','thoughtful']:
  table(im);sketch(im,1,1);a=pose(620,0,0,'relieved' if action in ['relief','boundary'] else 'worried',-3+2*math.sin(l*.7));a['hip'][1]+=.8*math.sin(l*2)
  if action=='judge_self':imagined(im,l)
  if action=='boundary':a['wr']['left']=a['hip']+[-104,-68]
  rows.append(actor(im,a));event['kind']='emotional_reaction'
 elif action in ['draw_tree','draw_bird','draw_free','new_page']:
  row,e=drawing(im,l,'tree' if action=='draw_tree' else 'bird',blank=action=='new_page');rows.append(row);event.update(e)
 elif action=='bird_detail':
  rect(im,(300,130,1060,620),'#fff8df','#a59670',3,7);art(im,(338,160,684,415),1);p=[980,565];line(im,[(1160,680),p],INK,9);pencil(im,np.array(p));event['kind']='potato_bird_detail'
 elif action in ['walk_in','walk_away']:
  table(im);sketch(im,1,1);a=walk(l,420 if action=='walk_in' else 620,620 if action=='walk_in' else 425,min(2.4,dur*.8));a['expr']='relieved' if action=='walk_in' else 'worried';rows.append(actor(im,a));event['kind']='stepping'
 elif action in ['friend_show','friend_kind']:
  a=pose(480,0,0,'normal',4);center=np.array([540.,353.]);a['wr']['right']=center+[86,43];a['wr']['left']=center+[-86,43];rows.append(actor(im,a,lambda z:board(z,center),{'art-left':{'arm':'left','point':a['wr']['left']},'art-right':{'arm':'right','point':a['wr']['right']}}))
  b=pose(860,-3,0,'normal',-6);b['wr']['left']=b['hip']+[-100,-77+7*math.sin(l*1.2)];rows.append(actor(im,b,who='friend'));event['kind']='friend_responds'
 elif action in ['shop','shop_close','deadline']:
  q=phase(l,.2,1.4) if action=='shop_close' else 0;laptop(im,l,close=q)
  if action=='deadline':
   for i in range(min(5,1+int(l*.8))):
    rect(im,(723+i*18,350-i*19,917+i*18,382-i*19),'#f9edca','#b89c6b',1,3);txt(im,(735+i*18,355-i*19),['Price list','Shipping','New designs','Next week','Launch day'][i],15)
  if s['camera']!='desk':
   a=pose(620,10,40,'worried',-5);a['wr']['right']=[741,405] if action!='shop_close' else [790,yy:=315+125*q];rows.append(actor(im,a));event['kind']='shop_pressure'
 elif action=='empty_room':
  table(im);sketch(im,1,1);event['kind']='nobody_in_room'
 elif action=='comments':
  camera('insert');phone(im,4,'photo');rect(im,(465,174,815,375),'#f7f3e6');
  for i,v in enumerate(['How much?','What comes next?','New drawings?']):
   rect(im,(485,189+i*56,795,235+i*56),'#d6e6e3',None,1,8);txt(im,(500,200+i*56),v,21)
  event['kind']='imagined_expectations'
 elif action=='phone_tremble':
  table(im);sketch(im,0,0);a=pose(650,7,10,'worried',-3);grip=np.array([770.+.75*math.sin(l*24),368.]);a['wr']['right']=grip
  def prop(z):rect(z,(grip[0]-22,grip[1]-36,grip[0]+22,grip[1]+15),'#355a78',INK,2,4)
  rows.append(actor(im,a,prop,{'phone':{'arm':'right','point':grip}}));event['kind']='small_tremble'
 elif action=='choice':
  a=pose(620,0,0,'normal',3);a['wr']['right']=[735,350];rows.append(actor(im,a));table(im);sketch(im,0,0)
  # Autonomy illustrated through choosing the blank page over shop paperwork.
  rect(im,(825,383,987,444),'#e8e2cf','#a99c7f',1);txt(im,(842,401),'Shop plan',19);event['kind']='choice'
 elif action=='erase':
  table(im);a=pose(650,10,28,'worried',5);q=phase(l,.3,1.5);grip=np.array([820+16*math.sin(l*8),410.]);a['wr']['right']=grip
  def prop(z):
   sketch(z,progress=1-q*.25);rect(z,(grip[0]-13,grip[1]-7,grip[0]+13,grip[1]+7),'#eac7b3','#9f8275',1,3)
  rows.append(actor(im,a,prop,{'eraser':{'arm':'right','point':grip}}));event['kind']='erase_before_wings'
 elif action=='timer':
  camera('insert');rect(im,(0,0,1280,720),'#d9bb8d');rect(im,(428,120,852,590),'#456a82',INK,3,25);rect(im,(450,145,830,565),'#f4f2e7',None,1,12);txt(im,(505,205),'JUST FOR FUN',24);txt(im,(502,290),'10:00',76,bold=True);rect(im,(535,425,745,482),'#b5d9c3','#81a3a3',2,12);txt(im,(582,438),'Start',28);line(im,[(1100,690),(870,540),(700,466)],INK,10);ellipse(im,(687,453,713,479),INK);event['kind']='set_timer'
 elif action=='invite_detail':
  camera('insert');phone(im,min(l,3.0),'send');event['kind']='invitation_draft'
 elif action=='phone_down':
  table(im);sketch(im,0,0,blank=True);q=phase(l,.2,1.2);a=pose(650,9,35,'worried',-5);grip=mix([785,350],[795,451],q);a['wr']['right']=grip
  def prop(z):
   rect(z,(grip[0]-24,grip[1]-42+36*q,grip[0]+24,grip[1]+5),'#355a78',INK,2,4)
   if q<.5:rect(z,(grip[0]-17,grip[1]-33,grip[0]+17,grip[1]-3),'#e8eece',None)
  rows.append(actor(im,a,prop,{'phone':{'arm':'right','point':grip}}));event.update(kind='phone_set_facedown',phase=q)
 elif action=='pencil_pickup':
  table(im);sketch(im,0,0,blank=True);rect(im,(771,444,819,456),'#355a78',INK,2,3);a=pose(650,8,35,'relieved',3);q=phase(l,.2,1.25);grip=mix([810,432],[778,393],q);a['wr']['right']=grip;rows.append(actor(im,a,lambda z:pencil(z,grip),{'pencil':{'arm':'right','point':grip}}));event['kind']='choose_pencil'
 elif action=='blank_payoff':
  camera('insert');rect(im,(0,0,1280,720),'#d9bb8d');rect(im,(285,92,1005,635),'#608da1',INK,3,8);rect(im,(311,116,978,607),'#fffae9','#c6b38b',1)
  # The page remains free of scorecards or judgement; first small pencil mark.
  q=phase(l,max(.1,dur-2.3),max(.2,dur-.8));grip=mix([1120,665],[811,385],phase(l,.1,.9));grip=mix(grip,[811-25*q,385-30*q],phase(l,.1,.9));line(im,[(1270,720),grip],INK,10);pencil(im,grip)
  if q>0:line(im,[(823,405),(823-25*q,405-30*q)],'#7a765e',2)
  event.update(kind='blank_page_payoff',first_mark=q)
 else:raise ValueError(action)
 return im.convert('RGB'),rows,event
