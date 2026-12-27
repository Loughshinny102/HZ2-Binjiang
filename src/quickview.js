// SPDX-License-Identifier: GPL-3.0-or-later
import * as T from 'three';
import {cameraKeys} from './camera_keys.js';
import {makeWalker} from './stroll.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

const $ = id => document.getElementById(id);
const spec = JSON.parse($('spec').textContent);
const {stops,bases,fields,walk,stations,planEye} = JSON.parse($('locations').textContent);
const root = $('world');
const nextPaint = () => new Promise(resolve => requestAnimationFrame(resolve));
const progress = (percent, text) => { $('progress').value = percent; $('loading').textContent = text };
const V = (e,n,u) => new T.Vector3(e,u,-n);
const pivotFloor=V(-259,278,.06),pivotCeiling=V(306,-29,86);
const rad = Math.PI/180;
let parallel=false, planCam=null, visibleCam=null, opticalCam=null;
let lensRotation=null;
function useLens(xyz){
  lensRotation=xyz?.length===3
    ? new T.Quaternion(...xyz,Math.sqrt(1-xyz.reduce((s,a)=>s+a*a,0))) : null;
}
const objects=[], targets=[], options=['trees','roof','west','shade'];
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const verify = new URLSearchParams(location.search).has('verify');
let keys;
let renderer, cam, scene, control, sky, sun, plane, lights=[], materials=[], busy=true, frame=0;
let chosen=0, other=false, site='', gold=false, free=false, flying=null, shadow=true, stopped=false, refresh=0;
const bytes = node => {
  const body=node.textContent;
  node.remove();
  if(Uint8Array.fromBase64) return Uint8Array.fromBase64(body);
  const raw=atob(body);
  const data=new Uint8Array(raw.length);
  for(let i=0;i<data.length;i++) data[i]=raw.charCodeAt(i);
  return data;
};

async function bitmap(node,type) {
  const uri=URL.createObjectURL(new Blob([bytes(node)],{type}));
  const img=new Image();
  try{ img.src=uri; await img.decode(); return img }
  finally{ URL.revokeObjectURL(uri) }
}

async function skyMap(node, late) {
  const img=await bitmap(node,'image/jpeg');
  const drawing=document.createElement('canvas');
  drawing.width=2048; drawing.height=1024;
  const ctx=drawing.getContext('2d',{alpha:false});
  ctx.drawImage(img,0,0,2048,512);
  const mist=ctx.createLinearGradient(0,436,0,1024);
  mist.addColorStop(0,late?'#fff0de00':'#effaff00');
  mist.addColorStop(.128,late?'#f8eadd':'#eff6f9');
  mist.addColorStop(.66,late?'#ebdfd4':'#e1eaf0');
  mist.addColorStop(1,late?'#d4c4b5':'#bdd3df');
  ctx.fillStyle=mist; ctx.fillRect(0,436,2048,588);
  const tex=new T.CanvasTexture(drawing);
  tex.colorSpace=T.SRGBColorSpace; tex.mapping=T.EquirectangularReflectionMapping;
  return tex;
}

// Per-site paint integration and ripples are shared with the full tour.
const lanes=__HZ2_STRIPES__;
const ripples=__HZ2_RIPPLES__;
const glazeDay={value:0};
function siteMaterial(mat,k){
  if(!['water','tile_asphalt_track','glass','blueglass'].includes(k))return;
  mat.customProgramCacheKey=()=>'site-'+k;
  mat.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec3 vSite;\n'+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nvSite=position;\n');
    shader.fragmentShader='varying vec3 vSite;\n'+shader.fragmentShader;
    if(k==='tile_asphalt_track'){
      shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>',
        '#include <color_fragment>\n'+lanes);
    }else if(k==='water'){
      shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>',
        '#include <normal_fragment_maps>\n'+ripples);
    }else{
      shader.uniforms.lateLight=glazeDay;
      shader.fragmentShader='uniform float lateLight;\n'+shader.fragmentShader;
      shader.fragmentShader=shader.fragmentShader.replace('#include <emissivemap_fragment>',
        '#include <emissivemap_fragment>\n'+
        'vec3 towards=normalize(cameraPosition-vSite);\n'+
        'float reflection=1.-smoothstep(-.42,.38,towards.y);\n'+
        'float upper=.55+.45*smoothstep(2.,20.,vSite.y);\n'+
        'vec3 windowLight=mix(vec3(.066,.118,.17),vec3(.152,.092,.061),lateLight);\n'+
        'totalEmissiveRadiance+=windowLight*(.155+.72*reflection)*upper;\n');
    }
  };
}

// Static ambient contact beneath each campus outline. Draw only once.
// Shadow radii are expressed in metres independently of the display resolution.
function grounding(points,west){
  const paper=document.createElement('canvas');
  paper.width=1536;paper.height=1024;
  const ctx=paper.getContext('2d');
  const midX=23,midY=120;
  ctx.fillStyle='white';
  ctx.beginPath();
  points.forEach(([x,y],i)=>{
    const u=2*(x-midX+384)-paper.width, v=2*(256-(y-midY));
    if(i)ctx.lineTo(u,v);else ctx.moveTo(u,v);
  });
  ctx.closePath();
  for(const [blur,power,delta] of [[16,.16,7],[4,.22,2],[1,.16,.6]]){
    ctx.shadowOffsetX=paper.width;
    ctx.shadowOffsetY=2*delta;
    ctx.shadowBlur=2*blur;
    ctx.shadowColor='rgba(255,255,255,'+power+')';
    ctx.fill();
  }
  const mat=new T.MeshBasicMaterial({color:0x263e53,map:new T.CanvasTexture(paper),
    transparent:true,depthWrite:false,toneMapped:false});
  const ob=new T.Mesh(new T.PlaneGeometry(768,512),mat);
  ob.rotation.x=-Math.PI/2;
  ob.position.copy(V(midX,midY,-4.43));
  ob.renderOrder=1;
  scene.add(ob);objects.push({ob,west,ground:true});
}

