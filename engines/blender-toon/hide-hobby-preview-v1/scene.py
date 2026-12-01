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
 sh=s.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.studiolight_rotate_z=.45;sh.color_type='TEXTURE';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.15;sh.curvature_valley_factor=.8;sh.show_object_outline=True;sh.object_outline_color=(.08,.12,.15);sh.background_type='WORLD';sh.show_specular_highlight=False;s.display.render_aa='5'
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
speech=json.loads((P/'assets/speech.json').read_text());u=speech['utterances'];doorstart=u[1]['start']+.1;hide=doorstart+1.6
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
def handler(scene):pose((scene.frame_current-1)/FPS)
bpy.app.handlers.frame_change_pre.clear();bpy.app.handlers.frame_change_pre.append(handler)
# Audit every authored pose before expensive capture.
for i in range(N):poses.append(pose(i/FPS))
(P/'reports/poses.json').write_text(json.dumps(poses));bad=[r for r in poses if r['reach_errors']];print('POSE_AUDIT',len(poses),'UNREACHABLE',len(bad),flush=True)
if bad:print('FIRST_BAD',bad[:2],flush=True);raise RuntimeError('Unreachable joints')
bpy.ops.wm.save_as_mainfile(filepath=str(P/'scene.blend'))
frames=[1,100,170,280,420]
if '--preview' in args:
 for frame in frames:
  s.frame_set(frame);s.render.filepath=str(P/f'reports/preview-{frame:03d}.png');t0=time.time();bpy.ops.render.render(write_still=True);print('PREVIEW',frame,'SECONDS',round(time.time()-t0,3),flush=True)
elif '--render' in args:
 for frame in range(1,N+1):
  s.frame_set(frame);s.render.filepath=str(P/f'frames/{frame:04d}.png');bpy.ops.render.render(write_still=True)
  if frame%24==0:print('PROGRESS',frame,N,flush=True)
