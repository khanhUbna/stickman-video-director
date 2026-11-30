import * as T from 'three';
const W=1280,H=720,V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),mix=(a,b,u)=>a+(b-a)*u,clamp=u=>Math.max(0,Math.min(1,u)),ease=u=>{u=clamp(u);return u*u*(3-2*u)};
const scene=new T.Scene();scene.background=new T.Color('#17283e');scene.fog=new T.Fog('#17283e',14,30);
const camera=new T.PerspectiveCamera(37,W/H,.1,40);
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(W,H);renderer.setPixelRatio(1);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.outputColorSpace=T.SRGBColorSpace;document.body.appendChild(renderer.domElement);
const gradient=new T.DataTexture(new Uint8Array([60,140,220,255]),4,1,T.RedFormat);gradient.needsUpdate=true;gradient.minFilter=gradient.magFilter=T.NearestFilter;
const mat=color=>new T.MeshToonMaterial({color,gradientMap:gradient});const black=new T.MeshBasicMaterial({color:'#0b1018',side:T.BackSide});
function mesh(geo,color,parent=scene,outline=true){const m=new T.Mesh(geo,typeof color==='string'?mat(color):color);m.castShadow=true;m.receiveShadow=false;parent.add(m);if(outline){const o=new T.Mesh(geo,black);o.scale.setScalar(1.045);m.add(o)}return m}
function box(w,h,d,color,pos,parent=scene,outline=true){const m=mesh(new T.BoxGeometry(w,h,d),color,parent,outline);m.position.copy(pos);return m}
function orb(scale,color,pos,parent=scene){const m=mesh(new T.SphereGeometry(1,32,20),color,parent);m.scale.copy(scale);m.position.copy(pos);return m}
scene.add(new T.HemisphereLight('#eef6ff','#40536a',2.3));const sun=new T.DirectionalLight('#fff0db',3.0);sun.position.set(-3,7,5);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-6,right:6,top:5,bottom:-5,near:.5,far:18});sun.shadow.bias=-.001;sun.shadow.normalBias=.025;scene.add(sun);const rim=new T.DirectionalLight('#7ebfff',1.5);rim.position.set(3,4,-3);scene.add(rim);
box(15,.12,12,'#3e617b',V(0,-.06,0),scene,false).receiveShadow=true;box(15,5,.15,'#4f7591',V(0,2.4,-1.3),scene,false).receiveShadow=true;
for(let y=.15;y<4.8;y+=.43){box(14,.013,.02,'#2c4d68',V(0,y,-1.21),scene,false);for(let x=-6;x<7;x+=1.2)box(.014,.43,.02,'#355670',V(x+(Math.round(y/.43)%2)*.6,y+.21,-1.2),scene,false)}
for(let x=-6;x<7;x+=.7)box(.008,.006,9,'#2e4f68',V(x,.004,2.8),scene,false);for(let z=-1;z<6;z+=.7)box(14,.006,.008,'#2e4f68',V(0,.004,z),scene,false);
function limb(parent,r=.027){return mesh(new T.CylinderGeometry(r,r,1,8), '#131d29',parent,false)}
function connect(m,a,b){m.position.copy(a).add(b).multiplyScalar(.5);m.scale.set(1,a.distanceTo(b),1);m.quaternion.setFromUnitVectors(V(0,1,0),b.clone().sub(a).normalize())}
let reachErrors=[];
function ik(a,b,l1,l2,pole){let delta=b.clone().sub(a),d=delta.length();if(d>l1+l2+.002)reachErrors.push({d,max:l1+l2});d=Math.max(.0001,Math.min(d,l1+l2-.00001));let dir=delta.normalize(),q=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-q*q));let p=pole.clone().addScaledVector(dir,-pole.dot(dir));if(p.length()<.01)p=V(0,0,1);p.normalize();return a.clone().addScaledVector(dir,q).addScaledVector(p,h)}
// Character look: live procedural reconstruction of the concept, not portrait cutouts.
const fallback=new URLSearchParams(location.search).get('variant')==='stick';
const g=new T.Group();scene.add(g);const jacketMat=mat('#242930');
const torso=mesh(new T.CapsuleGeometry(.29,.7,10,24),jacketMat,g);torso.scale.z=.83;
function tube(points,r,color,parent){return mesh(new T.TubeGeometry(new T.CatmullRomCurve3(points),20,r,6,false),color,parent,false)}
function jacketDetail(){
 box(.012,.70,.018,'#a2a7a8',V(0,0,.31),torso,false);box(.042,.065,.022,'#aab1b2',V(.01,.16,.32),torso,false);
 for(const sign of [-1,1]){const lapel=box(.16,.22,.028,'#343a43',V(sign*.12,.40,.22),torso);lapel.rotation.z=sign*-.38;
 const pocket=box(.12,.014,.016,'#737c82',V(sign*.15,-.17,.29),torso,false);pocket.rotation.z=sign*.17;}
}jacketDetail();
const head=new T.Group();g.add(head);orb(V(.46,.46,.43),'#f2cfaf',V(),head);
orb(V(.47,.20,.44),'#aeb5bc',V(-.01,.34,-.06),head);
for(const [x,y,z,sz]of [[-.27,.32,.03,-.50],[-.14,.46,.01,-.35],[.05,.49,-.035,-.24],[.25,.39,-.055,.32]]){const h=orb(V(.23,.14,.38),'#cbd0d4',V(x,y,z),head);h.rotation.z=sz;}
const canvas=document.createElement('canvas');canvas.width=canvas.height=256;const ctx=canvas.getContext('2d'),faceTex=new T.CanvasTexture(canvas);faceTex.colorSpace=T.SRGBColorSpace;
const face=mesh(new T.PlaneGeometry(.74,.74),new T.MeshBasicMaterial({map:faceTex,transparent:true,depthWrite:false}),head,false);face.position.z=.445;
// Actual curved eyeglass frames and temples stay attached as the head rotates.
for(const sign of [-1,1]){const cx=sign*.133,cy=.045,w=.19,h=.125,r=.022,pts=[];
 for(const [ox,oy,start]of [[w/2-r,h/2-r,0],[-w/2+r,h/2-r,90],[-w/2+r,-h/2+r,180],[w/2-r,-h/2+r,270]])for(let j=0;j<=6;j++){const a=(start+j*90/6)*Math.PI/180;pts.push(V(cx+ox+Math.cos(a)*r,cy+oy+Math.sin(a)*r,.468))}pts.push(pts[0].clone());tube(pts,.009,'#18202a',head);
 tube([V(sign*.23,.07,.468),V(sign*.36,.08,.30),V(sign*.40,.055,.02)],.008,'#18202a',head)}
