from pathlib import Path
from functools import lru_cache
import json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import rig
P=Path(__file__).resolve().parent;S=json.loads((P/'assets/speech.json').read_text()) if (P/'assets/speech.json').exists() else json.loads((P/'audio/speech.json').read_text())
U=S['utterances'];A=json.loads((P/'checks/alignment.json').read_text())['utterances'];W,H=1280,720;DURATION=20.
INK='#202936';FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def ease(t):return rig.ease(t)
def phase(t,a,b):return ease((t-a)/max(.001,b-a))
def mix(a,b,u):return rig.mix(a,b,u)
def text(g,xy,s,size=25,fill=INK,bold=False):g.text(tuple(map(round,xy)),s,font=ImageFont.truetype(BOLD if bold else FONT,size),fill=fill)
def line(g,p,fill=INK,width=6):rig.line(g,p,fill,width)
def poly(g,p,fill,outline=INK,width=3):rig.poly(g,p,fill,outline,width)
@lru_cache(maxsize=1)
def bg():return Image.open(P/'art/room.png').convert('RGBA')
def base(t):
 im=bg().copy();g=ImageDraw.Draw(im)
 # Background activity stays behind the physical performance.
 for j in range(4):
  x=51+j*39;y=115+j*30;d=math.sin(t*.7+j)*2
  g.arc((x+d,y,x+42+d,y+30),10,160,fill='#a5ab72',width=2)
 # Grounded desk with visible support and front rim.
 poly(g,[(642,448),(1040,448),(1097,484),(597,484)],'#c59464','#785b43',4)
 poly(g,[(608,484),(1087,484),(1081,499),(614,499)],'#92734f','#765c45',3)
 for x in [628,1039]:poly(g,[(x,498),(x+13,498),(x+16,617),(x+3,617)],'#80664c','#624f3f',2)
 g.ellipse((878,466,930,477),fill='#6e745c');g.rounded_rectangle((887,412,923,466),7,fill='#cfb794',outline='#786c53',width=3)
 for i in range(3):line(g,[(895+i*9,439),(891+i*8,387-i*5)],['#5b7c6c','#af7154','#d8b56b'][i],4)
 # Phone persists on the tabletop after the opening insert.
 poly(g,[(966,453),(1001,455),(1008,476),(969,474)],'#2d4549','#21353e',2)
 poly(g,[(972,456),(995,458),(1001,470),(974,469)],'#d4e0d1',None)
 return im

def tiny_drawing(im,box):
 x,y,w,h=box;g=ImageDraw.Draw(im)
 g.rectangle((x,y,x+w,y+h),fill='#d9e8dc')
 g.ellipse((x+w*.7,y+h*.12,x+w*.85,y+h*.38),fill='#f4cd7d')
 poly(g,[(x,y+h*.7),(x+w*.31,y+h*.29),(x+w*.64,y+h*.78),(x+w,y+h*.42),(x+w,y+h),(x,y+h)],'#8eaf99',None)
 poly(g,[(x,y+h*.9),(x+w*.38,y+h*.59),(x+w*.68,y+h*.9),(x+w,y+h*.73),(x+w,y+h),(x,y+h)],'#5c8979',None)
 line(g,[(x+w*.23,y+h*.48),(x+w*.23,y+h*.9)],'#786548',max(1,round(w*.02)))
 for dx,dy in [(0,0),(-.05,.1),(.05,.12)]:g.ellipse((x+w*(.15+dx),y+h*(.35+dy),x+w*(.32+dx),y+h*(.63+dy)),fill='#719168')

def artboard(im,center=(646,357),angle=0):
 tile=Image.new('RGBA',(184,130));g=ImageDraw.Draw(tile)
 g.rounded_rectangle((3,5,180,125),5,fill='#86734d',outline='#493f39',width=3)
 g.rectangle((9,10,174,119),fill='#f5e9c8');tiny_drawing(tile,(21,21,140,83))
 for i in range(6):g.ellipse((9+i*29,4,17+i*29,11),fill='#9e9e85',outline='#5c665e')
 rr,pos=rig.transformed(tile,center,[92,65],angle=angle);im.alpha_composite(rr,pos)

def papers(im):
 g=ImageDraw.Draw(im)
 for i in range(6):
  yy=444-i*2;poly(g,[(641-i,yy),(775+i,yy-2),(804+i,yy+29),(663-i,yy+30)],['#e9dec1','#f5e8c9','#d9d2b9'][i%3],'#a59a80',1)
 # A clear fore-edge occlusion surface; a bit of closed book remains visible.
 for i in range(3):line(g,[(662,443+i*7),(764,441+i*7)],'#bcb49b',1)

