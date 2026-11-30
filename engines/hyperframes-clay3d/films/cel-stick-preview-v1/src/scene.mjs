import * as T from 'three';
const W=1280,H=720,V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),mix=(a,b,u)=>a+(b-a)*u,clamp=u=>Math.max(0,Math.min(1,u)),ease=u=>{u=clamp(u);return u*u*(3-2*u)};
const scene=new T.Scene();scene.background=new T.Color('#283c53');scene.fog=new T.Fog('#283c53',12,25);
const camera=new T.PerspectiveCamera(37,W/H,.1,40);
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(W,H);renderer.setPixelRatio(1);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.outputColorSpace=T.SRGBColorSpace;document.body.appendChild(renderer.domElement);
const gradient=new T.DataTexture(new Uint8Array([60,140,220,255]),4,1,T.RedFormat);gradient.needsUpdate=true;gradient.minFilter=gradient.magFilter=T.NearestFilter;
const mat=color=>new T.MeshToonMaterial({color,gradientMap:gradient});const black=new T.MeshBasicMaterial({color:'#121b27',side:T.BackSide});
function mesh(geo,color,parent=scene,outline=true){const m=new T.Mesh(geo,typeof color==='string'?mat(color):color);m.castShadow=true;m.receiveShadow=true;parent.add(m);if(outline){const o=new T.Mesh(geo,black);o.scale.setScalar(1.045);m.add(o)}return m}
function box(w,h,d,color,pos,parent=scene,outline=true){const m=mesh(new T.BoxGeometry(w,h,d),color,parent,outline);m.position.copy(pos);return m}
function orb(scale,color,pos,parent=scene){const m=mesh(new T.SphereGeometry(1,20,14),color,parent);m.scale.copy(scale);m.position.copy(pos);return m}
scene.add(new T.HemisphereLight('#eef6ff','#40536a',2.3));const sun=new T.DirectionalLight('#fff0db',3.0);sun.position.set(-3,7,5);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-6,right:6,top:5,bottom:-5,near:.5,far:18});sun.shadow.bias=-.001;sun.shadow.normalBias=.025;scene.add(sun);const rim=new T.DirectionalLight('#7ebfff',1.5);rim.position.set(3,4,-3);scene.add(rim);
box(15,.12,12,'#3e617b',V(0,-.06,0),scene,false);box(15,5,.15,'#4f7591',V(0,2.4,-1.3),scene,false);
for(let y=.15;y<4.8;y+=.43){box(14,.013,.02,'#2c4d68',V(0,y,-1.21),scene,false);for(let x=-6;x<7;x+=1.2)box(.014,.43,.02,'#355670',V(x+(Math.round(y/.43)%2)*.6,y+.21,-1.2),scene,false)}
for(let x=-6;x<7;x+=.7)box(.008,.006,9,'#2e4f68',V(x,.004,2.8),scene,false);for(let z=-1;z<6;z+=.7)box(14,.006,.008,'#2e4f68',V(0,.004,z),scene,false);
// Bench dimensions make seated pelvis / thighs rest at the seat surface.
box(3.2,.10,.72,'#54b3cf',V(.35,.62,.02));box(3.2,.68,.09,'#58aec8',V(.35,1.0,-.33));
for(const x of [-1.0,1.7]){box(.09,.58,.09,'#1c354c',V(x,.29,.04));box(.42,.08,.62,'#1c354c',V(x,.06,.03))}
// Office wall plaque and a warm practical lamp create real depth.
const sign=document.createElement('canvas');sign.width=512;sign.height=128;const sc=sign.getContext('2d');sc.fillStyle='#dce8e8';sc.fillRect(0,0,512,128);sc.fillStyle='#254357';sc.font='bold 44px sans-serif';sc.textAlign='center';sc.fillText('VISITOR LOUNGE',256,79);const tex=new T.CanvasTexture(sign);const plaque=mesh(new T.PlaneGeometry(2.2,.55),new T.MeshBasicMaterial({map:tex}),scene,false);plaque.position.set(-1.5,3.1,-1.2);
const lightbar=box(2.8,.07,.32,'#d8eff0',V(.4,4,-.25));lightbar.material.emissive=new T.Color('#afc9cc');lightbar.material.emissiveIntensity=.4;
function limb(parent,r=.027){return mesh(new T.CylinderGeometry(r,r,1,8), '#131d29',parent,false)}
function connect(m,a,b){m.position.copy(a).add(b).multiplyScalar(.5);m.scale.set(1,a.distanceTo(b),1);m.quaternion.setFromUnitVectors(V(0,1,0),b.clone().sub(a).normalize())}
let reachErrors=[];
function ik(a,b,l1,l2,pole){let delta=b.clone().sub(a),d=delta.length();if(d>l1+l2+.002)reachErrors.push({d,max:l1+l2});d=Math.max(.0001,Math.min(d,l1+l2-.00001));let dir=delta.normalize(),q=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-q*q));let p=pole.clone().addScaledVector(dir,-pole.dot(dir));if(p.length()<.01)p=V(0,0,1);p.normalize();return a.clone().addScaledVector(dir,q).addScaledVector(p,h)}
function character(color,x,kind){const g=new T.Group();scene.add(g);const torso=mesh(new T.CapsuleGeometry(.29,.7,6,16),color,g);torso.scale.z=.83;
 const head=new T.Group();g.add(head);orb(V(.46,.46,.43),'#fff9e9',V(),head);
 if(kind==='yellow'){for(let i=0;i<5;i++){const m=mesh(new T.ConeGeometry(.12,.32,3),'#e9a144',head);m.position.set(-.33+i*.16,.40+(.08-Math.abs(i-2)*.025),0);m.rotation.z=(2-i)*.24}}
 else{orb(V(.46,.19,.42),'#75442a',V(0,.34,-.02),head);orb(V(.20,.20,.20),'#75442a',V(.05,.58,-.15),head);box(.39,.025,.025,'#dcb248',V(.17,.62,-.13),head)}
 const canvas=document.createElement('canvas');canvas.width=canvas.height=256;const ctx=canvas.getContext('2d'),faceTex=new T.CanvasTexture(canvas);faceTex.colorSpace=T.SRGBColorSpace;
 const face=mesh(new T.PlaneGeometry(.74,.74),new T.MeshBasicMaterial({map:faceTex,transparent:true,depthWrite:false}),head,false);face.position.z=.445;
 const arms=[limb(g),limb(g),limb(g),limb(g)],legs=[limb(g,.032),limb(g,.032),limb(g,.032),limb(g,.032)];
 const hands=[orb(V(.065,.065,.065),'#151e2b',V(),g),orb(V(.065,.065,.065),'#151e2b',V(),g)];const shoes=[orb(V(.075,.045,.15),'#17212d',V(),g),orb(V(.075,.045,.15),'#17212d',V(),g)];
 // Small flat clothing details have physical surfaces attached to the torso.
 const badge=box(.16,.20,.012,kind==='yellow'?'#ecf0dc':'#d9b67a',V(.13,0,.245),torso,false);
 return {g,torso,head,ctx,faceTex,arms,legs,hands,shoes,x,kind,joints:null};}
