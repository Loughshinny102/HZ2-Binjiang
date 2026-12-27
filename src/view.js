import {makeRuler} from './ruler.js';
import {comparison,poseOf,cameraCheck} from './frame_compare.js';
let ruler=null,frameCompare=null,lensOrbit=false;
import {captureKit} from './capture.js';
import {makeReflector} from './mirror.js';
import {installFountain} from './fountain.js';
import {prepareCanopy} from './canopy.js';
import {bindWindows,facadeMirror} from './window_lights.js';
let reflect=null,foliage=null,facade=null;
import {makeWalker} from './stroll.js';
import {cameraKeys} from './camera_keys.js';
let keys=null;
const verifyKeys=new URLSearchParams(location.search).has('verify');
import {contextScene,gunzip} from './context.js';
import {decodeOrbit} from './orbit_decode.mjs';
import {position as solarPosition,lightStyle,glow,reflectionProbes,prepare,reflections,prepareVolume,prepareMetals} from './daylight.js';
import {balance} from './photo_balance.js';
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
const $=id=>document.getElementById(id);
const doc=document;
const V=(x,y,z)=>new T.Vector3(x,z,-y);
const lightbox=JSON.parse($('photography').textContent);
const mapData=__FOOTPRINTS__;
const route=['skywalk','gate','hero','corner','lakepath','trackside','dorm','skywalk'];
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const paths=[
['全景','全校鸟瞰','滨江 · 东信大道 76 号',[25,104,8],15,46,693,401],
['南门','南门与教学楼','苏步青题字 · 仲云楼',[4.05,7.45,3.26],-.39,1.35,23.6,12.94],
['涌泉广场','涌泉广场','行政楼 · 涌泉池 · 滴水壁',[-10.2,43.5,7.5],29,21,98,49],
['教学区','教学区','仲云楼 · 希文楼 · 达夫图书馆',[-.5,105,7],34,39,146,105],
['中心花园','中心花园','碎心湖 · 淳佑桥 · 竺可桢长廊',[-61,100.2,2.1],-29,41,42,31],
['运动场','运动区','田径场 · 风雨球场 · 君复体育馆',[148,112,5],34,51,305,222],
['生活区','生活区','学生公寓 · 食堂 · 教师公寓',[-33.53,182,10],-12,39,227,131],
['总平面','正北俯视','左西右东 · 点击标注进入各区',[24.7,117,1.8],0,89.97,589,310],
['西区','西区旧貌','原校舍 · 按迁校前航拍复原',[-180.7,109.5,5.6],51.69,40.5,240,176]
];
const spots=__SPOTS__;
const framing=__FRAMING__;
const siteViews=__SITE_POSES__;
let focused=-1;
const toast=(s,t=1850)=>{let e=$('titleCap');e.textContent=s;e.classList.add('on');clearTimeout(toast.timer);toast.timer=setTimeout(()=>e.classList.remove('on'),t)};
function on(k,fn){$(k).addEventListener('click',fn)}
function pressed(k,x){$(k).setAttribute('aria-pressed',String(!!x))}
let current=0,held=false,spin=false,isGold=false,showMarks=false,lastPic=0,renderer,camera,scene,controls,root,sky,sun,shadowPlane,worldBase,westBase,fly=null,gl,tickId=0,lastT=0,loading=true,shadowDirty=true,inputsReady=false;
const allTrees=[],westParts=[],roofParts=[],pickables=[],markers=[];
let nearest='skywalk',probes=null,customSun=false,exportBusy=false;
let capture=null,walker=null,oldOrbit=null,city=null,cityLoad=null;
const walking=()=>walker?.active===true;
function hideCards(){
  panel('layers',false);panel('about',false);panel('solarBox',false);
}
function walkPosition(key,title){
  tourTarget(key);$('place').textContent=title;
  $('subtitle').textContent='地面漫游 · 附近的全景站点';
}
function enterWalk(at){
  keys?.clear();
  if(!inputsReady||!walker)return;
  ruler?.toggle(false);
  if(walking()){if(at)walker.jump(at);return}
  hideCards();stop();
  controls.enableDamping=false;controls.update();controls.enableDamping=true;
  oldOrbit={target:controls.target.clone(),pos:camera.position.clone(),fov:camera.fov,
    current,focused,nearest,title:$('place').textContent,subtitle:$('subtitle').textContent,
    city:$('city').checked,labels:showMarks};
  let key=at||nearest;
  if(!at&&current<0&&focused<0)key=walker.startAt(controls.target.x,-controls.target.z);
  if(key==='skywalk')key='hero';
  held=false;current=-1;focused=-1;
  controls.enabled=false;showMarks=false;$('labels').hidden=true;
  doc.body.classList.add('walking');pressed('walk',true);
  $('city').checked=true;visibility();
  walker.enter(key);shadowDirty=true;request();
  toast(innerWidth<=760||matchMedia('(pointer:coarse)').matches?'左侧摇杆行走 · 滑动画面环顾':'W A S D 移动 · 拖动环顾 · Esc 返回',2150);
}
function leaveWalk(){
  if(!walking())return;
  walker.leave();doc.body.classList.remove('walking');pressed('walk',false);
  let o=oldOrbit;
  camera.fov=o.fov;camera.updateProjectionMatrix();
  controls.target.copy(o.target);camera.position.copy(o.pos);controls.enabled=true;
  controls.update();setInfo(o.current);focused=o.focused;tourTarget(o.nearest);
  $('place').textContent=o.title;$('subtitle').textContent=o.subtitle;
  $('city').checked=o.city;showMarks=o.labels;$('labels').hidden=!showMarks;
  oldOrbit=null;hideCards();visibility();shadowDirty=true;request();
  clearTimeout(toast.timer);$('titleCap').classList.remove('on');
}
function toggleWalk(){
  if(walking())leaveWalk();else enterWalk();
}
function updateCity(){
  const show=$('city').checked,leaves=$('trees').checked;
  if(city){
    city.show(show,leaves);
    $('world').dataset.city=show?'on':'off';
    shadowPlane.visible=sun.castShadow&&!show;return;
  }
  if(!show||cityLoad)return;
  $('world').dataset.city='loading';
  cityLoad=contextScene(scene,sun,sky,__SKIES__,allTrees).then(layer=>{
    city=layer;updateCity();shadowDirty=true;request();
  }).catch(err=>{
    $('world').dataset.city='error';$('city').checked=false;
    toast('未能载入城市背景，可继续查看校园模型',2500);console.error(err);
  });
}

