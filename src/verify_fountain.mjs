// Run with node --max-old-space-size=96 src/verify_fountain.mjs. CPU-only.
// Exercise the actual bundled module sources without building a page or invoking WebGL.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const baseDir=new URL('../',import.meta.url);
const text=p=>readFileSync(new URL(p,baseDir),'utf8').replaceAll('\r\n','\n');
const obj=p=>JSON.parse(text(p));
const three=new URL('work/webdev/node_modules/three/build/three.module.js',baseDir).href;
const T=await import(three);
const inline=s=>'data:text/javascript;base64,'+Buffer.from(s.replace("from 'three'","from '"+three+"'")).toString('base64');
const url=inline(text('src/fountain.js'));
const {installFountain,springWater}=await import(url);
const m=text('src/mirror.js');
const {waterMaterial,makeReflector}=await import(inline(m.replace("'./fountain.js'","'"+url+"'")));
const {poseOf}=await import(inline(text('src/frame_compare.js')));
const shots=obj('evidence/camera-projection.json').cameras;
const native=obj('assets/cameras.json').cameras;
const jets=obj('evidence/sprays.json').offset_in_pool_m;
const root=new T.Group(),scene=new T.Scene(),zone=new T.Group();
scene.add(root);root.add(zone);zone.userData={kind:'architecture',zone:1};
const water=new T.Mesh();water.material.name='water';zone.add(water);
const original=new T.Mesh();original.material.name='paint';
original.geometry.setAttribute('position',new T.Float32BufferAttribute(Array.from({length:60},()=>[7.349,.52,-31.757]).flat(),3));
zone.add(original);const nightWeight={value:.87};
assert.equal(installFountain(root,nightWeight),null);
zone.remove(original);
const start=performance.now(),group=installFountain(root,nightWeight);
console.log('CPU build, ms',(performance.now()-start).toFixed(1));
assert.equal(group.children.length,2);assert.equal(group.userData.springCourt,17);
assert.equal(installFountain(root,nightWeight),group);
assert.equal(zone.children.length,2);
const [mesh,spray]=group.children;
const geo=mesh.geometry,pts=spray.geometry;
const attrs=geo.attributes;
for(const attr of Object.values(attrs))assert.ok(attr.array.every(Number.isFinite));
const n=attrs.position.count;
assert.ok(n<65535);assert.ok(geo.index.array.every(i=>i<n));
assert.ok(geo.index.count%3===0&&geo.index.count<70000);
assert.equal(pts.instanceCount,17*157);
assert.equal(pts.attributes.bead.count,17*157);
const bytes=g=>Object.values(g.attributes).reduce((n,a)=>n+a.array.byteLength,g.index.array.byteLength);
console.log('Opaque vertices, triangles / aerosol quads / bytes',n,geo.index.count/3,pts.instanceCount,bytes(geo)+bytes(pts));
const map=springWater.uniforms.hzSpringMap.value.image;
assert.equal(map.width,384);assert.equal(map.height,384);
let min=255;
for(let j=0;j<jets.length;j++){
  const [x,y]=jets[j],ia=Math.floor((x/15.24+.5)*384),ib=Math.floor((y/15.24+.5)*384);
  min=Math.min(min,map.data[4*(384*ib+ia)+2]);
  const b=17*119+j*72;
  let c=new T.Vector3();
  for(let k=0;k<12;k++){
    const d=new T.Vector3().fromBufferAttribute(attrs.position,b+k+12);
    c.add(d);
    assert.ok(Math.abs(d.y-.411)<.00001);
    assert.ok(Math.abs(Math.hypot(d.x-x,d.z+y)-.099)<.00001);
  }
  assert.ok(c.multiplyScalar(1/12).distanceTo(new T.Vector3(x,.411,-y))<.00001);
}
assert.ok(min>235);
const sh={...T.ShaderLib.standard,uniforms:{}},w={...T.ShaderLib.standard,uniforms:{}};
mesh.material.onBeforeCompile(sh);waterMaterial(w);
assert.ok(sh.fragmentShader.includes('float bubbles=')&&sh.vertexShader.includes('vPart=jetPart'));
assert.ok(sh.fragmentShader.indexOf('float core=')<sh.fragmentShader.indexOf('float bubbles='));
assert.ok(sh.uniforms.nightWeight===nightWeight);
assert.ok(w.fragmentShader.includes('bool hzPool=')&&w.fragmentShader.includes('vec4 neighbors='));
assert.ok(w.fragmentShader.includes('hzWake.b')&&w.fragmentShader.includes('hzWake.a'));
assert.equal(w.uniforms.hzSpringMap.value.image,map);
for(const s of [sh.fragmentShader,spray.material.fragmentShader])assert.ok(!s.includes('mirrorSpectrum'));
const area={dataset:{}};
globalThis.document={getElementById:k=>k==='world'?area:{checked:true}};
globalThis.matchMedia=()=>({matches:false});
let h=1044,target=null,camera=new T.PerspectiveCamera();
function inspect(cam){
  scene.updateMatrixWorld(true);
  for(const ob of group.children)ob.onBeforeRender(renderer,scene,cam);
  return [geo.drawRange.count/3,pts.instanceCount];
}
const renderer={
  getCurrentViewport:v=>v.set(0,0,target?.width||h*16/9,target?.height||h),
  extensions:{has:()=>true},getRenderTarget:()=>target,setRenderTarget:t=>{target=t},
  render:(s,c)=>{assert.equal(water.visible,false);assert.equal(group.visible,true);inspect(c)}
};
const draw=makeReflector(renderer,scene,camera,root);
for(const key of ['gilt','warm','azure','mirror','hero','cover']){
  const cfg=native.find(x=>x.key===key),q={...shots[key],aim:cfg.look};
  const pose=poseOf(q);
  camera.position.copy(pose.eye);camera.quaternion.copy(pose.rotation);
  camera.aspect=16/9;camera.near=.055;camera.far=14500;
  camera.projectionMatrix.copy(pose.matrix);
  camera.projectionMatrixInverse.copy(pose.matrix).invert();camera.updateMatrixWorld(true);
  area.dataset.daylight='frame-'+cfg.sun;
  h=1044;draw({image:true});const normal=inspect(camera);
  h=2160;const high=inspect(camera);
  const P=new T.Vector3(),project=[],clip=new T.Matrix4().set(...q.clip_from_world.flat());
  let error=0;
  for(let i=0;i<jets.length;i++){
    const [x,y]=jets[i],p3=P.set(x,.3986,-y).applyMatrix4(group.matrixWorld);
    const b=new T.Vector3(P.x,-P.z,P.y).applyMatrix4(clip);
    P.project(camera);
    error=Math.max(error,Math.hypot((P.x-b.x)*1920,(P.y-b.y)*1080));
    const uv=[1920*(1+P.x),1080*(1-P.y)];
    project.push(uv);
  }
  if(['gilt','warm','azure','mirror','hero'].includes(key)){
    assert.equal(high[1],17*157);assert.equal(normal[1],high[1]);
    assert.equal(normal[0],geo.index.count/3);
    assert.equal(area.dataset.reflection,'spring');
  }
  if(key==='gilt'){
    const x=project.map(p=>p[0]),y=project.map(p=>p[1]);
    console.log('gilt x/y ranges',Math.min(...x),Math.max(...x),Math.min(...y),Math.max(...y));
  }
  assert.ok(error<.05);
  console.log(key,normal,high,'4K projected max Δpx',error.toFixed(5));
}
console.log('PASS, RSS MiB',Math.round(process.memoryUsage().rss/1048576))