const a=character('#f4c44f',-.5,'yellow'),b=character('#8861b5',1.0,'purple');
const folder=box(.34,.44,.028,'#dfcf98',V(),scene,true);const clip=box(.10,.035,.04,'#9daeb7',V(),folder,false);clip.position.set(0,.20,.02);for(let i=0;i<3;i++)box(.20,.006,.005,'#b9a977',V(0,.09-i*.07,.016),folder,false);
const tracks=[{start:-3.13,moves:[[.6,1,-2.4],[1.8,2.2,-1.7],[3,3.4,-1.0],[4.2,4.6,-.62]]},{start:-2.87,moves:[[1.2,1.6,-2.05],[2.4,2.8,-1.35],[3.6,4,-.38]]}];
function foot(t,i){let x=tracks[i].start;for(const [s,e,n]of tracks[i].moves){if(t<s)return {p:V(x,.10,.45),planted:true};if(t<e){const u=(t-s)/(e-s);return {p:V(mix(x,n,ease(u)),.10+.17*Math.sin(Math.PI*u),.45),planted:false}}x=n}
 const s=i===0?5.0:5.6,e=s+.5;if(t<s)return {p:V(x,.10,.45),planted:true};if(t<e){let u=(t-s)/(e-s);return{p:V(x,.10+.10*Math.sin(Math.PI*u),mix(.45,.78,ease(u))),planted:false}}return{p:V(x,.10,.78),planted:true}}
function drawFace(ch,t,mood){const c=ch.ctx;c.clearRect(0,0,256,256);c.strokeStyle='#18222b';c.fillStyle='#18222b';c.lineWidth=6;c.lineCap='round';const blink=Math.sin(t*1.7+(ch===a?0:1))>.993;
 for(const x of [88,166]){c.beginPath();if(blink){c.moveTo(x-10,112);c.lineTo(x+10,112);c.stroke()}else{c.ellipse(x,112,7,10,0,0,7);c.fill()}}
 c.beginPath();if(mood==='surprise'){c.moveTo(73,79);c.lineTo(103,72);c.moveTo(151,72);c.lineTo(181,79)}else if(mood==='doubt'){c.moveTo(74,73);c.lineTo(104,85);c.moveTo(151,84);c.lineTo(181,76)}else{c.moveTo(74,79);c.quadraticCurveTo(88,70,103,78);c.moveTo(151,78);c.quadraticCurveTo(166,70,181,79)}c.stroke();
 if(mood==='surprise'){c.beginPath();c.ellipse(127,169,12,16,0,0,7);c.fill()}else{c.beginPath();c.moveTo(110,164);c.quadraticCurveTo(126,178,145,161);c.stroke()}ch.faceTex.needsUpdate=true}