def table_book(im,closed=0,slide=0):
 g=ImageDraw.Draw(im);dx=-70*slide;x=692+dx;y=431
 poly(g,[(x,y),(x+149,y),(x+176,y+27),(x+22,y+30)],'#eee1bf','#75694f',3)
 for yy in [7,13,20]:line(g,[(x+9,y+yy),(x+155,y+yy)],'#c5b998',1)
 # Cover hinges about the rear horizontal edge. Projection shortens continuously.
 front_y=358+(459-358)*closed
 front_l=x-14+31*closed;front_r=x+143+32*closed
 poly(g,[(x,y),(x+149,y),(front_r,front_y),(front_l,front_y)],'#698e7a','#3c6459',4)
 if closed<.66:
  # The painting is on the open page, not on the plain closed outer cover.
  h=max(10,round((y-front_y)*.7));tiny_drawing(im,(x+13,front_y+9,115,h))
 for i in range(6):g.ellipse((x+4+i*26,y-3,x+10+i*26,y+3),fill='#dfd4b5',outline='#676f5b')
 # Foreground sheets progressively hide the moving closed sketchbook.
 papers(im)
 return np.array([x+64,front_y-4])

def pose(x=580,lean=0,head=0,expr='normal'):
 feet={'left':np.array([555.,590.]),'right':np.array([608.,590.])}
 limits=[]
 for side,spec in rig.PACKS['hero']['views']['front']['legs'].items():
  dx=feet[side][0]-(x+spec['hip'][0]*rig.S);assert abs(dx)<174
  limits.append(590-math.sqrt(174**2-dx**2))
 y=max(418.,max(limits));return {'hip':np.array([float(x),y]),'feet':feet,'angle':lean,'head':head,'expr':expr,'wr':{}}
def rest(a):
 for side in ['left','right']:a['wr'][side]=a['hip']+rig.rotate([-68 if side=='left' else 72,-6],a['angle'])
def draw_actor(im,a,prop=None,held=None):
 return rig.actor(im,a['hip'],view='front',angle=a['angle'],head_angle=a['head'],expression=a['expr'],feet=a['feet'],wrists=a['wr'],prop_draw=prop,held=held)

def opening(im,t,end):
 g=ImageDraw.Draw(im)
 # A purpose-built physical phone close-up; both forearms terminate on its bezel.
 g.rectangle((0,0,W,H),fill='#d6bc91')
 for yy in range(35,720,120):line(g,[(0,yy),(1280,yy+65)],'#c5a47c',2)
 # Lower sleeve fragments situate the hands in the established painted wardrobe.
 poly(g,[(0,565),(183,514),(283,649),(74,720),(0,720)],'#517565','#263c3d',4)
 poly(g,[(1280,575),(1107,513),(1008,654),(1215,720),(1280,720)],'#517565','#263c3d',4)
 # Arms are intentional cropped close-up anatomy, no detached hands.
 line(g,[(185,581),(330,544),(452,480)],INK,16)
 line(g,[(1100,585),(964,540),(827,480)],INK,16)
 g.rounded_rectangle((438,57,842,650),32,fill='#344950',outline=INK,width=7)
 g.rounded_rectangle((454,78,826,628),17,fill='#f3eddb')
 g.rectangle((455,98,825,155),fill='#d3dfcf');text(g,(484,111),'Sam',25,bold=True)
 g.ellipse((787,116,794,123),fill='#6c8779');g.ellipse((787,129,794,136),fill='#6c8779')
 line(g,[(574,67),(703,67)],'#182d34',5)
 # Drawing attachment is initially present, then removed with the unsent draft.
 delete=next(w['start'] for w in A[0]['words'] if w['word'].lower().strip('.,?!')=='delete')
 dp=phase(t,delete-.18,delete+.42)
 if dp<.98:
  g.rounded_rectangle((540,186,792,361),12,fill='#d6dfc4',outline='#a4b7a8',width=2)
  tiny_drawing(im,(555,201,220,141));g.ellipse((770,190,790,210),fill='#9d7562');line(g,[(776,196),(784,204)],'#fff4df',2);line(g,[(784,196),(776,204)],'#fff4df',2)
 g.rounded_rectangle((470,390,810,459),13,fill='#fff8e7',outline='#9db2a1',width=2)
 full='I made this.';typing=phase(t,.18,min(1.65,delete-.5));n=round(len(full)*typing)
 if t>delete-.18:n=round(len(full)*(1-dp))
 shown=full[:n];text(g,(487,410),shown,27)
 if int(t*3)%2==0 and n:text(g,(490+ImageDraw.Draw(im).textlength(shown,font=ImageFont.truetype(FONT,27)),407),'|',28,'#6e8a76')
 g.rectangle((455,478,825,628),fill='#d8ddcd')
 for r,row in enumerate(['Q W E R T Y U I O P','A S D F G H J K L','Z X C V B N M']):
  letters=row.split();x0=477+r*13
  for j,c in enumerate(letters):
   xx=x0+j*32;g.rounded_rectangle((xx,493+r*34,xx+27,521+r*34),4,fill='#f4f0df',outline='#afb7a6');text(g,(xx+7,yy:=497+r*34),c,14)
 g.rounded_rectangle((759,561,809,590),5,fill='#bd9d8d' if abs(t-delete)<.3 else '#f2eddb',outline='#899d8c');text(g,(773,562),'←',24)
 for x,y in [(450,480),(830,481)]:g.ellipse((x-15,y-25,x+15,y+25),fill=INK)
 thumb=mix([828,488],[785,574],phase(t,delete-.7,delete-.15));thumb=mix(thumb,[829,490],phase(t,delete+.2,delete+.65))
 line(g,[(829,481),(thumb[0]+10,thumb[1]-15),thumb],INK,17);g.ellipse((thumb[0]-11,thumb[1]-11,thumb[0]+11,thumb[1]+11),fill=INK)
 return [],{'kind':'phone_draft','text':shown,'delete_phase':dp,'draft_sent':False,'thumb':thumb.tolist()}