async function readMaterials() {
  const tex=await Promise.all([...document.querySelectorAll('script.map')].map(async(node,i)=>{
    const map=new T.Texture(await bitmap(node,spec.textures[i]));
    map.wrapS=map.wrapT=T.RepeatWrapping;
    map.colorSpace=T.SRGBColorSpace; map.flipY=false;
    map.anisotropy=Math.min(6,renderer.capabilities.getMaxAnisotropy());
    map.needsUpdate=true;
    return map;
  }));
  return spec.materials.map(m=>{
    const mat=new T.MeshStandardMaterial({
      name:m.name, color:new T.Color().fromArray(m.base), vertexColors:true,
      map:m.texture===null?null:tex[m.texture], roughness:m.roughness,
      metalness:m.metalness, side:m.both?T.DoubleSide:T.FrontSide,
      transparent:m.alpha==='BLEND', opacity:m.base[3], depthWrite:m.alpha!=='BLEND',
      alphaTest:m.alpha==='MASK'?m.cutoff:0, emissive:new T.Color().fromArray(m.emissive)
    });
    if(m.name==='twigs'){ mat.alphaToCoverage=true; mat.alphaTest=.39 }
    if(m.name==='water'){ mat.roughness=.12; mat.metalness=.27; mat.emissive.set(0x153233); mat.emissiveIntensity=.24 }
    if(m.name==='chrome'){ mat.roughness=.1; mat.envMapIntensity=1.75 }
    if(m.name==='glass'||m.name==='blueglass'){ mat.roughness=.16; mat.envMapIntensity=1.28 }
    siteMaterial(mat,m.name);
    return mat;
  });
}

// Decode one batch at a time. Never inflate the whole GLB into a second buffer.
async function inflate(node) {
  const stream=new Blob([bytes(node)]).stream().pipeThrough(new DecompressionStream('gzip'));
  return await new Response(stream).arrayBuffer();
}
async function geometry(node, fields, expected) {
  const raw=new Uint8Array(await inflate(node));
  const geo=new T.BufferGeometry();
  let cursor=0;
  const check=[];
  for(let j=0;j<fields.length;j++){
    const [kind,item,count,k]=fields[j], step=item*k, n=step*count;
    if(cursor+n>raw.length) throw Error('Truncated model block');
    const dest=new Uint8Array(n);
    if(kind===0){
      dest.set(raw.subarray(cursor,cursor+n));
      cursor+=n;
    }else{
      for(let b=0;b<step;b++){
        let total=0;
        if(kind===2) for(let p=b;p<n;p+=step) dest[p]=total=(total+raw[cursor++])&255;
        else for(let p=b;p<n;p+=step) dest[p]=raw[cursor++];
      }
      if(kind===3){
        const a=item===2?new Uint16Array(dest.buffer):new Uint32Array(dest.buffer);
        for(let i=k;i<a.length;i++)a[i]+=a[i-k];
      }
    }
    const last=j===fields.length-1;
    const C=last?(item===2?Uint16Array:Uint32Array):(item===1?Uint8Array:Float32Array);
    const attr=new T.BufferAttribute(new C(dest.buffer),k,!last&&item===1);
    if(last)geo.setIndex(attr);
    else geo.setAttribute(['position','normal','color','uv'][j],attr);
    if(verify)check.push(dest);
  }
  if(cursor!==raw.length)throw Error('Extra bytes after model block');
  if(verify){
    const hash=await crypto.subtle.digest('SHA-256',await new Blob(check).arrayBuffer());
    const hex=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,'0')).join('');
    if(hex!==expected)throw Error('Model block checksum mismatch');
  }
  geo.computeBoundingSphere();
  return geo;
}

async function campus() {
  const pats=[...document.querySelectorAll('script.xs')];
  let plants=0,triangles=0,rendered=0;
  const groups=spec.meshes.map(items=>items.map(([zone,count,tree])=>{
    if(!tree)return {zone,count};
    const f=new Float32Array(bytes(pats.shift()).buffer);
    if(f.length!==10*count)throw Error('Instance count mismatch');
    const x=new T.Vector3(),q=new T.Quaternion(),s=new T.Vector3(),list=[];
    for(let i=0;i<count;i++){
      const j=10*i;
      list.push(new T.Matrix4().compose(x.fromArray(f,j),q.fromArray(f,j+3).normalize(),s.fromArray(f,j+7)));
    }
    plants+=count;
    return {zone,count,list};
  }));
  const chunks=[...document.querySelectorAll('script.shape')];
  if(chunks.length!==spec.batches.length||pats.length)throw Error('Expected all mesh blocks');
  let last=performance.now();
  for(let i=0;i<chunks.length;i++){
    const [mesh,m,shape,digest]=spec.batches[i];
    const geo=await geometry(chunks[i],shape,digest);
    const mat=materials[m], n=geo.index.count/3;
    triangles+=n;
    for(const {zone,count,list} of groups[mesh]){
      const ob=list?new T.InstancedMesh(geo,mat,count):new T.Mesh(geo,mat);
      if(list){ list.forEach((x,i)=>ob.setMatrixAt(i,x)); ob.computeBoundingSphere() }
      else targets.push(ob);
      ob.castShadow=mat.name!=='clear'&&mat.name!=='water';
      ob.receiveShadow=mat.name!=='clear';
      rendered+=n*count;
      objects.push({ob,west:zone===14,tree:!!list,roof:mat.name==='canopy'});
      scene.add(ob);
    }
    if(performance.now()-last>68){
      progress(54+Math.floor(36*(i+1)/chunks.length),'正在展开建筑、树木与场地');
      await nextPaint();
      last=performance.now();
    }
  }
  if(triangles!==spec.triangles||rendered!==spec.rendered||plants!==spec.trees)throw Error('Inconsistent model');
  Object.assign(root.dataset,{triangles,rendered,plants,verified:verify?chunks.length:0});
  $('statistics').textContent='模型包括 '+spec.zones+' 个分区和 '+plants.toLocaleString('zh-CN')+' 株植物。浏览器直接从同一份 GLB 还原网格与贴图。';
}