function apply(ch,t,hip,feet,wrists,yaw,mood,pole){
 ch.torso.position.copy(hip).add(V(0,.52,0));ch.head.position.copy(hip).add(V(0,1.61,0));ch.head.rotation.y=yaw;drawFace(ch,t,mood);
 const knees=[],shoulders=[],elbows=[];
 for(let i=0;i<2;i++){const h=hip.clone().add(V(i===0?-.12:.12,0,0));const knee=ik(h,feet[i],.55,.57,pole);knees.push(knee);connect(ch.legs[i*2],h,knee);connect(ch.legs[i*2+1],knee,feet[i]);ch.shoes[i].position.copy(feet[i]).add(V(0,-.055,.045));ch.shoes[i].rotation.y=ch===a?(1-ease((t-4.3)/.8))*Math.PI/2:0;
 const sh=hip.clone().add(V(i===0?-.27:.27,.95,0));const elbow=ik(sh,wrists[i],.45,.45,V(i===0?-.7:.7,-.2,.8));shoulders.push(sh);elbows.push(elbow);connect(ch.arms[i*2],sh,elbow);connect(ch.arms[i*2+1],elbow,wrists[i]);ch.hands[i].position.copy(wrists[i]);}
 ch.joints={hip:hip.toArray(),feet:feet.map(p=>p.toArray()),knees:knees.map(p=>p.toArray()),shoulders:shoulders.map(p=>p.toArray()),elbows:elbows.map(p=>p.toArray()),hands:wrists.map(p=>p.toArray())};}
function state(t){reachErrors=[];let sit=ease((t-6.1)/1.2),x=-3+2.5*ease((t-.3)/4.3),z=mix(.45,.05,ease((t-5.2)/1.2));const ff=[foot(t,0),foot(t,1)],feet=ff.map(f=>f.p);let hy=mix(1.16,.79,sit);
 for(let i=0;i<2;i++){let dx=feet[i].x-(x+(i===0?-.12:.12)),dz=feet[i].z-z;hy=Math.min(hy,feet[i].y+Math.sqrt(Math.max(.01,1.115**2-dx*dx-dz*dz)))}
 let hip=V(x,hy,z),swing=Math.sin(t*2*Math.PI/1.2)*.13*(1-ease((t-4.1)/.5));let ah=[hip.clone().add(V(-.36,.24,.14+swing)),hip.clone().add(V(.36,.24,.14-swing))];const transfer=V(.27,1.35,.5);
 const bh=[V(.64,1.04,.45),V(1.34,1.03,.42)];if(t>8.7)bh[0].lerp(transfer,ease((t-8.7)/1.8));if(t>11.3)bh[0].lerp(V(.64,1.04,.45),ease((t-11.3)/.9));
 if(t>9.3)ah[1].lerp(transfer,ease((t-9.3)/1.2));if(t>11.0)ah[1].lerp(V(-.05,1.20,.66),ease((t-11.0)/1.0));
 if(t>14)ah[0].lerp(V(-.76,1.48,.53),ease((t-14)/.8));if(t>17)ah[0].lerp(V(-.85,1.06,.44),ease((t-17)/1));
 const turn=ease((t-12.5)/1),back=ease((t-17.8)/1);const ayaw=mix(.04,.58,turn)*(1-back);apply(a,t,hip,feet,ah,ayaw,t>13.4&&t<16?'surprise':'smile',V(1-sit,0,sit));
 const bfeet=[V(.85,.1,.75),V(1.15,.1,.75)];apply(b,t,V(1,.79,.05),bfeet,bh,-.28,'smile',V(0,0,1));
 let owner=t<11?'giver':'receiver';folder.position.copy(owner==='giver'?bh[0]:ah[1]);folder.position.add(V(.16,-.10,.06));folder.rotation.set(-.12,owner==='giver'?-.15:.15,-.07);
 if(t<8){camera.position.set(4.6,3.2,7.2);camera.lookAt(-.65,1.5,.1)}else if(t<14){camera.position.set(3.7,2.6,5.8);camera.lookAt(.25,1.55,.2)}else{camera.position.set(2.8,2.65,5.4);camera.lookAt(.25,1.88,.1)}
 return {t,reachErrors:[...reachErrors],protagonist:a.joints,friend:b.joints,footContacts:ff.map(f=>f.planted),owner,folder:folder.position.toArray()};}
function seek(t){const s=state(Math.max(0,Math.min(t,20)));renderer.render(scene,camera);renderer.getContext().finish();return s}
window.demo={seek,audit(){return Array.from({length:600},(_,i)=>state(i/30))}};seek(0);