def frame(t):
 im=base(t);rows=[];ev={};b=[u['start'] for u in U];endfirst=b[1]-.08
 if t<endfirst:
  rows,ev=opening(im,t,endfirst);shot='draft_delete'
 elif t<b[2]-.06:
  shot='proud_drawing';l=t-endfirst;dur=b[2]-.06-endfirst;q=phase(l,.05,min(.9,dur*.5));a=pose(580,2*math.sin(l*1.5),4,'normal');rest(a)
  center=mix([638,365],[640,354],q);ang=-4+4*q
  left=center+rig.rotate([-85,39],ang);right=center+rig.rotate([86,42],ang)
  a['wr'].update(left=left,right=right);a['head']=4+4*math.sin(l*1.2)
  draw=lambda image:artboard(image,center,ang)
  rows.append(draw_actor(im,a,draw,{'drawing-left':{'arm':'left','point':left},'drawing-right':{'arm':'right','point':right}}))
  ev={'kind':'drawing_lift','center':center.tolist()}
 elif t<b[3]-.06:
  shot='hesitation';l=t-(b[2]-.06);dur=b[3]-b[2];q=phase(l,.15,max(.4,dur-.15));table_book(im,0,0);a=pose(580+28*q,2+14*q,-5,'worried');rest(a)
  a['wr']['right']=mix(a['wr']['right'],[756,356],q)
  rows.append(draw_actor(im,a));ev={'kind':'approach_book','phase':q}
 elif t<b[4]-.06:
  shot='close_hide';l=t-(b[3]-.06);dur=b[4]-b[3];q=phase(l,0,max(.1,dur*.45));slide=phase(l,dur*.48,max(dur*.49,dur-.06));a=pose(608+8*slide,16,-6,'worried');a['hip'][1]+=22*q;rest(a)
  center=np.array([756-70*slide,354+101*q]);a['wr']['right']=center
  # Draw prop before the final foreground hand, with contact anchored to cover.
  rows.append(draw_actor(im,a,lambda image:table_book(image,q,slide),{'book-cover':{'arm':'right','point':center}}));ev={'kind':'book_close_hide','close':q,'slide':slide,'book_dx':-70*slide}
 elif t<b[5]-.06:
  shot='release';l=t-(b[4]-.06);dur=b[5]-b[4];q=phase(l,.1,max(.3,dur-.15));table_book(im,1,1);a=pose(616-18*q,16-10*q,-6+6*q,'relieved');a['hip'][1]+=22*(1-q);rest(a)
  a['wr']['right']=mix([686,455],a['wr']['right'],q)
  rows.append(draw_actor(im,a));ev={'kind':'release_recover','phase':q}
 else:
  shot='relief_question';l=t-(b[5]-.06);q=phase(l,.1,1.2);table_book(im,1,1);a=pose(598-14*q,6-6*q,0,'relieved');rest(a)
  a['head']=-2+4*math.sin(min(l,3.2)*.8);a['hip'][1]+=.8*math.sin(l*2)
  rows.append(draw_actor(im,a));ev={'kind':'exhale_then_look_back','phase':q}
  # Purposeful close view: the visible face and hidden-book edge share the shot.
  im=im.crop((330,110,1040,509)).resize((1280,720),Image.Resampling.LANCZOS)
 if t>=18:
  rows,ev=opening(im,t,20);shot='empty_draft_callback'
 if shot=='close_hide':im=im.crop((400,290,1050,656)).resize((1280,720),Image.Resampling.LANCZOS)
 return im.convert('RGB'),rows,{'shot':shot,**ev}