function start(){
  renderer=new T.WebGLRenderer({antialias:true,alpha:false});
  renderer.toneMapping=T.ACESFilmicToneMapping;
  renderer.toneMappingExposure=1.025;
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFSoftShadowMap;
  renderer.shadowMap.autoUpdate=false;
  root.append(renderer.domElement);
  scene=new T.Scene(); scene.fog=new T.Fog(0xd5e4ec,480,1520);
  cam=new T.PerspectiveCamera(36,innerWidth/innerHeight,.1,3400);
  opticalCam=new T.PerspectiveCamera();
  planCam=new T.OrthographicCamera(-1,1,1,-1,.01,3300);
  visibleCam=cam;
  cam.position.copy(V(70,-245,295));
  control=new OrbitControls(cam,renderer.domElement);
  control.target.copy(V(33,118,9));
  control.minDistance=3;control.maxDistance=2400;
  control.minPolarAngle=.0003;control.maxPolarAngle=2.48;
  control.rotateSpeed=.54;control.zoomSpeed=1.22;control.panSpeed=.8;
  control.enableDamping=!reduced;control.dampingFactor=.185;
  control.enabled=false;control.update();
  keys=cameraKeys({camera:cam,controls:control,lower:pivotFloor,upper:pivotCeiling,
    plan:()=>parallel,
    allowed:()=>control.enabled&&!busy&&!stopped&&!document.querySelector('dialog[open]'),
    begin:()=>{manual();closeOptions()},request,finish:()=>{shadow=true}});

  control.addEventListener('change',request);
  control.addEventListener('start',()=>{manual();closeOptions()});
  control.addEventListener('end',()=>{shadow=true;request()});
  sky=new T.HemisphereLight(0xf1f7ff,0xa59576,1.37);scene.add(sky);
  sun=new T.DirectionalLight(0xfff6e3,3.32);sun.castShadow=true;
  const size=Math.min(renderer.capabilities.maxTextureSize,
    matchMedia('(pointer:coarse)').matches||innerWidth<860?2048:4096);
  sun.shadow.mapSize.set(size,size);sun.shadow.camera.near=32;sun.shadow.camera.far=1150;sun.shadow.radius=2;
  sun.target.position.copy(V(22,117,4));scene.add(sun,sun.target);
  plane=new T.Mesh(new T.PlaneGeometry(1300,980),new T.ShadowMaterial({color:0x385063,opacity:.19}));
  plane.position.copy(V(19,115,-4.44));plane.rotation.x=-Math.PI/2;plane.receiveShadow=true;scene.add(plane);
  bases.forEach((pts,i)=>{
    grounding(pts,i===1);
    const outline=new T.Shape(pts.map(([x,y])=>new T.Vector2(x,y)));
    const geo=new T.ExtrudeGeometry(outline,{depth:4.12,bevelEnabled:false});
    geo.rotateX(-Math.PI/2);geo.translate(0,-4.38,0);
    const ob=new T.Mesh(geo,new T.MeshStandardMaterial({color:0xbcb8b2,roughness:.84}));
    ob.castShadow=ob.receiveShadow=true;scene.add(ob);objects.push({ob,west:i===1});
  });
  renderer.domElement.addEventListener('dblclick',e=>focus(e.clientX,e.clientY));
  renderer.domElement.addEventListener('webglcontextlost',e=>{
    e.preventDefault(); stopped=true; keys?.clear();walker?.clearKeys();$('loadScreen').hidden=false;
    progress(0,'图形资源暂时不足。请等待浏览器恢复或重新打开。');
  });
  renderer.domElement.addEventListener('webglcontextrestored',()=>{
    if(busy){location.reload();return}
    stopped=false;shadow=true;$('loadScreen').hidden=true;request();
  });
  resize();addEventListener('resize',resize);
}

