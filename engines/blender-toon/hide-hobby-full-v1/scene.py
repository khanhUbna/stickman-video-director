import bpy,math,json,sys,time,os
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent;FPS=24;N=480
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
ENGINE='BLENDER_WORKBENCH' if '--eevee' not in args else 'BLENDER_EEVEE_NEXT'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.render.engine=ENGINE;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.fps=FPS;s.frame_start=1;s.frame_end=N;s.render.image_settings.file_format='PNG';s.render.film_transparent=False
s.view_settings.view_transform='Standard';s.world.color=(.5,.5,.5)
if ENGINE=='BLENDER_WORKBENCH':
 sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.studiolight_rotate_z=.45;sh.color_type='TEXTURE';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.15;sh.curvature_valley_factor=.8;sh.show_object_outline=True;sh.object_outline_color=(.08,.12,.15);sh.background_type='WORLD';sh.show_specular_highlight=False;s.display.render_aa='OFF';s.display.shading.show_shadows=False;s.display.shading.show_cavity=False
else:s.eevee.taa_render_samples=12;s.world.color=(.35,.35,.35)
def V(v):return Vector(v)
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*color,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.8;return m
M={k:mat(k,v) for k,v in {'wall':(.67,.77,.76),'floor':(.75,.59,.42),'wood':(.39,.25,.17),'desk':(.64,.44,.27),'green':(.18,.38,.30),'cream':(.86,.76,.55),'skin':(.96,.89,.72),'black':(.055,.08,.10),'pants':(.17,.22,.25),'hair':(.53,.57,.56),'white':(.98,.96,.88),'blue':(.30,.49,.58),'plant':(.25,.43,.26),'pot':(.65,.35,.23),'glass':(.66,.84,.88),'gold':(.83,.61,.27),'coral':(.74,.40,.31)}.items()}
def apply(o,m):o.data.materials.append(M[m] if isinstance(m,str) else m);return o
def cube(n,loc,scale,m,bevel=.02):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);apply(o,m)
 if bevel:mod=o.modifiers.new('Rounded edges','BEVEL');mod.width=bevel;mod.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def ball(n,loc,scale,m,parent=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1,location=loc);o=bpy.context.object;o.name=n;o.scale=scale;apply(o,m)
 for f in o.data.polygons:f.use_smooth=True
 if parent:o.parent=parent
 return o
def bone(n,a,b,r,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=1);o=bpy.context.object;o.name=n;apply(o,m);link(o,V(a),V(b))
 for f in o.data.polygons:f.use_smooth=True
 return o
def link(o,a,b):
 d=b-a;o.location=(a+b)/2;o.scale.z=d.length;o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
def curve(n,pts,r,m,parent=None):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 for x,p in zip(sp.points,pts):x.co=(*p,1)
 o=bpy.data.objects.new(n,c);s.collection.objects.link(o);apply(o,m)
 if parent:o.parent=parent
 return o
def updatecurve(o,pts):
 for a,b in zip(o.data.splines[0].points,pts):a.co=(*b,1)
