// Shares the renderer with the main viewer while its update loop is suspended.
// The gallery gets a single 16:9 bitmap. Dragging the comparison line never
// causes a new 3D render, which keeps the interaction smooth on small devices.
let plateLight=null,skyFiles=null;
const skyCache=new Map();
const solarSource={
  // Peak azimuth, elevation, key colour, key power, sky colour, earth
  // colour, diffuse power, environment power, practical lamps, and haze.
  sky:   [124.19,47.90,0xfff0d8,3.25,0xe5f1ff,0xafaa9b,1.34,.547,0,0xd2e1ee],
  wet:   [126.04,19.16,0xffe8c7,6.61,0xffefda,0xbe9b80,.79,.27,.045,0xf0d7c4],
  gold:  [127.71, 2.11,0xff976e,.092,0xb9b9ef,0x806881,.458,.109,.868,0xa292bd],
  blue:  [127.35,-3.91,0xc9dcff,0.,0x90afe1,0x625977,.467,.115,.937,0x807eaa],
  embers:[125.86, 2.29,0xff927a,.31,0xb5c9f4,0x765e65,.55,.166,.827,0xa28fa7],
  azure: [130.25, 4.66,0xffc1b1,.058,0x89ace9,0x545987,.382,.106,.965,0x6583b1]
};
async function loadFrameSky(key){
  if(!skyFiles)skyFiles=JSON.parse($('originalSky').textContent);
  const now=skyCache.get(key);
  if(now)return now.promise;
  const entry={texture:null,promise:null};
  entry.promise=new T.TextureLoader().loadAsync(skyFiles[key].url).then(tex=>{
    tex.colorSpace=T.SRGBColorSpace;tex.wrapS=T.RepeatWrapping;
    entry.texture=tex;
    for(const [old,val]of skyCache){
      if(skyCache.size<=3)break;
      if(old===key||old===plateLight?.sun||!val.texture)continue;
      val.texture.dispose();skyCache.delete(old)
    }
    return tex;
  }).catch(e=>{skyCache.delete(key);throw e});
  skyCache.set(key,entry);return entry.promise;
}
function plateLighting(q){
  lighting(q.gold);
  balance(q.sun);
  const [bearing,elevation,direct,power,skyColour,soil,ambient,env,lamp,haze]=solarSource[q.sun];
  const az=(bearing-35-q.rot)*Math.PI/180,h=elevation*Math.PI/180;
  const direction=V(Math.sin(az)*Math.cos(h),Math.cos(az)*Math.cos(h),Math.sin(h));
  const exposure=q.ev-skyFiles[q.sun].exposure;
  const bright=Math.pow(2,exposure*(q.gold?.64:.44));
  const night=lamp>.7;
  sky.color.set(skyColour);sky.groundColor.set(soil);
  sky.intensity=ambient*bright;
  sun.color.set(direct);sun.intensity=power*bright;
  sun.position.copy(sun.target.position).addScaledVector(direction,575);
  glow.value=lamp;reflections(probes);
  scene.environmentIntensity=env*bright;
  scene.fog.color.set(haze);
  shadowPlane.material.opacity=night?.051:.164;
  city?.photo(skyCache.get(q.sun)?.texture,(35+q.rot)/360,Math.pow(2,.56*exposure));
  plateLight=q;
  $('world').dataset.daylight='frame-'+q.sun;
  $('sun-label').textContent='拍摄光线';
  doc.body.classList.toggle('midnight',night);
  shadowDirty=true;
}
async function readyShot(q){
  await Promise.all([preloadContext(),loadFrameSky(q.sun)]);
}
function preloadContext(){
  if(city||cityLoad)return cityLoad;
  const previous=$('city').checked;
  $('city').checked=true;
  try{updateCity()}finally{$('city').checked=previous}
  return cityLoad;
}
// Re-encode only clip-space depth in aerial comparisons. Keep the native
// x, y and w rows (including lens shifts) and poseOf() itself unchanged.
// At a 55 mm near clip the 4 cm field-to-track gap can occupy less than one
// 24-bit depth step. These ranges leave the tested campus and skyline in view.
function frameDepth(camera,pose,q){
  const m=camera.projectionMatrix.copy(pose.matrix);
  const h=pose.eye.y;
  let n=.055,f=14500;
  if(h>45){
    const e=m.elements;
    if(q.ortho){
      // The north-up plan looks straight down. Allow for the campus base
      // below grade and the neighbouring roofs above the camera footprint.
      n=Math.max(n,h-110);f=h+18;
      e[10]=-2/(f-n);e[14]=-(f+n)/(f-n);
    }else{
      n=.35*h;
      e[10]=-(f+n)/(f-n);e[14]=-2*f*n/(f-n);
    }
    e[2]=e[6]=0;
  }
  camera.near=n;camera.far=f;
  camera.projectionMatrixInverse.copy(m).invert();
}
function paintFrame(q,canvas){
  const pose=poseOf(q),keepCam=camera.clone(),oldRatio=renderer.getPixelRatio();
  const oldSize=renderer.getSize(new T.Vector2());
  const oldPlate=plateLight,oldLight=isGold,wasSolar=customSun,solarPanel=!$('solarBox').hidden;
  const layerKeys=['city','west','roof','trees'];
  const oldLayers=layerKeys.map(k=>$(k).checked);
  const ctx=canvas.getContext('2d',{alpha:false});
  const width=Math.max(640,Math.floor(Math.min(1920,renderer.capabilities.maxTextureSize,Math.max(innerWidth,innerHeight)*Math.max(1.25,devicePixelRatio))/16)*16);
  const height=width*9/16;
  try{
    for(const k of layerKeys)$(k).checked=k!=='city'||!!city;
    plateLighting(q);visibility();city?.sync();
    camera.position.copy(pose.eye);camera.quaternion.copy(pose.rotation);
    camera.aspect=16/9;frameDepth(camera,pose,q);
    camera.updateMatrixWorld(true);
    const px=cameraCheck(camera,q);
    const skyShot=pose.eye.y>45,dist=pose.aim.distanceTo(pose.eye);
    const radius=skyShot?348:Math.min(220,Math.max(45,dist*.91));
    const focus=skyShot?V(22,116,4):pose.eye.clone().lerp(pose.aim,.58);
    sun.position.add(focus.clone().sub(sun.target.position));sun.target.position.copy(focus);
    const shade=sun.shadow.camera;
    shade.left=shade.bottom=-radius;shade.right=shade.top=radius;shade.updateProjectionMatrix();
    sun.shadow.normalBias=skyShot?.111:.019;
    sun.shadow.bias=skyShot?-.000053:-.0000115;
    sun.shadow.needsUpdate=true;renderer.shadowMap.needsUpdate=true;
    scene.fog.near=dist+212;scene.fog.far=dist+1550;
    foliage?.(camera,$('leafDetail').checked,true);
    canvas.width=width;canvas.height=height;
    const gr=ctx.createLinearGradient(0,0,width*.78,height);
    backgroundColors().forEach((c,i)=>gr.addColorStop(i*.5,c));
    ctx.fillStyle=gr;ctx.fillRect(0,0,width,height);
    renderer.setPixelRatio(1);renderer.setSize(width,height,false);
    reflect?.({image:true});facade?.({image:true});renderer.render(scene,camera);
    canvas.dataset.paving=$('world').dataset.pavingReflection||'off';
    ctx.drawImage(renderer.domElement,0,0,width,height);
    return px;
  }finally{
    camera.copy(keepCam);camera.updateMatrixWorld(true);
    renderer.setSize(oldSize.x,oldSize.y,false);renderer.setPixelRatio(oldRatio);
    layerKeys.forEach((k,i)=>$(k).checked=oldLayers[i]);visibility();
    if(wasSolar)solarUpdate();else if(oldPlate)plateLighting(oldPlate);else lighting(oldLight);
    if(solarPanel)panel('solarBox',true);
    city?.sync();shadowDirty=true;request();
  }
}
function standardView(){
  if(!lensOrbit)return;
  lensOrbit=false;controls.maxPolarAngle=1.558;
  if(plateLight)lighting(isGold);
  camera.fov=36;camera.near=.14;camera.updateProjectionMatrix();
}
function orbitAt(entry){
  const q=entry.shot,{eye,rotation,matrix,aim}=poseOf(q);
  if(walking())leaveWalk();
  ruler?.toggle(false);stop();hideCards();gallery(false);
  controls.enabled=true;held=false;
  controls.enableDamping=false;controls.update();controls.enableDamping=true;
  showMarks=false;$('labels').hidden=true;pressed('marks',false);
  for(const k of ['city','west','roof','trees'])$(k).checked=true;
  plateLighting(q);visibility();setInfo(-1);tourTarget(q.station);
  // Start at the native eye. A photo uses a shifted film gate, while a
  // hand-held orbit aims the central ray directly at its pivot.
  const distance=eye.distanceTo(aim);
  const ray=q.ortho?new T.Vector3(0,-1,-.00046).normalize():new T.Vector3(0,0,.6)
    .applyMatrix4(matrix.clone().invert()).normalize().applyQuaternion(rotation);
  let d=distance;
  if(ray.y>.001)d=Math.min(d,(84.97-eye.y)/ray.y);
  if(ray.y<-.001)d=Math.min(d,(eye.y-.026)/-ray.y);
  const target=eye.clone().addScaledVector(ray,Math.max(controls.minDistance,d));
  lensOrbit=true;
  camera.position.copy(eye);
  const tanFov=q.ortho?q.ortho*9/32/distance:1/matrix.elements[5];
  camera.fov=T.MathUtils.clamp(2*Math.atan(tanFov*Math.max(1,Math.min(1.45,(q.film||16/9)/camera.aspect)))*180/Math.PI,16,98);
  camera.updateProjectionMatrix();
  controls.target.copy(target);
  controls.maxPolarAngle=Math.max(1.558,Math.acos(T.MathUtils.clamp(-ray.y,-1,1))+.0003);
  controls.update();shadowDirty=true;
  $('place').textContent=entry.name;
  $('subtitle').textContent=(q.film?'场地近景':'成片机位')+' · 拖动旋转';
  $('world').dataset.fromFrame=entry.key;
  request();
  toast(q.ortho?'正北俯视 · 已切换为透视相机':'已进入拍摄位置 · 拖动旋转，滚轮推近',2200);
}