// The same sampled ground, station picker and touch joystick as in the
// full offline viewer. Preserve the orbit across a temporary walk.
let walker=null, orbitPose=null, groundStation='', stepStart=0, toastTimer=0;
const ground=JSON.parse($('groundData').textContent);
const groundNames=new Set(ground.stops.map(row=>row.key));
function walking(){return walker?.active===true}
function footHint(text,duration=2400){
  const el=$('footToast');clearTimeout(toastTimer);
  el.textContent=text;el.hidden=!text;
  if(text)toastTimer=setTimeout(()=>el.hidden=true,duration);
}
function groundAngles(){
  const look=cam.getWorldDirection(new T.Vector3());
  return [Math.atan2(look.x,-look.z)/rad,Math.atan2(look.y,Math.hypot(look.x,look.z))/rad,cam.fov];
}
function groundPick(key){
  groundStation=key;
  // The ground mask represents the visible old west campus.
  if(key==='westpond'&&!$('west').checked){$('west').checked=true;layers()}
}
function stepOnGround(now){
  const dt=stepStart?Math.max(0,(now-stepStart)*.001):1/60;
  stepStart=now;
  const moving=walker.step(dt);
  if(!moving)stepStart=0;
  cam.getWorldDirection(control.target).multiplyScalar(8).add(cam.position);
  if(sun.target.position.distanceTo(cam.position)>12)shadow=true;
  return moving;
}
function enterGround(key='',pose=null,announce=true){
  if(!root.dataset.key)go(0,false,false,false);
  keys.clear();closeOptions();
  if(!walking()){
    if(flying){
      flying=null;
      manual();
    }
    untween();
    const current=site?'site-'+site:stops[chosen][other?5:0];
    const eye=cam.position;
    const [az,el,fov]=groundAngles();
    if(!key&&!pose&&free&&!parallel&&eye.y<6&&walker.readyAt(eye.x,-eye.z)){
      // Preserve the viewing direction when stepping out of a 360° photo.
      pose=[eye.x,-eye.z,az,T.MathUtils.clamp(el,-82,82),T.MathUtils.clamp(fov,32,86)];
    }
    if(!key)key=!free&&site==='westcourt'?'westpond':free?
      walker.startAt(eye.y<12?eye.x:control.target.x,eye.y<12?-eye.z:-control.target.z):walk[current];
    if(!groundNames.has(key))key='hero';
    orbitPose={eye:cam.position.clone(),aim:control.target.clone(),lensRotation,
      parallel,sharedView,fov:cam.fov,key:root.dataset.key};
    control.enabled=false;
    sharedView=true;parallel=false;useLens(null);
    document.body.classList.add('walking');
    $('foot').setAttribute('aria-pressed','true');
    root.dataset.key='walking';
    offsetView();
    walker.enter(key);
  }else if(key)walker.jump(key,false);
  if(pose){
    const [x,y,az,el,fov]=pose;
    walker.recall([x,y],az,el,fov);
  }
  stepStart=0;shadow=true;
  stepOnGround(performance.now());updateWalk();request();
  if(announce){
    mark(encode().slice(1));
    footHint(matchMedia('(pointer:coarse)').matches?'左下摇杆移动，拖动画面环顾':'WASD 行走　拖动环顾　Shift 快走　Esc 返回');
  }
}
function leaveGround(update=true){
  if(!walking())return;
  walker.leave();
  footHint('');closeOptions();
  document.body.classList.remove('walking');
  $('foot').setAttribute('aria-pressed','false');
  const pose=orbitPose;orbitPose=null;stepStart=0;
  parallel=pose.parallel;lensRotation=pose.lensRotation;sharedView=pose.sharedView;
  root.dataset.key=pose.key;
  cam.position.copy(pose.eye);cam.fov=pose.fov;
  control.target.copy(pose.aim);
  control.enabled=true;
  offsetView();
  if(!free){
    go(chosen,other,false,update,site);
  }else{
    control.update();shadow=true;updateWalk();request();
    if(update)mark(encode().slice(1));
  }
}
function footToggle(){if(!busy&&walker){if(walking())leaveGround();else enterGround()}}
function readGround(key){
  if(key.startsWith('walk-')){
    const slug=key.slice(5).replace(/-gold$/,'');
    if(!groundNames.has(slug))return false;
    updateLight(key.endsWith('-gold'));
    enterGround(slug,null,false);return true;
  }
  if(key.length>138||!/^f=-?\d+(?:\.\d+)?(?:,-?\d+(?:\.\d+)?){5}$/.test(key))return false;
  const [x,y,az,el,fov,bits]=key.slice(2).split(',').map(Number);
  if(![x,y,az,el,fov,bits].every(Number.isFinite)||!Number.isInteger(bits)||bits<0||bits>31||
    Math.abs(az)>180||Math.abs(el)>85||fov<32||fov>86||!walker.readyAt(x,y))return false;
  options.forEach((k,i)=>$(k).checked=!!(bits&(1<<i)));
  layers();updateLight(!!(bits&16));
  enterGround('',[x,y,az,el,fov],false);
  return true;
}

const stationList=Object.entries(stations);
const walkLink=$('walk');
const bundled=walkLink?.dataset.walkLocal;
const walkBase=bundled||(location.protocol==='file:'
  ?'https://loughshinny102.github.io/HZ2-Binjiang/walk/':'./walk/');
if(bundled)$('walkNote').textContent='点击「360° 全景」在新标签页打开同包全景，支持日间和暮色。';
function nearStation(eye){
  // Three.js uses east, up, south. Camera tables store east, north, up.
  let key='skywalk',best=Infinity;
  if(eye.y>49)return key;
  for(const [name,[,e,n,u]] of stationList){
    const distance=(eye.x-e)**2+(-eye.z-n)**2+(eye.y-u)**2;
    if(distance<best){best=distance;key=name}
  }
  return key;
}
function returnLook(key){
  if(walking())return '@'+groundAngles().map(v=>Number(v.toFixed(3))).join(',');
  if(parallel||lensRotation||!free||!sharedView||cam.fov<25||cam.fov>102||Math.abs(control.getDistance()-8)>.01)return '';
  const [,e,n,u]=stations[key],a=cam.position,t=control.target;
  if(Math.hypot(a.x-e,-a.z-n,a.y-u)>1)return '';
  // A slight orbit can move the eye a few centimetres. Keep its orientation.
  const x=t.x-a.x,y=a.z-t.z,z=t.y-a.y;
  return '@'+[Math.atan2(x,y)/rad,Math.atan2(z,Math.hypot(x,y))/rad,cam.fov]
    .map(v=>Number(v.toFixed(3))).join(',');
}
function updateWalk(){
  if(!walkLink)return;
  const current=site?'site-'+site:stops[chosen][other?5:0];
  const key=walking()?groundStation:free?nearStation(cam.position):walk[current];
  const slug=key+(gold?'-dusk':'');
  const href=walkBase+'#'+slug+returnLook(key);
  if(walkLink.getAttribute('href')!==href)walkLink.setAttribute('href',href);
  if(walkLink.dataset.station===slug)return;
  walkLink.dataset.station=slug;
  const label='360° 全景 · '+stations[key][0]+(gold?' · 暮色':' · 日间')+(bundled?'（同包':'（在线')+'，在新标签页打开）';
  walkLink.title=label;
  walkLink.setAttribute('aria-label',label);
}
function updateLight(value){
  gold=value;glazeDay.value=Number(gold);
  updateWalk();
  document.body.classList.toggle('gold',gold);
  $('day').setAttribute('aria-pressed',!gold);
  $('gold').setAttribute('aria-pressed',gold);
  sky.color.set(gold?0xfff1e0:0xeaf5ff);sky.groundColor.set(gold?0xb89986:0xb0a99a);
  sky.intensity=gold?1.15:1.34;
  sun.color.set(gold?0xffb96e:0xffefd2);sun.intensity=gold?3.67:3.26;
  sun.position.copy(sun.target.position).add(gold?V(-415,-222,201):V(258,-275,434));
  scene.environment=scene.background=lights[gold?1:0];
  scene.environmentIntensity=gold?.54:.64;scene.backgroundIntensity=gold?.94:.95;
  scene.backgroundRotation.y=gold?-.56:.49;
  scene.environmentRotation.y=scene.backgroundRotation.y;
  scene.fog.color.set(gold?0xf1dbc3:0xe3eef5);plane.material.opacity=gold?.16:.135;
  for(const mat of materials)if(mat.name==='light')mat.emissiveIntensity=gold?3.35:1;
  shadow=true;request();
}
function layers(){
  const {trees,roof,west,shade}=Object.fromEntries(options.map(k=>[k,$(k).checked]));
  for(const q of objects)q.ob.visible=(!q.ground||shade)&&(!q.west||west)&&(!q.tree||trees)&&(!q.roof||roof);
  sun.castShadow=plane.visible=shade;
  shadow=true;request();
}