tube([V(-.035,.055,.47),V(0,.07,.48),V(.035,.055,.47)],.008,'#18202a',head);
const arms=Array.from({length:4},(_,i)=>fallback?limb(g):mesh(new T.CapsuleGeometry(i%2?.062:.082,i%2?.876:.836,6,16),jacketMat,g));
const elbows=[orb(V(.077,.077,.077),'#272d35',V(),g),orb(V(.077,.077,.077),'#272d35',V(),g)];
const legs=[limb(g,.034),limb(g,.034),limb(g,.034),limb(g,.034)];
const hands=[new T.Group(),new T.Group()];for(const h of hands){g.add(h);orb(V(.063,.073,.045),'#18202a',V(),h);for(let i=0;i<3;i++){const f=mesh(new T.CapsuleGeometry(.014,.055,4,8),'#18202a',h,false);f.position.set(-.032+i*.029,.015,.045);f.rotation.x=Math.PI/2;}orb(V(.025,.025,.04),'#18202a',V(.055,-.025,.015),h)}
const shoes=[orb(V(.08,.045,.16),'#17212d',V(),g),orb(V(.08,.045,.16),'#17212d',V(),g)];
// Quiet demonstration studio: table is beside actor, not intersecting his torso.
box(1.4,.10,.75,'#506978',V(.90,1.40,.68));for(const x of [.35,1.45])box(.07,1.35,.55,'#253d51',V(x,.675,.68));
box(.70,.04,.42,'#3c5264',V(1.1,1.47,.65));box(.62,.42,.04,'#193042',V(1.1,1.72,.46));
const screen=box(.54,.33,.012,'#52747b',V(1.1,1.72,.49));
for(let i=0;i<3;i++)box(.32-i*.05,.013,.006,'#83aeaa',V(1.05,1.8-i*.065,.50),scene,false);
const chipRig=new T.Group();scene.add(chipRig);const chip=box(.26,.035,.26,'#356a56',V(.13,.01,.02),chipRig);
box(.13,.012,.13,'#a9b5bd',V(.13,.033,.02),chipRig);for(let i=0;i<5;i++){for(const sign of [-1,1]){box(.021,.018,.05,'#c5b879',V(.03+i*.05,.007,.02+sign*.15),chipRig,false);box(.05,.018,.021,'#c5b879',V(.13+sign*.15,.007,-.08+i*.05),chipRig,false)}}
const sign=document.createElement('canvas');sign.width=1024;sign.height=128;const sc=sign.getContext('2d');sc.fillStyle='#2a4057';sc.fillRect(0,0,1024,128);sc.fillStyle='#d1dee3';sc.font='42px sans-serif';sc.textAlign='center';sc.fillText('CHARACTER MOTION STUDY',512,79);const tex=new T.CanvasTexture(sign);const plaque=mesh(new T.PlaneGeometry(3.7,.46),new T.MeshBasicMaterial({map:tex}),scene,false);plaque.position.set(-.1,3.3,-1.20);
const tracks=[{start:-3.13,moves:[[.6,1,-2.4],[1.8,2.2,-1.7],[3,3.4,-1.0],[4.2,4.6,-.62]]},{start:-2.87,moves:[[1.2,1.6,-2.05],[2.4,2.8,-1.35],[3.6,4,-.38]]}];
function foot(t,i){let x=tracks[i].start;for(const [s,e,n]of tracks[i].moves){if(t<s)return {p:V(x,.1,.45),planted:true};if(t<e){const u=(t-s)/(e-s);return{p:V(mix(x,n,ease(u)),.1+.14*Math.sin(Math.PI*u),.45),planted:false}}x=n}return {p:V(x,.1,.45),planted:true}}
function drawFace(t,mood){ctx.clearRect(0,0,256,256);ctx.fillStyle=ctx.strokeStyle='#20252b';ctx.lineWidth=5;ctx.lineCap='round';const blink=[2.5,6.0,10.4,15.1,18.3].some(v=>v<t&&t<v+.12);
 for(const x of [82,174]){ctx.beginPath();if(blink){ctx.moveTo(x-7,110);ctx.lineTo(x+7,110);ctx.stroke()}else{ctx.ellipse(x,110,6,9,0,0,7);ctx.fill()}}
 ctx.beginPath();ctx.moveTo(65,82);ctx.quadraticCurveTo(82,70-(mood==='curious'?9:0),101,79);ctx.moveTo(153,79);ctx.quadraticCurveTo(174,70,190,81);ctx.stroke();
 ctx.beginPath();ctx.moveTo(126,115);ctx.lineTo(121,136);ctx.lineTo(132,137);ctx.lineWidth=3;ctx.stroke();ctx.lineWidth=5;
 if(mood==='speaking'){ctx.beginPath();ctx.ellipse(129,163,15,8+Math.sin(t*17)*4,0,0,7);ctx.fill()}else{ctx.beginPath();ctx.moveTo(109,160);ctx.quadraticCurveTo(127,mood==='curious'?157:179,149,159);ctx.stroke()}faceTex.needsUpdate=true}