def empty(n):o=bpy.data.objects.new(n,None);s.collection.objects.link(o);return o
# Room with several depth planes; no backdrop photograph.
cube('Floor',(0,0,-.09),(7,7,.18),'floor');cube('Backwall left',(-1.19,2.65,1.6),(4.62,.12,3.4),'wall');cube('Backwall right',(2.97,2.65,1.6),(1.12,.12,3.4),'wall');cube('Above door',(1.75,2.65,2.93),(1.26,.12,.8),'wall');cube('Left wall',(-3.5,0,1.6),(.12,5.4,3.4),'wall')
for x in [-3,-2,-1,0,1,2,3]:cube('Floor board seam',(x,0,.005),(.012,6.6,.008),'wood',0)
# Window on left, bright pastel sky and framing.
cube('Window sky',(-3.41,.25,1.9),(.035,1.65,1.5),'glass');cube('Window vertical frame',(-3.37,.25,1.9),(.065,.065,1.65),'white');cube('Window horizontal frame',(-3.37,.25,1.9),(.065,1.72,.065),'white')
for yy in [-.62,1.12]:cube('Window side trim',(-3.37,yy,1.9),(.07,.07,1.65),'wood')
# Door clear of desk, hinge pivots outward.
for x in [1.12,2.38]:cube('Door frame',(x,2.52,1.15),(.09,.16,2.35),'wood')
cube('Door header',(1.75,2.52,2.33),(1.36,.16,.12),'wood');cube('Hall opening',(1.75,3.15,1.14),(1.2,.04,2.25),'blue',0)
door=empty('Door hinge');door.location=(1.16,2.43,0);leaf=cube('Door panel',(.58,0,1.14),(1.16,.075,2.28),'cream');leaf.parent=door;knob=ball('Brass door knob',(1.02,-.075,1.15),(.045,.04,.045),'gold',door)
# Books and small plant: restrained set dressing.
cube('Shelf',(-1.55,2.38,1.36),(1.50,.4,.07),'wood')
for i in range(7):cube('Book',(-2.17+i*.17,2.36,1.58),(.13,.25,.36),['green','cream','coral','blue'][i%4],.01)
cube('Wall picture frame',(-1.55,2.52,2.12),(.8,.08,.65),'wood');cube('Wall picture paper',(-1.55,2.465,2.12),(.69,.03,.54),'white');ball('Picture sun',(-1.66,2.44,2.21),(.12,.025,.12),'gold')
bone('Plant stem',(-2.55,.7,.30),(-2.55,.7,1.0),.018,'plant');cube('Plant pot',(-2.55,.7,.20),(.38,.38,.38),'pot',.08)
for i in range(7):
 a=i*2.1;z=.5+i*.075;ball('Leaf',(-2.55+math.cos(a)*.17,.7+math.sin(a)*.15,z),(.17,.10,.06),'plant')
# Desk and chair support seated actor.
cube('Desktop',(0,-.68,.94),(1.8,1.0,.085),'desk',.04)
for x in [-.75,.75]:
 for y in [-1.02,-.3]:cube('Desk leg',(x,y,.45),(.075,.075,.9),'wood')
cube('Chair cushion',(0,.18,.62),(.64,.61,.11),'blue',.07);cube('Chair back',(0,.48,1.01),(.65,.11,.7),'blue',.06)
for x in [-.25,.25]:
 for y in [-.03,.40]:cube('Chair leg',(x,y,.29),(.05,.05,.58),'wood')