// Imported cameras should keep their centre ray on the optical axis.
let sharedView=false;
function offsetView(){
  cam.aspect=innerWidth/innerHeight;
  if(site||sharedView||parallel){cam.clearViewOffset();return}
  const footer=innerHeight-$('dock').getBoundingClientRect().top;
  const header=document.querySelector('.bar').getBoundingClientRect().bottom;
  const offset=Math.max(0,(footer-header)*.5);
  cam.setViewOffset(innerWidth,innerHeight,0,offset,innerWidth,innerHeight);
}
function resize(){
  renderer.setPixelRatio(Math.min(Math.max(devicePixelRatio,1.45),2,3120/innerWidth,2304/innerHeight));
  renderer.setSize(innerWidth,innerHeight);
  offsetView();
  if(!busy&&!free&&!walking())go(chosen,other,false,false,site);
  shadow=true;request();
}
function request(){ if(!frame&&!busy&&!stopped)frame=requestAnimationFrame(paint) }
// The perspective control rig defines rotation, zoom and pan at its pivot.
// Use a true orthographic projection in plan mode. Parallel rays preserve
// the horizontal scale of roofs, ground footprints and tower tops alike.
function cameraForFrame(dist){
  if(!parallel){
    if(!lensRotation)return cam;
    // The controller points at the pixel centre. Restore the native optical
    // frame and translate the principal point, including off-axis lenses.
    const lens=opticalCam.copy(cam,false);
    lens.quaternion.multiply(lensRotation);
    const r=new T.Vector3(0,0,-1).applyQuaternion(lensRotation.clone().invert());
    const m=lens.projectionMatrix.elements;
    m[8]-=r.x/r.z*m[0]; m[9]-=r.y/r.z*m[5];
    lens.projectionMatrixInverse.copy(lens.projectionMatrix).invert();
    lens.updateMatrixWorld();
    return lens;
  }
  const half=dist*Math.tan(cam.fov*rad/2);
  const o=planCam;
  o.top=half;o.bottom=-half;
  o.right=half*cam.aspect;o.left=-o.right;o.far=dist+2400;
  if(control.getPolarAngle()<=.000301){
    // OrbitControls keeps a tiny inclination at the pole. Render the
    // vertical view exactly, while retaining the user's chosen azimuth.
    o.position.copy(control.target);o.position.y+=dist;
    o.rotation.set(-Math.PI/2,control.getAzimuthalAngle(),0,'YXZ');
  }else{
    o.position.copy(cam.position);o.quaternion.copy(cam.quaternion);
  }
  o.updateProjectionMatrix();o.updateMatrixWorld();
  if(verify&&!free&&!flying){
    const [x,y]=planEye,[,,,,,w,h]=stops[0][8];
    const worldH=Math.max(h,w/cam.aspect),worldW=worldH*cam.aspect;
    let error=0;
    for(const k of [0,56])for(const u of [-.33,0,.33])for(const v of [-.27,0,.27]){
      const point=V(x+u*w,y+v*h,k).project(o);
      error=Math.max(error,Math.hypot((point.x-u*2*w/worldW)*innerWidth/2,
        (point.y-v*2*h/worldH)*innerHeight/2));
    }
    root.dataset.north=JSON.stringify({eye:[o.position.x,-o.position.z,o.position.y],
      span:[o.right-o.left,o.top-o.bottom],error,screen:[innerWidth,innerHeight]});
  }
  return o;
}
function paint(now){
  frame=0;
  if(stopped||busy)return;
  if(flying){
    const {initial,finish,from,to,begin,fov,newFov}=flying;
    const value=T.MathUtils.clamp((now-begin)/830,0,1);
    const t=value*value*(3-2*value),h=Math.sin(Math.PI*value);
    const radius=T.MathUtils.lerp(from.radius,to.radius,t)+h*Math.min(89,initial.distanceTo(finish)*.31);
    const s=new T.Spherical(radius,T.MathUtils.lerp(from.phi,to.phi,t)-h*.11,T.MathUtils.lerp(from.theta,to.theta,t));
    s.makeSafe();
    control.target.lerpVectors(initial,finish,t);
    cam.position.setFromSpherical(s).add(control.target);
    cam.fov=T.MathUtils.lerp(fov,newFov,t);
    if(value>=1){flying=null;shadow=true}
  }
  const onFoot=walking();
  let moving=false,driving=false;
  if(onFoot){
    moving=stepOnGround(now);
  }else{
    moving=control.update();
    driving=keys.step(now);
    if(driving&&control.getDistance()<249&&sun.target.position.distanceTo(control.target)>14)shadow=true;
    const old=control.target.clone();
    control.target.clamp(pivotFloor,pivotCeiling);
    cam.position.add(control.target).sub(old);
    const floor=sharedView ? .4 : .45;
    if(cam.position.y<floor){cam.position.y=floor;cam.lookAt(control.target)}
  }
  if(free||onFoot)updateWalk();
  const dist=control.getDistance();
  cam.near=onFoot?.085:T.MathUtils.clamp(dist*.017,.068,45);cam.far=dist+1220;
  cam.updateProjectionMatrix(); scene.fog.near=dist+207;scene.fog.far=dist+1005;
  if(shadow){
    const narrow=dist<249, radius=narrow?Math.min(256,Math.max(47,dist*1.22)):347;
    const center=onFoot?cam.position.clone():narrow?control.target.clone():V(21,115,5);
    sun.position.add(center).sub(sun.target.position);
    sun.target.position.copy(center);
    const c=sun.shadow.camera;
    c.left=c.bottom=-radius;c.right=c.top=radius;c.updateProjectionMatrix();
    sun.shadow.normalBias=narrow?.019:.098;
    sun.shadow.bias=narrow?-.000014:-.000047;
    sun.shadow.needsUpdate=renderer.shadowMap.needsUpdate=true;
    shadow=false;
  }
  visibleCam=cameraForFrame(dist);
  renderer.render(scene,visibleCam);
  root.dataset.projection=parallel?'orthographic':'perspective';
  if(verify){
    const m=new T.Matrix4().multiplyMatrices(visibleCam.projectionMatrix,visibleCam.matrixWorldInverse);
    root.dataset.clip=JSON.stringify(m.elements);
    root.dataset.clipKey=root.dataset.key;
  }
  $('needle').style.transform='rotate('+(onFoot?-walker.yaw:control.getAzimuthalAngle())+'rad)';
  if(verify)root.dataset.rig=JSON.stringify([cam.position.toArray(),control.target.toArray(),keys.active]);
  root.dataset.frames=String(++refresh);
  if(flying||moving||driving)request();
}