function state(t){reachErrors=[];const ff=[foot(t,0),foot(t,1)],feet=ff.map(f=>f.p);const x=-3+2.5*ease((t-.3)/4.3);let hy=1.16;
 for(let i=0;i<2;i++){const dx=feet[i].x-(x+(i===0?-.12:.12));hy=Math.min(hy,feet[i].y+Math.sqrt(Math.max(.01,1.115**2-dx*dx)))}
 const hip=V(x,hy,.45),walk=1-ease((t-4.1)/.5),swing=Math.sin(t*2*Math.PI/1.2)*.11*walk;const wrists=[hip.clone().add(V(-.36,.24,.14+swing)),hip.clone().add(V(.36,.24,.14-swing))];
 const pickup=V(.23,1.4575,.55),up=V(.08,1.96,.78);if(t>=6.1)wrists[1].lerp(pickup,ease((t-6.1)/1.2));if(t>7.3)wrists[1].lerp(up,ease((t-7.3)/1.3));if(t>15.8)wrists[1].lerp(pickup,ease((t-15.8)/1.4));if(t>17.2)wrists[1].lerp(hip.clone().add(V(.36,.24,.14)),ease((t-17.2)/1.2));
 if(t>10.1)wrists[0].lerp(V(-1.18,1.83,.74),ease((t-10.1)/.9));if(t>14.0)wrists[0].lerp(hip.clone().add(V(-.36,.24,.14)),ease((t-14)/1.0));
 torso.position.copy(hip).add(V(0,.52,0));head.position.copy(hip).add(V(0,1.61,0));const facing=ease((t-9.1)/.8)*(1-ease((t-14.5)/1));head.rotation.y=.22+facing*.40;head.rotation.x=-.10*ease((t-7.8)/.7)*(1-ease((t-9.1)/.8))+.025*Math.sin(t*2.3);
 drawFace(t,t>10.2&&t<13.7?'speaking':t>7.3&&t<10?'curious':'smile');
 const knees=[],shoulders=[],es=[];for(let i=0;i<2;i++){const h=hip.clone().add(V(i===0?-.12:.12,0,0)),knee=ik(h,feet[i],.55,.57,V(1,0,.1));knees.push(knee);connect(legs[i*2],h,knee);connect(legs[i*2+1],knee,feet[i]);shoes[i].position.copy(feet[i]).add(V(0,-.055,.045));shoes[i].rotation.y=(1-ease((t-4.3)/.8))*Math.PI/2;
 const sh=hip.clone().add(V(i===0?-.27:.27,.95,0)),elbow=ik(sh,wrists[i],.45,.45,V(i===0?-.7:.7,-1,-.25));shoulders.push(sh);es.push(elbow);connect(arms[i*2],sh,elbow);connect(arms[i*2+1],elbow,wrists[i]);elbows[i].position.copy(elbow);hands[i].position.copy(wrists[i]);hands[i].rotation.set(0,0,i===0?-.2:.1)}
 const held=t>=7.3&&t<17.2,turn=ease((t-8.6)/1.2)*(1-ease((t-15.8)/1.4));chipRig.position.copy(held?wrists[1]:pickup);chipRig.rotation.set(turn*Math.PI/2,0,0);if(held)hands[1].rotation.x=turn*Math.PI/2;
 if(t<6.1){camera.position.set(3.6,3.1,7.2);camera.lookAt(-.7,1.65,.2)}else if(t<10.1){camera.position.set(3.0,2.8,5.5);camera.lookAt(-.05,1.9,.5)}else if(t<15.4){camera.position.set(2.2,2.9,4.8);camera.lookAt(-.3,2.13,.5)}else{camera.position.set(3.1,2.7,5.7);camera.lookAt(-.05,1.8,.45)}
 const center=V(.13,.01,.02).applyEuler(chipRig.rotation).add(chipRig.position);return {t,reachErrors:[...reachErrors],protagonist:{hip:hip.toArray(),feet:feet.map(v=>v.toArray()),knees:knees.map(v=>v.toArray()),shoulders:shoulders.map(v=>v.toArray()),elbows:es.map(v=>v.toArray()),hands:wrists.map(v=>v.toArray())},footContacts:ff.map(f=>f.planted),held,chipPivot:chipRig.position.toArray(),chipCenter:center.toArray(),chipAngle:chipRig.rotation.x,variant:fallback?'stick':'jacket'};}
function seek(t){const s=state(Math.max(0,Math.min(t,20)));renderer.render(scene,camera);renderer.getContext().finish();return s}
window.demo={seek,audit(){return Array.from({length:600},(_,i)=>state(i/30))}};seek(0);