# Tablet screen is real UV textured geometry, visible in insert camera.
cube('Tablet black housing',(.05,-.73,1.005),(.86,.60,.045),'black',.04)
images=[];materials=[]
for i in range(4):
 im=bpy.data.images.load(str(P/f'assets/drawing-{i}.png'));images.append(im);m=mat('Drawing stage '+str(i),(1,1,1));nt=m.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=im;nt.nodes.active=tex;nt.links.new(tex.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color']);materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=1,location=(.05,-.73,1.032));screen=bpy.context.object;screen.name='Drawing screen';screen.scale=(.79,.55,1);apply(screen,materials[0])
# Mug and pen cup at far side of desk.
ball('Ceramic mug',(-.66,-.58,1.11),(.10,.10,.13),'coral');curve('Mug handle',[(-.75,-.58,1.18),(-.82,-.58,1.19),(-.84,-.58,1.07),(-.75,-.58,1.05)],.018,'coral')
# Hero head: stylized original face, no portrait or celebrity likeness.
head=empty('Head');face=ball('Face',(0,0,0),(.335,.29,.345),'skin',head)
for i,(x,y,z,sc) in enumerate([(-.23,.04,.22,(.16,.24,.13)),(-.10,.03,.32,(.20,.24,.10)),(.10,.035,.32,(.20,.23,.10)),(.25,.04,.20,(.10,.22,.16))]):ball('Gray hair',(x,y,z),sc,'hair',head)
for x in [-.335,.335]:ball('Ear',(x,.015,-.015),(.045,.06,.075),'skin',head)
eyes=[];pupils=[];brows=[]
for x in [-.12,.12]:
 eyes.append(ball('Eye white',(x,-.274,.035),(.072,.023,.086),'white',head));pupils.append(ball('Pupil',(x,-.298,.028),(.025,.012,.038),'black',head));brows.append(curve('Eyebrow',[(x-.065,-.283,.153),(x,-.305,.18),(x+.065,-.283,.153)],.012,'black',head))
nose=ball('Nose',(0,-.294,-.042),(.035,.045,.035),'skin',head);mouth=curve('Mouth',[(-.08,-.272,-.132),(-.04,-.292,-.16),(0,-.30,-.17),(.04,-.292,-.16),(.08,-.272,-.132)],.010,'black',head)
torso=ball('Green waistcoat',(0,0,1.16),(.24,.17,.37),'green');shirt=ball('Cream shirt bib',(0,-.158,1.27),(.105,.023,.25),'cream')
for x in [-.07,.07]:
 o=cube('Shirt collar',(x,-.18,1.47),(.11,.035,.15),'cream',.012);o.rotation_euler.y=(-1 if x<0 else 1)*.3
for z in [1.07,1.18,1.29]:ball('Vest button',(0,-.185,z),(.015,.015,.015),'gold')
# Individual fixed-length arm segments. Joint spheres keep elbow connections closed.
arms=[[bone('Upper sleeve',(0,0,0),(0,0,1),.055,'cream'),bone('Forearm',(0,0,0),(0,0,1),.038,'skin')] for _ in range(2)];elbows=[ball('Elbow',(0,0,0),(.048,.048,.048),'skin') for _ in range(2)];hands=[ball('Hand',(0,0,0),(.047,.04,.055),'skin') for _ in range(2)]
legs=[[bone('Trouser thigh',(0,0,0),(0,0,1),.060,'pants'),bone('Trouser shin',(0,0,0),(0,0,1),.044,'pants')] for _ in range(2)]
feet=[ball('Shoe',(x,-.43,.07),(.075,.16,.065),'black') for x in [-.14,.14]]
stylus=bone('Held stylus',(0,0,0),(0,0,1),.012,'black')
# Supporting person emerges in doorway and takes two short steps.
visitor=empty('Visitor root');ball('Visitor body',(0,0,1.13),(.20,.16,.32),'blue',visitor);ball('Visitor head',(0,0,1.72),(.26,.24,.28),'skin',visitor);ball('Visitor hair',(0,.035,1.9),(.26,.23,.12),'wood',visitor)
for x in [-.09,.09]:ball('Visitor eye',(x,-.23,1.75),(.020,.012,.026),'black',visitor)
varms=[];vlegs=[]
for sign in [-1,1]:
 a=bone('Visitor arm',(sign*.18,0,1.32),(sign*.24,-.02,.94),.030,'black');a.parent=visitor;varms.append(a)
 pair=[]
 for _ in range(2):o=bone('Visitor leg',(0,0,0),(0,0,1),.027,'black');o.parent=visitor;pair.append(o)
 vlegs.append(pair)
vshoes=[]
for x in [-.12,.12]:vshoes.append(ball('Visitor shoe',(x,0,.045),(.055,.10,.045),'black',visitor))
vhands=[]
for sign in [-1,1]:vhands.append(ball('Visitor hand',(sign*.24,-.02,.94),(.04,.04,.045),'skin',visitor))
# Light rigs used by Eevee alternative; workbench uses local studio light.
for loc,power,size in [((0,-3,5),550,5),((-3,-1,3),450,3),((2,2,4),350,3)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(V((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.lens=45
cloth=[(o,o.location.copy()) for o in bpy.data.objects if o.name.startswith(('Cream shirt bib','Shirt collar','Vest button'))]
reach_errors=[];poses=[]
def ease(u):u=max(0,min(1,u));return u*u*(3-2*u)
def mixv(a,b,u):return V(a).lerp(V(b),ease(u))
def ik(a,b,L1,L2,pole):
 dlt=b-a;D=dlt.length
 if D>L1+L2+.001:reach_errors.append([D,L1+L2])
 D=max(.0001,min(D,L1+L2-.00001));dr=dlt.normalized();q=(L1*L1-L2*L2+D*D)/(2*D);h=math.sqrt(max(0,L1*L1-q*q));po=V(pole);po-=dr*po.dot(dr);po.normalize();return a+dr*q+po*h
speech=json.loads((P/'assets/pilot-timings.json').read_text());u=speech['utterances'];doorstart=u[1]['start']+.1;hide=doorstart+1.6
# All animation is deterministic; no sprite sliding or camera-only activity.
def pose(t):
 reach_errors.clear();startle=ease((t-doorstart)/.32);hideu=ease((t-hide)/.35);calm=ease((t-13)/3);shrug=ease((t-8.4)/.45)*(1-ease((t-9.7)/.65));lean=(.055*math.sin(t*1.5) if t<doorstart else -.045*startle);hip=V((0,.15,.83));shz=1.43+lean+.045*shrug
 torso.location=(0,0,1.16+lean);torso.rotation_euler.x=-.09 if t<doorstart else -.18*startle
 for o,loc in cloth:o.location=loc+V((0,0,lean))
 head.location=(0,.075,1.85+lean+.015*math.sin(t*1.2));head.rotation_euler.x=.16*(1-startle)-.04*startle;head.rotation_euler.z=2.35*startle-.12*calm-.28*ease((t-13.4)/.5)*(1-ease((t-14.3)/.5))
 blink=any(a<t<a+.12 for a in [2.25,6.7,10.2,15.4,18.7]);worry=startle*(1-.35*calm)
 for i,x in enumerate([-.12,.12]):
  eyes[i].scale.z=.008 if blink else .086+.012*worry;pupils[i].scale.z=.004 if blink else .038;pupils[i].location.x=x-.018*worry;pupils[i].location.z=.028+.012*worry
  browz=.175+.025*worry;updatecurve(brows[i],[(x-.065,-.283,browz-.02*(1 if i==0 else -1)*worry),(x,-.305,browz+.01),(x+.065,-.283,browz+.02*(1 if i==0 else -1)*worry)])
 updatecurve(mouth,[(-.08,-.272,-.132),(-.04,-.292,-.16+.045*worry),(0,-.30,-.17+.07*worry),(.04,-.292,-.16+.045*worry),(.08,-.272,-.132)])
 # Tablet pen tip traces actual screen; rush to close button, then lifts and holds still.
 tip=V((.08+.08*math.sin(t*2.6),-.64+.04*math.cos(t*2.0),1.040))
 if t>hide:tip=mixv(tip,(.405,-.49,1.040),(t-hide)/.35)
 if t>hide+.45:tip=mixv((.405,-.49,1.040),(.28,-.40,1.25),(t-hide-.45)/.45)
 right=tip+V((.015,.02,.14));left=V((-.35,-.53,1.055))
 if t>hide:left=mixv(left,(-.33,-.27,1.13),(t-hide)/.7)
 left=left.lerp(V((-.40,-.40,1.38)),shrug)
 if t>11:left=mixv(left,(-.35,-.53,1.055),(t-11)/1.3)
 if t>16:
  tip=mixv(tip,(.26,-.49,1.06),(t-16)/1.8);right=tip+V((.015,.02,.14))
 points=[]
 for i,(sign,wrist) in enumerate([(-1,left),(1,right)]):
  shoulder=V((sign*.23,.07,shz));elbow=ik(shoulder,wrist,.42,.42,(sign,-.2,-.3));link(arms[i][0],shoulder,elbow);link(arms[i][1],elbow,wrist);elbows[i].location=elbow;hands[i].location=wrist;points.append(dict(shoulder=list(shoulder),elbow=list(elbow),wrist=list(wrist)))
 link(stylus,tip,right+V((0,0,.05)))
 for i,x in enumerate([-.14,.14]):
  h=hip+V((x,0,0));ankle=V((x,-.4,.11));knee=ik(h,ankle,.48,.48,(0,-1,0));link(legs[i][0],h,knee);link(legs[i][1],knee,ankle)
 stage=0 if t<.7 else 1 if t<1.7 else 2 if t<hide+.3 else 3;screen.data.materials[0]=materials[stage]
 door.rotation_euler.z=.98*ease((t-doorstart)/1.1)
 vis=ease((t-doorstart-.4)/1.4);visitor.location=(1.77,2.72-.60*vis,0);vfeet=[]
 for i,sign in enumerate([-1,1]):
  x=sign*.12;st=doorstart+(.45 if i==0 else 1.0);end=st+.45;u=max(0,min(1,(t-st)/.45));initial=2.70 if i==0 else 2.74;dest=2.08 if i==0 else 2.15
  gy=initial+(dest-initial)*ease(u);fz=.08+.10*math.sin(math.pi*u);localy=gy-visitor.location.y
  h=V((x,0,.90));ank=V((x,localy,fz));kne=ik(h,ank,.51,.51,(0,-1,0));link(vlegs[i][0],h,kne);link(vlegs[i][1],kne,ank);vshoes[i].location=(x,localy-.035,fz-.035);vfeet.append(dict(position=[x+1.77,gy,fz],planted=t<=st or t>=end))
 gesture=ease((t-7.7)/.6)*(1-ease((t-10.5)/.8))
 for i,sign in enumerate([-1,1]):
  a=V((sign*.18,0,1.32));direction=V((sign*.06,-.02,-.38)).lerp(V((sign*.22,-.28,-.10)),gesture if i==0 else 0).normalized()*math.sqrt(.06**2+.02**2+.38**2);b=a+direction;link(varms[i],a,b);vhands[i].location=b
 # Story cuts, not zoom in place. Art insert -> whole action -> reaction with observer -> close expression.
 if t<3.0:cam.location=(1.18,-2.6,3.35);target=(0,-.48,1.17);cam.data.ortho_scale=2.95
 elif t<8.3:cam.location=(3.75,-5.7,3.1);target=(.35,.40,1.30);cam.data.ortho_scale=4.8
 elif t<12.5:cam.location=(3.0,1.1,2.4);target=(.50,.7,1.42);cam.data.ortho_scale=3.95
 else:cam.location=(3.1,1.4,2.5);target=(0,.12,1.58);cam.data.ortho_scale=2.8
 cam.rotation_euler=(V(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 return dict(t=t,reach_errors=list(reach_errors),arms=points,pen_tip=list(tip),screen_stage=stage,door=door.rotation_euler.z,visitor_feet=vfeet)

# Full-film extension. Scene-specific acting rather than repeating the pilot.
room=list(bpy.data.objects);env=[o for o in room if o.name.startswith(('Floor','Backwall','Above door','Left wall','Window','Shelf','Book','Wall picture','Picture sun','Plant','Leaf','Hall opening','Door'))]
deskobjs=[o for o in room if o.name.startswith(('Desktop','Desk leg','Ceramic mug','Mug handle'))]
chairobjs=[o for o in room if o.name.startswith('Chair')]
visitorobjs=[visitor]+list(visitor.children_recursive)
tabletobjs=[o for o in room if o.name.startswith(('Tablet black','Drawing screen'))];tabletbase={o.name:o.location.copy() for o in tabletobjs}
heroobjs=[o for o in room if o not in env+deskobjs+chairobjs+visitorobjs+tabletobjs and o.type not in ['CAMERA','LIGHT']]
# Richer palette and silhouette-readable faces.
for key,col in {'wall':(.32,.70,.73),'floor':(.91,.68,.37),'green':(.08,.52,.34),'cream':(1,.84,.48),'skin':(1,.93,.77),'blue':(.20,.57,.83),'coral':(.94,.35,.27),'plant':(.16,.65,.30),'gold':(1,.70,.16)}.items():
 M[key].diffuse_color=(*col,1)
for e in eyes:e.scale*=1.08
extra=[]
def remember(fn,*a,**k):o=fn(*a,**k);extra.append(o);return o
# Alternate environments are authored geometry, not painted background replacements.
bus=[]
for x in [-2.0,2.0]:
 o=cube('Bus side',(x,.5,1.25),(.12,4.5,2.5),'blue');bus.append(o)
 for y in [-.8,.65,2.1]:bus.append(cube('Bus glass',(x-.07 if x>0 else x+.07,y,1.9),(.025,1.2,.85),'glass'))
bus.append(cube('Bus seat',(0,.30,.715),(1.2,.45,.13),'coral'));bus.append(cube('Bus seatback',(0,.62,1.13),(1.2,.13,1.0),'coral'));bus.append(cube('Lap drawing board',(0,-.38,.93),(.9,.62,.11),'cream'));bus.append(cube('Bus floor',(0,.2,-.06),(4,5,.12),'pants'))
for x in [-1.65,1.65]:bus.append(bone('Bus pole',(x,0,0),(x,0,2.8),.025,'gold'))
cafe=[cube('Cafe floor',(0,0,-.06),(8,8,.12),'floor')]
for x in [-2.5,2.5]:
 cafe.append(cube('Cafe booth',(x,1.2,.55),(1,.75,1.1),'coral'));cafe.append(cube('Cafe booth back',(x,1.5,1.1),(1,.15,1.5),'blue'))
cafe.append(cube('Cafe backdrop',(0,2.5,1.7),(7,.1,3.4),'cream'))
for x in [-2,-.9,.2,1.3,2.4]:cafe.append(cube('Cafe striped panel',(x,2.42,1.6),(.55,.025,2.8),'coral'))
kitchen=[]
kitchen.append(cube('Kitchen floor',(0,0,-.06),(8,8,.12),'cream'));kitchen.append(cube('Kitchen wall',(0,2.5,1.5),(8,.1,3),'blue'))
for x in [-2,-1,0,1,2]:kitchen.append(cube('Kitchen cabinet',(x,2,1.0),(.92,.8,1.8),'green'));kitchen.append(cube('Cabinet handle',(x+.28,1.57,1.0),(.05,.08,.25),'gold'))
kitchen.append(cube('Kitchen counter',(0,2,1.94),(5.8,1.0,.12),'cream'))
# A whimsical dragon is a story visualization, not a stock clip.
dragon=[]
def db(n,loc,scale,m):o=ball(n,loc,scale,m);dragon.append(o);return o
rootd=empty('Dragon imagination');dragon.append(rootd)
db('Dragon body',(0,0,.9),(.43,.30,.55),'green');db('Dragon head',(0,-.04,1.57),(.37,.31,.36),'green');db('Dragon muzzle',(0,-.30,1.45),(.30,.21,.17),'cream')
for x in [-.15,.15]:db('Dragon eye',(x,-.30,1.68),(.075,.04,.09),'white');db('Dragon pupil',(x,-.34,1.68),(.025,.015,.04),'black')
for x in [-.3,.3]:db('Dragon wing',(x,.1,1.15),(.31,.065,.35),'coral')
dshoes=[]
for x in [-.28,.28]:
 db('Dragon leg',(x,0,.42),(.12,.13,.28),'green');o=db('Dragon slipper',(x,-.1,.16),(.22,.32,.14),'blue');dshoes.append(o)
tail=curve('Dragon tail',[(0,.1,.65),(.4,.5,.45),(.85,.7,.65)],.09,'green');dragon.append(tail)
for o in dragon:
 if o!=rootd:o.parent=rootd
# Art for every narrative state: hand, portrait, money pressure, potato cat, dragon with/without slippers.
for name in ['portrait','dragon-fun','dragon-sale','cat','color','notes']:
 im=bpy.data.images.load(str(P/f'assets/{name}.png'));m=mat(name,(1,1,1));nt=m.node_tree;tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;nt.nodes.active=tx;nt.links.new(tx.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color']);materials.append(m)
s.render.engine='BLENDER_WORKBENCH';s.display.render_aa='OFF';s.display.shading.show_shadows=False;s.display.shading.show_cavity=False;s.render.resolution_x=1280;s.render.resolution_y=720
speech=json.loads((P/'assets/speech.json').read_text());chap=speech['utterances'];duration=speech['duration'];FPS=12;s.render.fps=FPS;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97;N=math.ceil(duration*FPS);s.frame_end=N
allposes=[]
def show(obs,yes):
 for o in obs:o.hide_render=not yes

def fullpose(t):
 reach_errors.clear();j=max(i for i,r in enumerate(chap) if t>=r['start']) if t>=chap[0]['start'] else 0;r=chap[j];q=max(0,min(1,(t-r['start'])/max(.1,r['end']-r['start'])));local=t-r['start']
 mode='bus' if j==8 and q<.42 else 'cafe' if j in [7,15,16,17] else 'kitchen' if j==16 and .28<q<(2/3) else 'home'
 if j==16 and .28<q<(2/3):mode='kitchen'
 for group,on in [(env,mode=='home'),(deskobjs,mode in ['home','cafe']),(chairobjs,mode in ['home','cafe']),(bus,mode=='bus'),(cafe,mode=='cafe'),(kitchen,mode=='kitchen'),(dragon,mode=='kitchen'),(heroobjs,mode!='kitchen'),(tabletobjs,mode!='kitchen')]:show(group,on)
 talk=j in [0,2,3,7,11,15,16,17,19];show(visitorobjs,talk and mode!='kitchen' and (j not in [0,19] or q>=(.16 if j==0 else .25)))
 # Open/close and final pause are tied to each paragraph's actual audio interval.
 door.rotation_euler.z=.95 if talk and j!=19 else .95*ease((q-.25)/.15) if j==19 else .95*ease((q-.12)/.18) if j==0 else 0
 excited=j in [0,1,5,12,15,16,18,19];worried=j in [2,3,4,6,9,13,14];worry=(.9 if worried else .08);smile=.8 if excited else .25
 if j==0:worry=.95*ease((q-.38)/.12);smile=1-worry
 if j==19:worry=.65*ease((q-.23)/.1)*(1-ease((q-.52)/.13));smile=1-worry
 lean=.018*math.sin(t*1.6)+(-.035*worry);torso.location=(0,0,1.16+lean);torso.rotation_euler.x=-.07-.10*worry
 for o,loc in cloth:o.location=loc+V((0,0,lean))
 head.location=(0,.075,1.85+lean+.010*math.sin(t*1.2));look=2.25 if talk and (q>.25) else .13*math.sin(t*.6);look=2.3*ease((q-.35)/.1) if j==0 else look
 head.rotation_euler=(.13 if (not talk or (j==0 and q<.35)) else -.02,0,look)
 blink=(t%4.1)<.13
 for k,x in enumerate([-.12,.12]):
  eyes[k].location.y=-.312;eyes[k].scale.z=.009 if blink else .090+.018*worry;pupils[k].scale.z=.004 if blink else .043;pupils[k].location=(x-.012*worry,-.340,.028+.015*worry)
  updatecurve(brows[k],[(x-.07,-.283,.17+.045*worry),(x,-.305,.18+.025*worry),(x+.07,-.283,.17-.025*worry)])
 updatecurve(mouth,[(-.095,-.272,-.13),(-.045,-.292,-.14-.045*smile+.035*worry),(0,-.30,-.145-.06*smile+.045*worry),(.045,-.292,-.14-.045*smile+.035*worry),(.095,-.272,-.13)])
 # Paragraph-specific acting: draw, scrub/erase, conceal, hesitate, explain and return.
 lift=0;cover=0;gesture=0
 if j in [2,3,6]:gesture=math.sin(math.pi*q)**2
 if j in [7,15,16,17]:gesture=.7*(.5+.5*math.sin(local*1.4))
 if j in [13,14]:lift=.8*ease((q-.2)/.2)
 if j==0:cover=ease((q-.4)/.08)
 if j==19:cover=.5*ease((q-.25)/.12)*(1-ease((q-.5)/.12))
 dx=.08+.10*math.sin(local*(1.9 if j in [1,4,9] else 1.1));dy=-.64+.04*math.cos(local*1.7);tip=V((dx,dy,1.04+.16*lift))
 tip=tip.lerp(V((.40,-.49,1.05)),cover);tip+=V((0,.35,0)) if mode=='bus' else V((0,0,0))
 right=tip+V((.015,.02,.14));left=V((-.35,-.53,1.055));left=left.lerp(V((-.40,-.34,1.35)),gesture)
 if mode=='bus':left.y+=.3
 posearms=[]
 for k,(sign,wrist) in enumerate([(-1,left),(1,right)]):
  a=V((sign*.23,.07,1.43+lean));e=ik(a,wrist,.42,.42,(sign,-.2,-.3));link(arms[k][0],a,e);link(arms[k][1],e,wrist);elbows[k].location=e;hands[k].location=wrist;posearms.append([list(a),list(e),list(wrist)])
 link(stylus,tip,right+V((0,0,.05)))
 for k,x in enumerate([-.14,.14]):
  h=V((x,.15,.83));ank=V((x,-.4,.11));kne=ik(h,ank,.50 if mode=='bus' else .48,.72 if mode=='bus' else .48,(0,-1,0));link(legs[k][0],h,kne);link(legs[k][1],kne,ank)
 stage=2
 if j==0:stage=1 if q<.15 else 2 if q<.47 else 3
 elif j in [1,2,3,4,19]:stage=2
 elif j in [5,6]:stage=4
 elif j in [7,8,16,18]:stage=5
 elif j in [9,10,11]:stage=6
 elif j==12:stage=7 if q<.55 else 8
 elif j in [13,14]:stage=5 if q<.35 else 3
 for o in tabletobjs:o.location=tabletbase[o.name]+V((0,.35 if mode=='bus' else 0,0))
 screen.data.materials[0]=materials[stage]
 visitor.location=(1.15,.95,0) if mode=='cafe' else (1.77,2.15,0)
 if j==0:visitor.location=(1.77,2.72-.60*ease((q-.16)/.18),0)
 for k,sign in enumerate([-1,1]):
  a=V((sign*.18,0,1.32));g=.55*(.5+.5*math.sin(local*1.1)) if talk else 0;d=V((sign*.06,-.02,-.38)).lerp(V((sign*.22,-.28,-.10)),g).normalized()*.385;b=a+d;link(varms[k],a,b);vhands[k].location=b
  h=V((sign*.12,0,.9));an=V((sign*.12,-.08,.08))
  if j==0:
   u=ease((q-(.16 if k==0 else .25))/.06);gy=(2.70 if k==0 else 2.74)-(.55 if k==0 else .54)*u;an=V((sign*.12,gy-visitor.location.y,.08+.10*math.sin(math.pi*u)))
  kn=ik(h,an,.51,.51,(0,-1,0));link(vlegs[k][0],h,kn);link(vlegs[k][1],kn,an);vshoes[k].location=(sign*.12,an.y-.035,an.z-.035)
 rootd.location=(.25*math.sin(local*.7),0,.035*math.sin(local*3));rootd.rotation_euler.z=.12*math.sin(local*.8)
 for k,o in enumerate(dshoes):o.location.y=-.1+.09*math.sin(local*3+k*math.pi)
 # Three different purposeful shots per paragraph; no speed alteration or recycled pilot footage.
 shot=min(2,int(q*3))
 if mode=='kitchen':cam.location=(3,-5,2.8);target=(0,0,1.1);scale=4.7
 elif mode=='bus':cam.location=(3,-3.6,2.5);target=(0,0,1.2);scale=3.8
 elif shot==0:cam.location=(3.7,-5.7,3.1);target=(.35,.4,1.3);scale=4.7
 elif shot==1 and talk:cam.location=(3.1,1.4,2.5);target=(0,.12,1.58);scale=2.8
 elif shot==1:cam.location=(1.18,-2.6,3.35);target=(0,-.48,1.17);scale=2.6
 elif talk:cam.location=(3,1.1,2.4);target=(.5,.7,1.42);scale=3.8
 else:cam.location=(1.9,-3.3,2.5);target=(0,0,1.62);scale=2.65
 cam.location=cam.location;cam.data.ortho_scale=scale;cam.rotation_euler=(V(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 return dict(t=t,paragraph=j,mode=mode,shot=shot,reach_errors=list(reach_errors),arms=posearms,screen_stage=stage)
def handler(scene):fullpose((scene.frame_current-1)/FPS)
bpy.app.handlers.frame_change_pre.clear();bpy.app.handlers.frame_change_pre.append(handler)
if '--benchmark' in args:
 for t in [1,chap[8]['start']+3,chap[16]['start']+5]:
  s.frame_set(int(t*FPS)+1);s.render.filepath=str(P/f'reports/benchmark-{int(t)}.png');z=time.time();bpy.ops.render.render(write_still=True);print('BENCHMARK',time.time()-z,flush=True)
else:
 worker=int(os.environ.get('HOBBY_WORKER','0'));workers=int(os.environ.get('HOBBY_WORKERS','1'))
 for i in range(N) if worker==0 else []:
  state=fullpose(i/FPS)
  if state['reach_errors']:raise RuntimeError(str(state))
  allposes.append(state)
 if worker==0:
  (P/'reports/poses.json').write_text(json.dumps(allposes));bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(P/'scene.blend'))
 for f in range(worker+1,N+1,workers):
  repair=os.environ.get('HOBBY_REPAIR')=='1'
  if repair:
   t=(f-1)/FPS
   if not(t<=chap[0]['end']+.5 or chap[8]['start']<=t<=chap[8]['end']+.5 or chap[16]['start']<=t<=chap[16]['end']+.5 or t>=chap[-1]['start']):continue
  elif (P/f'frames/{f:05d}.jpg').exists():continue
  s.frame_set(f);s.render.filepath=str(P/f'frames/{f:05d}.jpg');bpy.ops.render.render(write_still=True)
  if f%240==0:print('PROGRESS',f,N,flush=True)