function tourTarget(key=nearest){
  nearest=key;
  $('around').href='HZ2_Panorama.html#'+nearest+(isGold?'-dusk':'');
}
function setInfo(i) {
  focused=-1;
  tourTarget(i===8?'skywalk':route[i]||nearest);
  current=i;doc.body.classList.toggle('detail',i!==0&&i!==7);
  [...$('dock').children].forEach((el,j)=>{el.classList.toggle('active',j===i);if(j===i)el.setAttribute('aria-current','true');else el.removeAttribute('aria-current')});
  $('counter').textContent=(i===7?'N':(i<0?'—':String(i+1).padStart(2,'0')));
  $('place').textContent=paths[i]?.[1]||'自由视角';$('subtitle').textContent=paths[i]?.[2]||'双击定位 · 拖动查看';
}
function view(i,smooth=true){
  if(!root)return;
  if(walking()){leaveWalk();smooth=false}
  standardView();delete $('world').dataset.fromFrame;
  if(i===8&&!$('west').checked){$('west').checked=true;visibility()}
  const p=paths[i];setInfo(i);toggleSpin(false);
  let a=i===0&&!$('west').checked?[65,117,8]:p[3];
  const tall=camera.aspect<.76;
  if(i===4){
    setView([-59.77,105.4,1.31],-26,34,0,12.1,smooth);
  }else if(tall&&i===1){
    setView([3.58,8,4.5],0,2.9,17.5,22,smooth);
  }else if(tall&&i===8){
    setView([-181.34,105.,7],10.3,59.1,140,265,smooth);
  }else if(tall&&i===0){
    let west=$('west').checked;
    setView(west?[38,129,8]:[75,128,7],85.5,63,west?355:342,west?696:579,smooth);
  }else{
    setView(a,p[4],p[5],p[6]*(i===0&&!$('west').checked?.89:1),p[7],smooth);
  }
  if(smooth&&innerWidth<=1000&&i!==0)toast(p[1]+'  ·  '+p[2],1400);
  if(smooth)$('dock').children[i].scrollIntoView({block:'nearest',inline:'center',behavior:reduce?'instant':'smooth'});
}
function setView(a,az,el,width,minH,smooth=true) {
  keys?.clear();
  if(!controls)return;
  standardView();delete $('world').dataset.fromFrame;
  const target=V(...a);
  let distance=Math.max(width/camera.aspect,minH)/(2*Math.tan(camera.fov*Math.PI/360));
  let to=new T.Spherical(Math.min(controls.maxDistance,distance),Math.PI/2-el*Math.PI/180,az*Math.PI/180);
  if(!smooth||reduce){
    fly=null;controls.target.copy(target);
    camera.position.setFromSpherical(to).add(target);controls.update();shadowDirty=true;request();return;
  }
  let from=new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
  to.theta=from.theta+Math.atan2(Math.sin(to.theta-from.theta),Math.cos(to.theta-from.theta));
  fly={t:performance.now(),from,to,a:controls.target.clone(),b:target};
  request();
}
function stop(){fly=null;toggleSpin(false)}
function zoom(s){
  if(!controls)return;if(walking()){walker.zoom(s);return}stop();setInfo(-1);
  let p=camera.position.clone().sub(controls.target);
  camera.position.copy(controls.target).add(p.multiplyScalar(s));
  controls.update();request();
}
function toggleSpin(v){if(walking()&&v)return;if(v)keys?.clear();spin=!!v;pressed('spin',spin);if(spin){fly=null;request()}}
function visibility(){
  const trees=$('trees').checked,west=$('west').checked,roof=$('roof').checked;
  westBase.visible=west;
  for(let t of westParts)t.visible=west;
  for(let t of allTrees)t.visible=trees&&(t.userData.zone!==14||west);
  for(let t of roofParts)t.visible=roof;
  sun.castShadow=$('shade').checked;
  shadowPlane.visible=sun.castShadow;updateCity();
  shadowDirty=true;request();
}
function lighting(gold){
  plateLight=null;balance(null);city?.photo();
  customSun=false;glow.value=gold?.31:0;reflections(probes);
  panel('solarBox',false);pressed('solarBtn',false);
  $('sun-label').textContent='日照';
  document.body.style.background='';document.body.classList.remove('midnight');
  $('world').dataset.daylight=gold?'gold':'clear';
  isGold=gold;tourTarget();
  doc.body.classList.toggle('gold',gold);pressed('sun',!gold);pressed('eve',gold);
  if(!sun)return;
  sky.color.set(gold?0xfff0de:0xebf6ff);
  sky.groundColor.set(gold?0xb4998b:0xb2aa9c);
  sky.intensity=gold?1.14:1.33;
  sun.color.set(gold?0xffbb78:0xfff1d7);
  sun.intensity=gold?3.49:3.14;
  sun.position.copy(sun.target.position).add(gold?new T.Vector3(-372,213,203):new T.Vector3(264,438,261));
  scene.environmentIntensity=gold?.47:.56;
  scene.fog.color.set(gold?0xe7d7c7:0xdce9f0);
  shadowPlane.material.opacity=gold?.241:.164;
  shadowDirty=true;request();
}
function solarUpdate(){
  const date=$('solarDate').value;
  if(!date||!$('solarDate').validity.valid){
    $('sun-note').textContent='请选择 2000 至 2100 年间的日期。';return
  }
  const minutes=+$('solarTime').value,zero=x=>String(x).padStart(2,'0');
  const time=zero(Math.floor(minutes/60))+':'+zero(minutes%60);
  const pos=solarPosition(date,minutes),style=lightStyle(pos);
  if(!Number.isFinite(pos.alt))return;
  plateLight=null;balance(null);city?.photo();
  customSun=true;isGold=style.dusk;tourTarget();
  doc.body.classList.toggle('gold',isGold);
  doc.body.classList.toggle('midnight',pos.alt<=-5);
  doc.body.style.background='linear-gradient(149deg,'+style.gradient.map(c=>'#'+c.getHexString()).join(',')+')';
  pressed('sun',false);pressed('eve',false);pressed('solarBtn',true);
  $('hourText').textContent=time;
  $('solarTime').setAttribute('aria-valuetext',time);
  $('sun-label').textContent=time;
  for(const b of doc.querySelectorAll('[data-date]'))b.setAttribute('aria-pressed',String('2026-'+b.dataset.date===date));
  $('azimuth').textContent=pos.az.toFixed(1)+'°';
  $('altitude').textContent=pos.alt.toFixed(1)+'°';
  const cast=1/Math.tan(pos.alt*Math.PI/180);
  $('stick').textContent=pos.alt<.15?'—':cast.toFixed(cast>10?1:2)+' m';
  $('sun-note').textContent=pos.alt<=0?'太阳位于地平线下，直射光已关闭。':!$('shade').checked?'图层中的日照阴影已关闭。':'影长以水平地面上的 1 米直杆为例。';
  sky.color.copy(style.skyColor);sky.groundColor.copy(style.earthColor);
  sky.intensity=style.skyIntensity;
  sun.color.copy(style.sunColor);
  sun.intensity=pos.alt<=0?0:style.sunIntensity;
  sun.position.copy(sun.target.position).add(V(pos.e,pos.n,pos.u).multiplyScalar(575));
  scene.environmentIntensity=style.envPower;
  scene.fog.color.copy(style.gradient[1]);
  shadowPlane.material.opacity=pos.alt<=0?0:.17+.055*style.glow;
  glow.value=style.glow;reflections(probes);
  $('world').dataset.daylight=[date,time,pos.az.toFixed(6),pos.alt.toFixed(6),sun.intensity.toFixed(4)].join(' ');
  shadowDirty=true;request();
}
function solarOpen(){
  const open=$('solarBox').hidden;
  panel('solarBox',open);
  if(open){panel('layers',false);panel('about',false);solarUpdate()}
}
function backgroundColors(){return customSun?lightStyle(solarPosition($('solarDate').value,+$('solarTime').value)).gradient.map(c=>'#'+c.getHexString()):isGold?['#fff5e6','#ece5db','#e1cdba']:['#f5f6f3','#e5edf0','#cadbe0'];}
function snapshot(frame,measured=false){
  if(exportBusy||!root||!inputsReady)return;
  exportBusy=true;
  const old=renderer.getPixelRatio(),sz=renderer.getSize(new T.Vector2());
  const max=Math.min(3840,renderer.capabilities.maxTextureSize);
  const rate=max/Math.max(sz.x,sz.y);
  const w=frame?Math.round(frame.width*max/3840):Math.round(sz.x*rate);
  const h=frame?Math.round(frame.height*max/3840):Math.round(sz.y*rate);
  const oldLens={fov:camera.fov,aspect:camera.aspect};
  const canvas=doc.createElement('canvas');canvas.width=w;canvas.height=h;
  try{
    const ctx=canvas.getContext('2d',{alpha:false}),gr=ctx.createLinearGradient(0,0,w*.78,h);
    const cols=backgroundColors();
    cols.forEach((c,i)=>gr.addColorStop(i*.5,c));
    ctx.fillStyle=gr;ctx.fillRect(0,0,w,h);
    if(frame){camera.aspect=w/h;camera.fov=frame.vertical;camera.updateProjectionMatrix()}
    renderer.setPixelRatio(1);renderer.setSize(w,h,false);reflect?.({image:true});facade?.({image:true});renderer.render(scene,camera);
    ctx.drawImage(renderer.domElement,0,0,w,h);
    if(measured&&!ruler?.save(ctx,w,h)){toast('请让选中的点都留在画面里再保存',2800);return}
    const name='滨江校区_'+(measured?'模型量距_':'')+$('place').textContent+'_'+(customSun?$('solarDate').value+'_'+$('hourText').textContent.replace(':',''):isGold?'夕照':'晴光')+'.png';
    canvas.toBlob(b=>{
      if(!b){toast('此浏览器未能保存图片');return}
      const a=doc.createElement('a'),url=URL.createObjectURL(b);
      a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),8000);
      toast('已导出视图 · '+w+' × '+h);
    },'image/png');
  }catch(e){toast('浏览器无法导出此分辨率的图片。')}
  finally{
    Object.assign(camera,oldLens);camera.updateProjectionMatrix();
    renderer.setSize(sz.x,sz.y,false);renderer.setPixelRatio(old);
    renderer.render(scene,camera);exportBusy=false;request();
  }
}
function focusLocation(i,smooth=true){
  if(walking()){leaveWalk();smooth=false}
  stop();setInfo(-1);
  const p=spots[i];
  if(!p)return;
  focused=i;
  const [x,y,z,a,e,span,h]=framing[i];
  const wide=camera.aspect>=.86;
  const width=wide?span:Math.min(span,Math.max(h*.74,span*.75));
  if(!wide&&i===16)setView([4.03,6.28,2.71],-.95,2.65,18,21.5,smooth);
  else if(!wide&&i===17)setView([194.35,218.14,1.51],74,9.7,0,25.8,smooth);
  else if(!wide&&i===14)setView([168.72,102.48,1.85],10,71,136,239,smooth);
  else if(!wide&&i===13)setView([84.1,109.5,8.6],-13,65,100,165,smooth);
  else if(!wide&&i===20)setView([6.28,35.61,2.4],22,40,0,36,smooth);
  else setView([x,y,z],a,e,width,h,smooth);
  tourTarget(p[5]);
  $('place').textContent=p[0];$('subtitle').textContent='校园地点 · '+(i+1);
  if(smooth&&innerWidth<=1000)toast(p[0],1300);
}
function tagSpots(){
  for(const [i,p]of spots.entries()){
    const b=doc.createElement('button');
    b.innerHTML='<b>'+(i+1)+'</b>'+p[0];b.title='定位至'+p[0];
    b.addEventListener('click',()=>focusLocation(i));
    $('labels').append(b);markers.push({b,p:V(p[1],p[2],p[3]),w:44+p[0].length*12,i});
  }
}
function placeLabels(){
  if(!showMarks||!root)return;
  let taken=[];
  const bounds=[$('brand'),$('walk'),$('switches'),$('dock'),doc.querySelector('header')].map(b=>b.getBoundingClientRect());
  const order=[14,16,1,4,6,12,8,9,0,18,7,2,3,5,10,11,13,15,17,19,20,21,22,23];
  for(let i of order){
    const {b,p,w}=markers[i];let q=p.clone().project(camera);
    const x=(q.x+1)*.5*innerWidth,y=(1-q.y)*.5*innerHeight-36;
    let visible=false;
    if(q.z>0&&q.z<1&&x>w/2+5&&x<innerWidth-w/2-5&&y>1&&y<innerHeight-37){
      for(const offset of [0,-34,34,-68]){
        const top=y+offset+(offset>0?12:0);
        if(top<=6||top>=innerHeight-55)continue;
        if(bounds.some(r=>x+w/2>r.left-4&&x-w/2<r.right+4&&top<r.bottom+6&&top+28>r.top-5))continue;
        if(taken.some(([u,v,m])=>Math.abs(x-u)<(w+m)*.5+3&&Math.abs(top-v)<31))continue;
        b.style.transform='translate('+Math.round(x)+'px,'+Math.round(top)+'px) translateX(-50%)';
        b.classList.toggle('down',offset>0);b.style.setProperty('--stem',(offset>0?11:12-offset)+'px');
        visible=true;taken.push([x,top,w]);break;
      }
    }
    b.hidden=!visible;
  }
}
function north(){if(controls)$('north').style.transform='rotate('+(walking()?-walker.yaw:controls.getAzimuthalAngle())+'rad)'}
function request(){if(!tickId&&!loading&&$('viewer').hidden)tickId=requestAnimationFrame(update)}
function update(now){
  tickId=0;if(!root||!$('viewer').hidden)return;
  const dt=Math.min(walking()?.136:.08,(now-lastT)/1000);lastT=now;
  if(fly){
    let t=Math.max(0,Math.min(1,(now-fly.t)/920));let v=t*t*(3-2*t);
    const mix=(a,b)=>a+v*(b-a);
    let u=fly.from,w=fly.to;
    const d=mix(u.radius,w.radius)+Math.sin(Math.PI*t)*Math.min(90,fly.a.distanceTo(fly.b)*.42);
    let pos=new T.Spherical(d,mix(u.phi,w.phi),mix(u.theta,w.theta));
    controls.target.lerpVectors(fly.a,fly.b,v);
    camera.position.setFromSpherical(pos).add(controls.target);
    if(t>=1){fly=null;shadowDirty=true}
  }
  if(spin&&!held){
    const v=camera.position.clone().sub(controls.target).applyAxisAngle(new T.Vector3(0,1,0),-.118*dt);
    camera.position.copy(controls.target).add(v);
  }
  let moving,dist;
  if(walking()){
    moving=walker.step(dt);dist=0;
    if(sun.target.position.distanceTo(camera.position)>12.4)shadowDirty=true;
    camera.near=.103;
  }else{
    const prev=controls.target.clone();
  controls.target.clamp(new T.Vector3(-263,.01,-269),new T.Vector3(310,85,28));
  camera.position.add(controls.target).sub(prev);
    const shifted=controls.update(),driving=keys.step(now);
    moving=shifted||driving;dist=controls.getDistance();
    if(driving&&dist<243&&sun.target.position.distanceTo(controls.target)>14)shadowDirty=true;


    camera.near=Math.max(.089,dist*.022);
  }
  const cityOn=city?.enabled===true;
  if(cityOn)city.sync();
  doc.body.classList.toggle('detail',cityOn||walking()||dist<455||current<0||spin);
  camera.far=cityOn?dist+6050:Math.max(1150,dist+781);camera.updateProjectionMatrix();
  scene.fog.near=dist+212;scene.fog.far=dist+(cityOn?1550:1050);
  if(foliage?.(camera,$('trees').checked&&$('leafDetail').checked,$('west').checked))shadowDirty=true;
  if(shadowDirty){
    const useFrame=dist<243;
    const radius=useFrame?Math.min(239,Math.max(57,dist*1.2)):348;
    const center=walking()?walker.center:useFrame?controls.target.clone():V(22,116,4);
    let dv=center.clone().sub(sun.target.position);
    sun.position.add(dv);sun.target.position.copy(center);
    const ca=sun.shadow.camera;
    ca.left=ca.bottom=-radius;ca.right=ca.top=radius;ca.updateProjectionMatrix();
    sun.shadow.normalBias=useFrame?.019:.111;
    sun.shadow.bias=useFrame?-.0000115:-.000053;
    sun.shadow.needsUpdate=true;renderer.shadowMap.needsUpdate=true;shadowDirty=false;
  }
  const dynamic={moving:!!(fly||spin||moving||held)};
  reflect?.(dynamic);
  facade?.(dynamic);
  renderer.render(scene,camera);
  if(verifyKeys)$('world').dataset.rig=JSON.stringify([camera.position.toArray(),controls.target.toArray(),keys.active]);
  north();placeLabels();ruler?.paint();
  if(fly||spin||moving)request();
}
function envMap(){
  let w=256,h=128;let data=new Uint8Array(w*h*4);
  for(let i=0;i<h;i++)for(let j=0;j<w;j++){
    let lat=i/h,a=j/w;
    let sky=new T.Color(0x678eaf).lerp(new T.Color(0xffffff),Math.max(0,1-Math.abs(lat-.5)*2.14));
    if(lat<.5)sky.setRGB(.25,.258,.232).lerp(new T.Color(0xa4b5a8),lat*1.93);
    if(lat>=.5&&lat<.532+.013*Math.sin(a*256)+.006*Math.cos(a*546))sky.multiplyScalar(.43);
    const q=(i*w+j)*4;
    data[q]=Math.min(255,sky.r*255);data[q+1]=Math.min(255,sky.g*255);data[q+2]=Math.min(255,sky.b*255);data[q+3]=255;
  }
  const tex=new T.DataTexture(data,w,h,T.RGBAFormat);
  tex.mapping=T.EquirectangularReflectionMapping;tex.needsUpdate=true;
  return tex;
}
function base(pts){
  let shape=new T.Shape(pts.slice(0,-1).map(([x,y])=>new T.Vector2(x,y)));
  const geo=new T.ExtrudeGeometry(shape,{depth:4.12,bevelEnabled:false});
  geo.rotateX(-Math.PI/2);geo.translate(0,-4.38,0);
  const mat=new T.MeshStandardMaterial({color:0xb1a998,roughness:.81});
  const ob=new T.Mesh(geo,mat);ob.castShadow=true;ob.receiveShadow=true;scene.add(ob);
  return ob;
}
function resize(){
  if(!camera||!renderer)return;
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(Math.max(1.38,devicePixelRatio),2,3260/innerWidth,2420/innerHeight));
  renderer.setSize(innerWidth,innerHeight);
  if(walking()){request();return}
  if(root&&current>=0&&!held)view(current,false);
  else if(root&&focused>=0&&!held)focusLocation(focused,false);
  request();
}
function panel(k,open){
  $(k).hidden=!open;
  if(k==='solarBox'){$('solarBtn').setAttribute('aria-expanded',String(!!open));return}
  if(open)panel('solarBox',false);
  pressed(k==='about'?'infoBtn':'layerBtn',open);
}
function init(){
  renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:false});
  gl=renderer.getContext();
  renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.023;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;
  $('world').append(renderer.domElement);
  scene=new T.Scene();scene.fog=new T.Fog(0xdce9f0,670,1640);
  camera=new T.PerspectiveCamera(36,innerWidth/innerHeight,.14,3200);
  camera.position.copy(V(21,-350,300));
  controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;
  controls.dampingFactor=.146;controls.minDistance=3.33;controls.maxDistance=2800;controls.minPolarAngle=.00043;controls.maxPolarAngle=1.558;
  controls.screenSpacePanning=true;controls.zoomSpeed=1.12;controls.rotateSpeed=.48;controls.panSpeed=.74;
  controls.target.copy(V(20,118,4));controls.update();
  keys=cameraKeys({camera,controls,lower:V(-263,269,.01),upper:V(310,-28,85),plan:()=>false,
    allowed:()=>controls.enabled&&inputsReady&&!loading&&!walking()&&$('viewer').hidden&&!$('take').open&&!exportBusy,
    begin:()=>{stop();hideCards();setInfo(-1);delete $('world').dataset.fromFrame},
    request,finish:()=>{shadowDirty=true}});
  controls.addEventListener('change',request);
  controls.addEventListener('start',()=>{held=true;stop();panel('layers',false);panel('about',false);request()});
  controls.addEventListener('end',()=>{held=false;shadowDirty=true;setInfo(-1);request()});
  sky=new T.HemisphereLight(0xe9f3ff,0xa69879,1.34);scene.add(sky);
  sun=new T.DirectionalLight(0xfff6da,3.36);sun.castShadow=true;
  let res=Math.min(renderer.capabilities.maxTextureSize,matchMedia('(pointer:coarse)').matches?2048:4096);
  sun.shadow.mapSize.set(res,res);sun.shadow.camera.near=32;sun.shadow.camera.far=1050;sun.shadow.radius=2.2;
  sun.target.position.copy(V(22,117,4));scene.add(sun);scene.add(sun.target);
  shadowPlane=new T.Mesh(new T.PlaneGeometry(980,751),new T.ShadowMaterial({color:0x304359,opacity:.16}));
  shadowPlane.position.set(20,-4.42,-117);shadowPlane.rotation.x=-Math.PI/2;shadowPlane.receiveShadow=true;scene.add(shadowPlane);
  worldBase=base(mapData.main);westBase=base(mapData.west);
  scene.environment=envMap();lighting(false);resize();
  addEventListener('resize',resize);
  renderer.domElement.addEventListener('dblclick',e=>{
    if(!root||walking()||ruler?.active)return;
    let ray=new T.Raycaster();ray.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),camera);
    const hits=ray.intersectObjects(pickables,false).filter(z=>z.object.visible&&(!z.object.parent||z.object.parent.visible));
    if(!hits.length)return;
    let point=hits[0].point;stop();setInfo(-1);
    const d=T.MathUtils.clamp(controls.getDistance()*.45,12,135);
    const w=2*Math.tan(camera.fov*Math.PI/360)*d;
    setView([point.x,-point.z,Math.max(1,point.y)],controls.getAzimuthalAngle()*180/Math.PI,Math.max(23,90-controls.getPolarAngle()*180/Math.PI),w*camera.aspect,w);
  });
  renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();toast('显存暂时不足，可先查看渲染图集',4400)});
  renderer.domElement.addEventListener('webglcontextrestored',()=>{shadowDirty=true;request()});
}
function bind(){
  paths.forEach((p,i)=>{
    let b=doc.createElement('button');b.textContent=p[0];b.title=p[1];b.onclick=()=>view(i);$('dock').append(b);
  });
  on('compass',()=>view(7));on('plus',()=>zoom(.735));on('minus',()=>zoom(1.36));
  on('walk',toggleWalk);
  on('home',()=>{view(0);panel('layers',false);panel('about',false)});
  on('sun',()=>lighting(false));on('eve',()=>lighting(true));on('solarBtn',solarOpen);
  on('exportView',()=>capture?.open());
  for(const b of doc.querySelectorAll('[data-date]'))b.onclick=()=>{$('solarDate').value='2026-'+b.dataset.date;solarUpdate()};
  $('solarTime').oninput=solarUpdate;
  $('solarDate').onchange=solarUpdate;
  on('layerBtn',()=>{panel('layers',$('layers').hidden);panel('about',false)});
  on('infoBtn',()=>{panel('about',$('about').hidden);panel('layers',false)});
  on('spin',()=>toggleSpin(!spin));
  on('marks',()=>{showMarks=!showMarks;$('labels').hidden=!showMarks;pressed('marks',showMarks);request()});
  for(let k of ['trees','west','roof','shade','city','reflect','leafDetail','windowDetail'])$(k).onchange=()=>{
    if(root)visibility();
    if(customSun&&k==='shade')solarUpdate();
    if(k==='west'&&(current===0||current===8&&!$('west').checked))view(0,true);
    if(k==='roof'&&!$('roof').checked)toast('球场膜顶已隐藏');
  };
  on('full',async()=>{
    try{if(!doc.fullscreenElement)await doc.documentElement.requestFullscreen();else await doc.exitFullscreen()}
    catch(e){toast('浏览器未启用全屏，可按 F11')}
  });
  doc.querySelectorAll('[data-close]').forEach(e=>{e.onclick=()=>panel(e.dataset.close,false)});
  addEventListener('keydown',e=>{
    if(e.ctrlKey||e.metaKey||e.altKey||$('take').open)return;
    if(!$('viewer').hidden){
      if(e.key==='Escape')gallery(false);
      if(e.code==='KeyC'&&!e.repeat&&frameCompare){if(frameCompare.active)frameCompare.deactivate();else frameCompare.activate()}
      if(e.code==='KeyO'&&!e.repeat)frameCompare?.orbit();
      if(e.key==='ArrowRight')photo(lastPic+1);
      if(e.key==='ArrowLeft')photo(lastPic-1);
      return;
    }
    if(e.key==='Escape'){
      const open=!$('layers').hidden||!$('about').hidden||!$('solarBox').hidden;
      keys?.clear();walker?.clearKeys();hideCards();stop();
      if(!open&&ruler?.active){ruler.toggle(false);return}
      if(!open&&walking()){
        if(walker.expanded)walker.hideMap();else leaveWalk()
      }
      return;
    }
    if(!inputsReady||e.isComposing||e.defaultPrevented||e.target.closest?.('input:not([type=checkbox]),select,textarea,[contenteditable=true]'))return;
    if(e.code==='KeyM'&&!e.repeat&&!walking()){e.preventDefault();ruler?.toggle();return}
    if(ruler?.active&&e.code==='Backspace'){e.preventDefault();ruler.undo();return}
    if(e.code==='KeyB'&&!e.repeat){e.preventDefault();capture?.open();return}
    if(e.code==='KeyF'&&!e.repeat){e.preventDefault();toggleWalk();return}
    if(walker?.key(e)||keys?.key(e))return;
    if(!walking()&&e.code==='KeyL'&&!e.repeat)solarOpen();
    if(e.key==='p'||e.key==='P')snapshot();
    if(e.key==='r'||e.key==='R')view(0);
    if(e.key==='n'||e.key==='N')view(7);
    if(e.key>='1'&&e.key<='9'&&e.key.length===1)view(+e.key-1);
    if(e.key==='+'||e.key==='=')zoom(.74);
    if(e.key==='-')zoom(1.35);
  });
  tagSpots();
}
__FRAME_BRIDGE__
function photo(index){
  if(!lightbox.length)return;
  lastPic=(index+lightbox.length)%lightbox.length;
  const item=lightbox[lastPic];
  $('picture').src=item.data;$('picture').alt=item.name;
  frameCompare?.picture(item);
  $('picNum').textContent=String(lastPic+1).padStart(2,'0')+' / '+String(lightbox.length).padStart(2,'0');
  $('picTitle').textContent=item.name;
  $('picDraw').href='__PLATE_PAGE__#'+item.key;
  $('picLink').href=item.file;$('picLink').hidden=!item.file;
  [...$('thumbs').children].forEach((b,i)=>{b.classList.toggle('active',i===lastPic)});
  $('thumbs').children[lastPic]?.scrollIntoView({block:'nearest',inline:'center'});
}
function gallery(flag){
  if(!flag)frameCompare?.deactivate();
  $('viewer').hidden=!flag;
  if(flag){
    keys?.clear();toggleSpin(false);walker?.clearKeys();
    if(!$('thumbs').children.length)lightbox.forEach((item,i)=>{
      const b=doc.createElement('button');b.title=item.name;b.ariaLabel=item.name;
      const img=doc.createElement('img');img.alt=item.name;img.src=item.thumb;b.append(img);
      b.onclick=()=>photo(i);$('thumbs').append(b);
    });
    photo(lastPic);$('closePic').focus();
  }else if(!inputsReady&&loading){$('loader').classList.add('show')}
  else{$('photos').focus();request()}
}
function bindPhotos(){
  on('photos',()=>gallery(true));on('closePic',()=>gallery(false));
  on('prevPic',()=>photo(lastPic-1));on('nextPic',()=>photo(lastPic+1));
  on('failPics',()=>{$('loader').classList.remove('show');gallery(true)});
  let startX;
  $('stage').ontouchstart=e=>startX=e.touches[0].clientX;
  $('stage').ontouchend=e=>{if(frameCompare?.active)return;let dx=e.changedTouches[0].clientX-startX;if(Math.abs(dx)>61)photo(lastPic-Math.sign(dx))};
}
function loadProgress(t,s){$('progress').style.width=t+'%';$('loadingText').textContent=s}
function breathe(){return new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))}
async function boot(){
  bindPhotos();
  try {
    bind();init();loadProgress(16,'正在读取校园模型');await breathe();
    let text=$('binary').textContent.trim();
    let bytes;
    if(Uint8Array.fromBase64)bytes=Uint8Array.fromBase64(text);
    else {let raw=atob(text);bytes=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i)}
    $('binary').remove();text='';
    const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    bytes=null;
    let data=decodeOrbit(await new Response(stream).arrayBuffer());
    loadProgress(43,'正在展开建筑与场地');await breathe();
    let asset=await new GLTFLoader().parseAsync(data,'');
    root=asset.scene;data=null;
    loadProgress(71,'正在准备植被与光照');await breathe();
    scene.add(root);
    await prepareVolume(scene,'__GRID__',__BULBS__);
    try{probes=await reflectionProbes(__PROBES__)}catch(err){console.warn('使用基础环境光')}
    await prepareMetals(__LOCAL_PROBES__);
    const walls=await bindWindows(root,'__ROOM_ATLAS__');
    facade=facadeMirror(renderer,scene,camera,walls);
    let instanced=0;
    for(const zone of root.children){
      let id=zone.userData.zone;
      if(id===14)westParts.push(zone);
      let batchCount=0;
      if(zone.userData.kind==='plant')allTrees.push(zone);
      zone.traverse(ob=>{
        if(!ob.isMesh)return;
        let mat=ob.material;
        if(ob.isInstancedMesh){batchCount=Math.max(batchCount,ob.count);ob.computeBoundingSphere()}
        else pickables.push(ob);
        ob.castShadow=mat.name!=='clear'&&mat.name!=='water';
        ob.receiveShadow=mat.name!=='clear';
        if(mat.name==='twigs'){mat.alphaToCoverage=true;mat.alphaTest=.39}
        if(mat.name==='water'){
          mat.roughness=.148;mat.metalness=.17;mat.envMapIntensity=1.08;
          mat.emissive.set(0x1e3f3d);mat.emissiveIntensity=.37;
        }
        prepare(mat);
        if(mat.map)mat.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
        if(mat.name==='canopy')roofParts.push(ob);
      });
      instanced+=batchCount;
    }
    reflections(probes);
    if(!instanced)throw Error('No plant instances available');
    installFountain(root,glow);
    reflect=makeReflector(renderer,scene,camera,root);
    foliage=await prepareCanopy(scene,allTrees,sun);
    walker=await makeWalker(__WALK_META__,camera,renderer.domElement,request,walkPosition,toast,hideCards,leaveWalk,await gunzip('walkBinary'));
    try{
      ruler=makeRuler({db:__RULER_DATA__,camera,canvas:renderer.domElement,pickables,stop,hideCards,toast,request,visibility,walking,snapshot});
    }catch(err){console.error(err);$('meter').hidden=true}
    capture=captureKit({camera,renderer,scene,controls,walker,stop,hideCards:()=>{ruler?.toggle(false);hideCards()},lighting,solarUpdate,walking,enterWalk,leaveWalk,
      solar:()=>customSun?{light:'solar',date:$('solarDate').value,minute:+$('solarTime').value}:{light:isGold?'gold':'clear'},
      snapshot,visibility,update(now){
        if(tickId){cancelAnimationFrame(tickId);tickId=0}
        if(!walking()){controls.enableDamping=false;controls.update();controls.enableDamping=true}
        if(tickId){cancelAnimationFrame(tickId);tickId=0}
        update(now)
      },request,setInfo,tourTarget,toast,colors:backgroundColors,ready:()=>inputsReady&&!loading&&!exportBusy});
    frameCompare=comparison({paint:paintFrame,preload:readyShot,enter:orbitAt});
    const hashKey=()=>location.hash.slice(1).replace(/-dusk$/,'');
    const startIndex=hashKey()==='west'?8:route.indexOf(hashKey());
    if(location.hash.endsWith('-dusk'))lighting(true);
    visibility();view(startIndex<0?0:startIndex,false);loadProgress(88,'正在生成阴影');
    await breathe();
    if(renderer.compileAsync)await renderer.compileAsync(scene,camera);
    loading=false;inputsReady=true;update(performance.now());loadProgress(100,'已就绪');
    $('world').dataset.plants=String(instanced);
    await breathe();
    $('loader').classList.remove('show');
    $('world').dataset.ready='yes';
    let revision=0;
    function focusHash(event){
      const id=++revision;
      const key=hashKey(),m=key.match(/^place-(\d+)$/);
      if(key.startsWith('site-')){
        const guide=siteViews.find(q=>q.key===key);
        if(guide){
          if(!$('viewer').hidden)gallery(false);
          readyShot(guide.shot).then(()=>{
            if(id!==revision||key!==hashKey())return;
            orbitAt(guide);
            if(location.hash.endsWith('-dusk'))lighting(true);
          }).catch(e=>{console.error(e);toast('近景载入失败，可从底部切换分区')});
          return;
        }
      }
      if(key.startsWith('lens-')){
        const ix=lightbox.findIndex(q=>q.key===key.slice(5));
        if(ix>=0){lastPic=ix;gallery(true);frameCompare.activate();return}
      }
      if(!$('viewer').hidden)gallery(false);
      lighting(location.hash.endsWith('-dusk'));
      if(key==='walk'||key.startsWith('walk-'))enterWalk(key.slice(5)||'hero');
      else if(key==='reading'){
        enterWalk('dorm');
        if(walker.recall([-8.0625,175.8125,1.69],1.9,.34,camera.aspect<.82?78:54)){
          toast('林下书亭 · 沿台阶走近借阅柜',2100)
        }
      }
      else if(key==='measure'){view(7,!!event);ruler?.toggle(true)}
      else if(m&&markers[+m[1]-1])focusLocation(+m[1]-1,!!event);
      else if(event&&key==='west')view(8,true);
      else if(event&&route.includes(key))view(route.indexOf(key),true);
    }
    addEventListener('hashchange',focusHash);
    focusHash();
  }catch(error){
    console.error(error);$('world').dataset.ready='error';
    loadProgress(0,'三维视图需要 WebGL 2 和新版浏览器。可改用 Edge 或 Chrome 打开，或先查看图集。');
    $('failPics').hidden=false;
  }
}
boot();
