// File interchange between the local preview and Blender. A frame is data only.
// The right, up and backward unit vectors form a right-handed basis in ENU.
import * as T from 'three';
const $=id=>document.getElementById(id);
const rads=Math.PI/180;
const ENU=p=>[p.x,-p.z,p.y];
const XYZ=([x,y,z])=>new T.Vector3(x,z,-y);
const crops={wide:16/9,tall:9/16,square:1,cinema:2.4};
const layerIds=['trees','leafDetail','west','roof','city','shade','reflect','windowDetail'];
const finite=(v,lo,hi)=>Number.isFinite(v)&&v>=lo&&v<=hi;
const vector=(v,n=5000)=>Array.isArray(v)&&v.length===3&&v.every(k=>finite(k,-n,n));
const schema='hz2.camera/1';
const validOpt=(id,v)=>Array.from($(id).options).some(d=>d.value===v);
export function frameGeometry(fov,aspect,crop,longEdge=3840){
  const a=crops[crop]||aspect;
  const width=a>=1?longEdge:Math.max(1,Math.round(longEdge*a));
  const height=a>=1?Math.max(1,Math.round(longEdge/a)):longEdge;
  const factor=Math.min(1,aspect/(width/height));
  const angle=2*Math.atan(Math.tan(fov*rads/2)*factor)/rads;
  return {crop,width,height,vertical:angle};
}
function validate(o){
  const bad=()=>{throw new Error('请选择从本预览导出的机位 JSON 文件。')};
  if(!o||o.schema!==schema||!['walk','orbit'].includes(o.mode)||!vector(o.eye)||!vector(o.pivot)||
    !Array.isArray(o.basis)||o.basis.length!==3||!o.basis.every(q=>vector(q,1.00001)))bad();
  if(!finite(o.vfov,31.999,86.001)||!finite(o.aspect,.05,20)||!finite(o.near,.01,64))bad();
  if(o.layers&&typeof o.layers==='object'&&!('windowDetail'in o.layers))o.layers.windowDetail=true;
  if(!o.frame||!['view',...Object.keys(crops)].includes(o.frame.crop)||
     !validOpt('camStyle',o.style)||!validOpt('camBack',o.background)||!o.layers||
     !layerIds.every(k=>typeof o.layers[k]==='boolean'))bad();
  const v=frameGeometry(o.vfov,o.aspect,o.frame.crop);
  if(v.width!==o.frame.width||v.height!==o.frame.height||!Number.isFinite(o.frame.vertical)||Math.abs(v.vertical-o.frame.vertical)>1e-5)bad();
  const [r,u,b]=o.basis.map(XYZ),eye=XYZ(o.eye),t=XYZ(o.pivot);
  if(Math.abs(r.length()-1)+Math.abs(u.length()-1)+Math.abs(b.length()-1)>.00001||
    Math.abs(r.dot(u))+Math.abs(r.dot(b))+Math.abs(u.dot(b))>.00001||
    r.clone().cross(u).distanceTo(b)>.00001||Math.abs(r.y)>1e-5||
    eye.clone().sub(t).normalize().distanceTo(b)>.00001)bad();
  if(o.mode==='orbit'&&(!finite(t.x,-263.001,310.001)||!finite(t.y,.009,85.001)||
    !finite(t.z,-269.001,28.001)||!finite(eye.distanceTo(t),3.329,2800.001)||!finite(b.y,.0127,1.00001)))bad();
  if(o.mode==='walk'&&Math.abs(b.y)>.996)bad();
  if(!['clear','gold','solar'].includes(o.light))bad();
  if(o.light==='solar'){
    const tmp=$('solarDate').cloneNode();tmp.value=o.date;
    if(!tmp.value||tmp.value!==o.date||!tmp.validity.valid||!Number.isInteger(o.minute)||!finite(o.minute,240,1200))bad();
  }
  return o;
}
function archive(o){
  const raw=new Blob([JSON.stringify(o,null,2)+'\n'],{type:'application/json'});
  const a=document.createElement('a');a.href=URL.createObjectURL(raw);
  a.download='杭二中_'+(o.mode==='walk'?'步行':'环绕')+'_'+o.frame.width+'x'+o.frame.height+'.hz2.json';
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),12000);
}
export function captureKit(options){
  const dialog=$('take'),plate=$('matte'),buttons=Array.from($('cropList').querySelectorAll('button'));
  const {camera,renderer,scene,controls,walker,stop,hideCards,lighting,solarUpdate,walking,enterWalk,leaveWalk,solar,
     snapshot,visibility,update,request,setInfo,tourTarget,toast}=options;
  let crop='view',frozen=null,override=false;
  function state(){
    camera.updateMatrixWorld(true);
    const basis=[0,1,2].map(i=>ENU(new T.Vector3().setFromMatrixColumn(camera.matrixWorld,i)));
    const eye=ENU(camera.position);
    const pivot=walking()?eye.map((x,i)=>x-15*basis[2][i]):ENU(controls.target);
    const light=solar();
    return {schema,mode:walking()?'walk':'orbit',eye,pivot,basis,vfov:camera.fov,aspect:camera.aspect,near:camera.near,
      ...light,frame:frameGeometry(camera.fov,camera.aspect,crop),style:$('camStyle').value,background:$('camBack').value,
      layers:Object.fromEntries(layerIds.map(key=>[key,$(key).checked]))};
  }
  function draw(){
    if(!frozen)return;
    const view=state(),f=view.frame;
    const cx=plate.getContext('2d'),width=plate.width,height=plate.height;
    const aspect=f.width/f.height;
    const w=Math.min(width,aspect*height),h=w/aspect,x=(width-w)*.5,y=(height-h)*.5;
    const a=Math.max(1,Math.round(Math.max(width,height)/535));
    cx.drawImage(frozen,0,0,width,height);
    if(crop!=='view'){
      cx.fillStyle='rgba(14,25,36,.66)';cx.beginPath();cx.rect(0,0,width,height);cx.rect(x,y,w,h);cx.fill('evenodd');
      cx.lineWidth=1.1*a;cx.strokeStyle='#ffffffdd';cx.strokeRect(x+a*.5,y+a*.5,w-a,h-a);
      cx.lineWidth=.48*a;cx.strokeStyle='#ffffff80';cx.beginPath();
      for(const j of [1,2]){
        cx.moveTo(x+j*w/3,y);cx.lineTo(x+j*w/3,y+h);
        cx.moveTo(x,y+j*h/3);cx.lineTo(x+w,y+j*h/3);
      }
      cx.stroke();
    }
    const angle=(Math.atan2(-view.basis[2][0],-view.basis[2][1])/rads+360)%360;
    $('takeInfo').textContent='高度 '+view.eye[2].toFixed(1)+' m　方位 '+angle.toFixed(1)+'°';
    $('takeSize').textContent=f.width+' × '+f.height;
    for(const b of buttons)b.setAttribute('aria-pressed',String(b.dataset.crop===crop));
  }
  function snap(){
    update(performance.now());
    const q=frameGeometry(camera.fov,camera.aspect,'view',1200);
    const canvas=document.createElement('canvas');
    canvas.width=plate.width=q.width;canvas.height=plate.height=q.height;
    const cx=canvas.getContext('2d');
    const g=cx.createLinearGradient(0,0,q.width*.78,q.height);
    options.colors().forEach((v,i)=>g.addColorStop(i*.5,v));cx.fillStyle=g;cx.fillRect(0,0,q.width,q.height);
    // This draw must stay synchronous with render, as the WebGL drawing buffer
    // can be discarded by the browser at the next animation frame.
    renderer.render(scene,camera);
    cx.drawImage(renderer.domElement,0,0,q.width,q.height);
    frozen=canvas;draw();
  }
  function open(){
    if(dialog.open||!options.ready())return;
    stop();hideCards();walker.clearKeys();walker.hideMap();
    if(!override)$('camBack').value=$('city').checked||walking()?'full':'alpha';
    $('readError').hidden=true;
    snap();dialog.showModal();$('quitTake').focus({preventScroll:true});
  }
  function restore(o){
    validate(o);const b=o.basis[2];
    if(o.mode==='walk'&&!walker.readyAt(...o.eye))throw new Error('此机位不在当前模型的步行范围内。');
    dialog.close();stop();hideCards();
    if(walking())leaveWalk();
    controls.enableDamping=false;controls.update();controls.enableDamping=true;
    if(o.mode==='walk'){
      enterWalk('hero');
      walker.recall(o.eye,Math.atan2(-b[0],-b[1])/rads,Math.asin(Math.max(-1,Math.min(1,-b[2])))/rads,o.vfov);
    }else{
      setInfo(-1);
      controls.target.copy(XYZ(o.pivot));camera.position.copy(XYZ(o.eye));camera.fov=o.vfov;
      camera.updateProjectionMatrix();controls.update();
      $('place').textContent='我的机位';$('subtitle').textContent='本地文件 · 可继续调整';
      tourTarget(walker.startAt(o.pivot[0],o.pivot[1]));
    }
    for(const k of layerIds)$(k).checked=o.layers[k];
    visibility();
    if(o.light==='solar'){
      $('solarDate').value=o.date;$('solarTime').value=String(o.minute);solarUpdate();
    }else lighting(o.light==='gold');
    crop=o.frame.crop;$('camStyle').value=o.style;$('camBack').value=o.background;override=true;
    request();
    toast(Math.abs(camera.aspect-o.aspect)<.001?'已恢复机位与光照':'已恢复机位，取景宽度适应当前窗口',2600);
  }
  function fail(msg){$('readError').hidden=false;$('readError').textContent=msg;$('readError').scrollIntoView({block:'nearest'})}
  async function readFile(f){
    if(!f)return;
    try{
      if(f.size>16384)throw Error('请选择体积小于 16 KB 的机位 JSON。');
      let o;
      try{o=JSON.parse(await f.text())}catch{throw Error('未能读取文件，请选用本预览导出的 JSON。')}
      restore(o);
    }catch(e){
      if(!dialog.open)open();
      fail(e.message||'此文件无法使用。');
    }finally{$('chooseCam').value=''}
  }
  $('loadCam').onclick=()=>$('chooseCam').click();
  $('chooseCam').onchange=e=>readFile(e.target.files?.[0]);
  $('quitTake').onclick=()=>dialog.close();
  $('camBack').onchange=()=>override=true;
  dialog.onclose=()=>{frozen=null;request()};
  dialog.addEventListener('click',e=>{
    if(e.target!==dialog)return;
    const r=dialog.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
  });
  for(const b of buttons)b.onclick=()=>{crop=b.dataset.crop;draw()};
  $('quickPng').onclick=()=>{const f=state().frame;dialog.close();snapshot(f)};
  $('recordCam').onclick=()=>{
    try{archive(validate(state()));dialog.close();toast('已导出机位 · 可交给 Blender 渲染',2600)}
    catch(e){fail('请先等待镜头停稳，再导出机位。')}
  };
  addEventListener('dragover',e=>{if(e.dataTransfer.types.includes('Files'))e.preventDefault()});
  addEventListener('drop',e=>{
    if(!e.dataTransfer?.files?.length)return;
    e.preventDefault();if(options.ready()&&$('viewer').hidden)readFile(e.dataTransfer.files[0])
  });
  addEventListener('resize',()=>{if(dialog.open)requestAnimationFrame(()=>{if(dialog.open)snap()})});
  return {open};
}