function untween(){
  keys?.clear();flying=null;
  control.enableDamping=false;control.update();control.enableDamping=!reduced;
}
function manual(){
  if(busy)return;
  free=true;flying=null;
  $('number').textContent='·';$('label').textContent=parallel?'平行投影':'自由视角';
  $('caption').textContent='双击建筑聚焦，或选择下方地标';
  $('reverseTxt').textContent='复位';
  for(const btn of $('stops').children)btn.removeAttribute('aria-current');
  root.dataset.key='free';
}
function transition(finish,eye,newFov,animate,imported=false){
  untween();
  // Only shared custom views may pivot outside the normal orbit bounds,
  // and only as far as that specific view needs. Presets reset all limits.
  pivotFloor.y=imported?Math.min(.06,finish.y):.06;
  pivotCeiling.y=imported?Math.max(86,finish.y):86;
  const polar=Math.acos(T.MathUtils.clamp((eye.y-finish.y)/eye.distanceTo(finish),-1,1));
  control.maxPolarAngle=imported?Math.max(2.48,Math.min(Math.PI-.0003,polar+.0003)):2.48;
  const initial=control.target.clone();
  if(!animate||reduced||busy){
    control.target.copy(finish);cam.position.copy(eye);cam.fov=newFov;
    control.update();shadow=true;request();return;
  }
  const from=new T.Spherical().setFromVector3(cam.position.clone().sub(initial));
  const to=new T.Spherical().setFromVector3(eye.clone().sub(finish));
  to.theta=from.theta+Math.atan2(Math.sin(to.theta-from.theta),Math.cos(to.theta-from.theta));
  flying={initial,finish,from,to,fov:cam.fov,newFov,begin:performance.now()};
  request();
}
function frameFor(view,id){
  const tall=cam.aspect<.78;
  if(!Array.isArray(view)){
    if(site){
      const scale=Math.max(1,Math.min(1.45,view.film/cam.aspect));
      const fov=T.MathUtils.clamp(2*Math.atan(.5*view.vertical*scale)/rad,16,98);
      return [V(...view.aim),V(...view.eye),fov];
    }
    const fov=Math.min(tall?95:86,2*Math.atan(view.vertical*.535*Math.max(1,1.01/cam.aspect))/rad);
    const anchor=V(...view.aim),eye=V(...view.eye);
    if(tall&&(id==='heqin'||id==='grandstand')){
      const adjust=(id==='heqin'?4:3)*T.MathUtils.smoothstep(.78-cam.aspect,0,.31);
      anchor.sub(eye).applyAxisAngle(new T.Vector3(0,1,0),adjust*rad).add(eye);
    }
    return [anchor,eye,fov];
  }
  let [x,y,z,az,el,width,height]=view;
  if(id==='north'){
    const t=V(x,y,Math.max(.06,z)),e=V(...planEye);
    const d=e.distanceTo(t);
    return [t,e,2*Math.atan(Math.max(width/cam.aspect,height)/(2*d))/rad];
  }
  const overview=id==='all';
  if(id==='all'&&tall){
    [x,y,z,az,el,width,height]=[39,127,8,85,64,349,760];
  }else if(id==='gate'&&tall){
    [x,y,z,az,el,width,height]=[4.03,8.6,6.8,-.95,4.5,13.4,21];
  }else if(id==='courts'&&tall){
    [x,y,z,az,el,width,height]=[84.1,109.5,8.6,-13,65,106,169];
  }else if(id==='track'&&tall){
    [x,y,z,az,el,width,height]=[164,105,4,11,62,164,261];
  }else if(tall&&!overview){
    width*=.81;height*=1.23;
  }
  if(overview&&!$('west').checked){
    x+=45;
    if(id==='all'&&tall)height*=.85;
    else width*=.87;
  }
  const fov=overview?31:36;
  const d=Math.max(width/cam.aspect,height)/(2*Math.tan(fov*rad/2));
  const t=V(x,y,z);
  return [t,new T.Vector3().setFromSphericalCoords(Math.min(d,2390),(90-el)*rad,az*rad).add(t),fov];
}
function mark(key){
  try{history.replaceState(null,'','#'+key)}
  catch{ /* Some local file browsers disable History. The copy command still works. */ }
}
function fieldLinks(id){
  const useRemote=location.protocol==='file:'&&!location.pathname.endsWith('/index.html');
  const base=bundled?'HZ2_Site.html':useRemote?'https://loughshinny102.github.io/HZ2-Binjiang/field/':
    location.protocol==='file:'?'./field/index.html':'./field/';
  const routes={track:'redbrick',courts:'courts',basket:'courts',pool:'poolvault','gym-roof':'gym','heqin-roof':'heqin'};
  const target=site||routes[id]||(Object.hasOwn(fields,id)?id:'');
  for(const link of [$('field'),$('fieldMore')])link.setAttribute('href',base+(target?'#'+target:''));
}
function go(index,alternate=false,smooth=true,update=true,field=''){
  if(walking())leaveGround(false);
  chosen=index; other=alternate; free=false; site=field;
  const row=stops[index],key=site?'site-'+site:row[alternate?5:0];
  const title=site?fields[site].title:row[alternate?6:2];
  const note=site?'场地机位 · 拖动旋转或双击建筑聚焦':row[alternate?7:3];
  if(site==='westcourt'&&!$('west').checked){$('west').checked=true;layers()}
  fieldLinks(key);updateWalk();
  $('number').textContent=String(index+1).padStart(2,'0');
  $('label').textContent=title;
  $('caption').textContent=index===0&&!alternate&&!site&&!$('west').checked?'西区旧貌已隐藏':note;
  $('reverseTxt').textContent=index===0?(alternate?'鸟瞰':'俯视'):(Array.isArray(row[alternate?8:4])?'到地面':'到空中');
  [...$('stops').children].forEach((btn,i)=>i===index?btn.setAttribute('aria-current','location'):btn.removeAttribute('aria-current'));
  root.dataset.key=key;
  parallel=key==='north';
  sharedView=false;
  delete root.dataset.north;
  offsetView();
  const view=site?fields[site].view:row[alternate?8:4];
  useLens(view.lens_rotation);
  transition(...frameFor(view,key),smooth);
  if(verify&&site){
    const [eye,aim]=[cam.position,control.target];
    root.dataset.eye=JSON.stringify([eye.x,-eye.z,eye.y]);
    root.dataset.aim=JSON.stringify([aim.x,-aim.z,aim.y]);
    root.dataset.fov=String(cam.fov);
    const direction=cam.getWorldDirection(new T.Vector3());
    root.dataset.ray=JSON.stringify([direction.x,-direction.z,direction.y]);
  }
  if(update)mark(key+(gold?'-gold':''));
  closeOptions();
}
function zoom(factor){
  if(walking()){walker.zoom(factor);return}
  manual();
  cam.position.sub(control.target).multiplyScalar(factor).add(control.target);
  control.update();shadow=true;request();
}
function focus(x,y){
  if(busy||walking())return;
  const ray=new T.Raycaster();
  ray.setFromCamera(new T.Vector2(2*x/innerWidth-1,1-2*y/innerHeight),visibleCam);
  const hit=ray.intersectObjects(targets.filter(ob=>ob.visible),false)[0];
  if(!hit)return;
  manual();
  const axis=cam.position.clone().sub(control.target);
  const end=hit.point.clone();
  end.y=Math.max(1,end.y);
  const sphere=new T.Spherical().setFromVector3(axis);
  sphere.radius=T.MathUtils.clamp(control.getDistance()*.43,7,125);
  sphere.phi=Math.min(sphere.phi,Math.PI*.46);
  transition(end,new T.Vector3().setFromSpherical(sphere).add(end),36,true);
}
function encode(){
  const a=cam.position,b=control.target;
  const bits=options.reduce((s,k,j)=>s+($(k).checked?(1<<j):0),gold?16:0);
  if(walking())return '#f='+[a.x,-a.z,...groundAngles()].map(x=>Number(x.toFixed(9))).concat(bits).join(',');
  const params=[a.x,-a.z,a.y,b.x,-b.z,b.y,cam.fov].map(x=>Number(x.toFixed(6))).concat(bits);
  if(lensRotation)params.push(...lensRotation.toArray().slice(0,3).map(x=>x.toFixed(9).replace(/\.?0+$/,'')));
  return (parallel?'#o=':'#v=')+params.join(',');
}
function read(input,animate=false){
  const key=input.replace(/^#/,'').trim();
  if(!key&&input!=='')return false;
  if(key.startsWith('walk-')||key.startsWith('f='))return readGround(key);
  if(key.startsWith('v=')||key.startsWith('o=')){
    if(key.length>190||!/^[vo]=-?\d+(?:\.\d+)?(?:,-?\d+(?:\.\d+)?){7,10}$/.test(key))return false;
    const [x,y,z,u,v,w,f,bits,...twist]=key.slice(2).split(',').map(Number);
    if(twist.length&&(twist.length!==3||key[0]!=='v'||Math.hypot(...twist)>=.5))return false;
    const eye=V(x,y,z), aim=V(u,v,w);
    if(![x,y,z,u,v,w,f,bits].every(Number.isFinite)||!Number.isInteger(bits)||bits<0||bits>31||
       f<8||f>(key.startsWith('o=')?170:105)||u<-260||u>307||v<-30||v>279||w< -20||w>250||z<.4||
       eye.distanceTo(aim)<2.99||eye.distanceTo(aim)>2401)return false;
    if(walking())leaveGround(false);
    options.forEach((k,i)=>$(k).checked=!!(bits&(1<<i)));
    parallel=key.startsWith('o=');
    useLens(twist);
    layers();updateLight(!!(bits&16));manual();
    sharedView=true;offsetView();
    transition(aim,eye,f,animate,true);
    updateWalk();
    return true;
  }
  const id=(key||'all').replace(/-gold$/,'');
  if(id.startsWith('site-')&&Object.hasOwn(fields,id.slice(5))){
    const name=id.slice(5);
    updateLight(key.endsWith('-gold'));
    go(...fields[name].nav,animate,false,name);
    return true;
  }
  const ix=stops.findIndex(s=>s[0]===id||s[5]===id);
  if(ix<0)return false;
  updateLight(key.endsWith('-gold'));
  go(ix,stops[ix][5]===id,animate,false);
  return true;
}

function closeOptions(){
  $('options').hidden=true;$('layersBtn').setAttribute('aria-expanded',false);
}
function loadingError(error){
  console.error(error);
  $('loadScreen').hidden=false;
  progress(0,'三维浏览需要 WebGL 2、硬件加速和支持 gzip 解压的新版浏览器。若下载中断，请重新打开页面。');
  $('loadSupport').hidden=false;
}
function bind(){
  stops.forEach((row,i)=>{
    const b=document.createElement('button');
    b.textContent=row[1];b.title=row[2]+'（'+(i+1)+'）';b.id='p-'+row[0];
    b.addEventListener('click',()=>go(i));
    $('stops').append(b);
  });
  $('foot').onclick=footToggle;
  $('compass').onclick=()=>go(0,true);
  $('home').onclick=()=>go(0);
  $('resetView').onclick=()=>go(chosen,other,true,true,site);
  $('reverse').onclick=()=>free?go(chosen,other,true,true,site):go(chosen,!other);
  $('more').onclick=()=>zoom(.75);
  $('less').onclick=()=>zoom(4/3);
  $('layersBtn').onclick=()=>{
    $('options').hidden=!$('options').hidden;
    $('layersBtn').setAttribute('aria-expanded',!$('options').hidden);
  };
  options.forEach(k=>$(k).onchange=()=>{
    layers();
    if(k==='west'&&!free&&!walking()&&chosen===0)go(0,other);
    if(free||walking())mark(encode().slice(1));
  });
  for(const id of ['day','gold'])$(id).onclick=()=>{
    updateLight(id==='gold');
    mark((walking()||free)?encode().slice(1):(site?'site-'+site:stops[chosen][other?5:0])+(gold?'-gold':''));
  };
  $('help').onclick=()=>{keys.clear();walker.clearKeys();closeOptions();$('about').showModal()};
  for(const dialog of document.querySelectorAll('dialog')){
    dialog.querySelector('.close').onclick=()=>dialog.close();
    dialog.addEventListener('click',e=>{
      const b=dialog.getBoundingClientRect();
      if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)dialog.close();
    });
  }
  const code=$('shareCode');
  const online=location.origin==='https://loughshinny102.github.io';
  const url=online?location.origin+location.pathname:'';
  $('share').onclick=()=>{
    keys.clear();walker.clearKeys();closeOptions();
    code.value=url+encode();$('hint').textContent='';
    $('linkBox').showModal();code.focus();code.select();
  };
  $('go').onclick=()=>{
    const v=code.value.trim().replace(/^https:\/\/loughshinny102\.github\.io\/HZ2-Binjiang\/(?:index.html)?(?=#)/i,'');
    if(v&&read(v)){
      mark(v.replace(/^#/,''));$('linkBox').close();
    }else $('hint').textContent='请检查视角码';
  };
  code.onkeydown=e=>{if(e.key==='Enter')$('go').click()};
  $('copy').onclick=async()=>{
    try{
      await navigator.clipboard.writeText(code.value);
      $('hint').textContent='已复制';
    }catch{
      code.focus();code.select();$('hint').textContent='已选中，请手动复制';
    }
  };
  addEventListener('hashchange',()=>{if(!busy&&!read(location.hash,true))go(0)});
  addEventListener('keydown',e=>{
    if(busy||e.metaKey||e.ctrlKey||e.altKey||document.querySelector('dialog[open]'))return;
    if(e.key==='Escape'){
      if(!$('options').hidden)closeOptions();
      else if(walker?.expanded)walker.hideMap();
      else if(walking())leaveGround();
      keys?.clear();return;
    }
    if(e.isComposing||e.target.closest?.('input:not([type=checkbox]),select,textarea,[contenteditable=true]'))return;
    if(e.code==='KeyF'&&!e.repeat){e.preventDefault();footToggle();return}
    if(walker?.key(e)||keys?.key(e))return;
    if(/^[1-8]$/.test(e.key))go(Number(e.key)-1);
    if(e.code==='KeyR')go(0);
    if(e.code==='KeyN')go(0,true);
    if(e.key==='+'||e.key==='=')zoom(.76);
    if(e.key==='-'||e.key==='_')zoom(1/.76);
  });
  document.addEventListener('pointerdown',e=>{
    if(!e.target.closest('#options,#layersBtn'))closeOptions();
  });
}

async function run(){
  try{
    progress(49,'正在准备三维画面');
    await nextPaint();
    bind();start();
    progress(52,'正在还原天空与材质');
    lights=await Promise.all([...document.querySelectorAll('script.sky')].map((n,i)=>skyMap(n,i===1)));
    materials=await readMaterials();
    await campus();
    walker=await makeWalker(ground,cam,renderer.domElement,request,groundPick,footHint,closeOptions,()=>leaveGround(),await inflate($('walkBinary')));
    layers();busy=false;
    if(!read(location.hash))read('#all');
    progress(92,'正在计算光照与阴影');
    if(frame){cancelAnimationFrame(frame);frame=0}
    if(renderer.extensions.has('KHR_parallel_shader_compile'))await renderer.compileAsync(scene,cam);
    paint(performance.now());
    progress(100,'已就绪');
    control.enabled=!walking();
    await nextPaint();
    $('loadScreen').hidden=true;
    root.dataset.ready='yes';
  }catch(error){root.dataset.ready='error';loadingError(error)}
}
run();
