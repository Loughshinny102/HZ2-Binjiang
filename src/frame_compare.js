// The Cycles frame and the model share evaluated camera matrices, including
// vertical film shifts. Comparison always works from the embedded preview.
import * as T from 'three';
const $=id=>document.getElementById(id);
const V=(x,y,z)=>new T.Vector3(x,z,-y);
const basis=new T.Matrix4().makeRotationX(-Math.PI/2);

export function poseOf(q){
  const world=new T.Matrix4().set(...q.view.flat()).invert();
  const matrix=new T.Matrix4().set(...q.clip_from_world.flat()).multiply(world);
  const pose=basis.clone().multiply(world);
  const eye=new T.Vector3().setFromMatrixPosition(pose);
  const rotation=new T.Quaternion().setFromRotationMatrix(pose).normalize();
  return {eye,rotation,matrix,aim:V(...q.aim)};
}

export function cameraCheck(camera,q){
  // Check geographic sample points through the actual world-to-screen
  // transform, including Blender Z-up to glTF Y-up conversion.
  const actual=new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse).multiply(basis);
  const expected=new T.Matrix4().set(...q.clip_from_world.flat());
  const back=expected.clone().invert();
  let maxPx=0;
  for(const x of [-.95,-.47,.01,.44,.97])for(const y of [-.94,-.48,.09,.47,.92]){
    const p=new T.Vector3(x,y,q.ortho?-.9:.996).applyMatrix4(back);
    const u=p.clone().applyMatrix4(expected),v=p.applyMatrix4(actual);
    maxPx=Math.max(maxPx,Math.hypot((v.x-u.x)*1920,(v.y-u.y)*1080));
  }
  return maxPx;
}

export function comparison({paint,preload,enter}){
  const host=$('viewer'),stage=$('stage'),tool=$('frameTools'),box=$('sameShot');
  const input=$('frameRange'),graphic=$('framePreview'),button=$('compareFrame');
  let serial=0,active=false,item=null,position=.52;
  function mark(f){
    position=Math.max(0,Math.min(1,f));
    input.value=String(Math.round(position*1000));
    const pc=Math.round(position*100);
    input.setAttribute('aria-valuetext','成片 '+pc+'%，三维模型 '+(100-pc)+'%');
    box.style.setProperty('--cut',String(position*100)+'%');
    box.querySelector('.finished').hidden=position<.17;
    box.querySelector('.gl').hidden=position>.74;
  }
  function place(){
    const w=Math.min(stage.clientWidth,stage.clientHeight*16/9),h=w*9/16;
    Object.assign(box.style,{width:w+'px',height:h+'px',left:(stage.clientWidth-w)/2+'px',top:(stage.clientHeight-h)/2+'px'});
  }
  function status(msg=''){
    host.classList.toggle('progressFrame',!!msg);
    $('frameStatus').textContent=msg;
  }
  function picture(next){
    item=next;
    const q=item.shot;
    $('frameLens').textContent=(q.ortho?'正交投影':Number(q.lens.toFixed(1))+' mm')+'　·　'+(q.gold?'暮景':'日景');
    if(active)activate(true);
  }
  function deactivate(){
    serial++;active=false;box.hidden=true;status();
    button.setAttribute('aria-pressed','false');
    $('onlyPicture').setAttribute('aria-pressed','true');
    box.dataset.ready='';
    graphic.width=graphic.height=1;
  }
  async function activate(keep=false){
    if(!item)return;
    active=true;
    const t=++serial,entry=item;
    box.hidden=true;box.dataset.ready='';
    button.setAttribute('aria-pressed','true');
    $('onlyPicture').setAttribute('aria-pressed','false');
    status('正在从模型取景…');
    try{
      await preload(entry.shot);
      await new Promise(resolve=>requestAnimationFrame(resolve));
      if(t!==serial||host.hidden)return;
      const px=paint(entry.shot,graphic);
      if(!Number.isFinite(px)||px>.05)throw Error('Camera transfer: '+px);
      box.dataset.error=String(px);
      if(!keep)mark(.52);else mark(position);
      box.hidden=false;place();
      box.dataset.ready=entry.key;
      status();
    }catch(err){
      if(t!==serial)return;
      deactivate();status('暂时无法显示模型对照');console.error(err);
    }
  }
  async function orbit(){
    if(!item)return;
    const t=++serial,entry=item;
    status('正在进入机位…');
    try{
      await preload(entry.shot);
      if(t!==serial||host.hidden)return;
      deactivate();
      enter(entry);
    }catch(err){
      if(t!==serial)return;
      deactivate();status('未能载入机位');console.error(err)
    }
  }
  function drag(e){
    const r=box.getBoundingClientRect();mark((e.clientX-r.left)/Math.max(r.width,1));
  }
  input.oninput=()=>mark(+input.value*.001);
  input.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0)return;
    e.preventDefault();input.focus({preventScroll:true});
    input.setPointerCapture(e.pointerId);drag(e);
  };
  input.onpointermove=e=>{if(input.hasPointerCapture(e.pointerId))drag(e)};
  input.onpointerup=e=>{if(input.hasPointerCapture(e.pointerId)){drag(e);input.releasePointerCapture(e.pointerId)}};
  input.onkeydown=e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight')e.stopPropagation()};
  button.onclick=()=>activate();
  $('onlyPicture').onclick=deactivate;
  $('orbitFrame').onclick=orbit;
  new ResizeObserver(place).observe(stage);
  mark(position);
  host.classList.add('liveGallery');tool.hidden=false;
  return {activate,deactivate,picture,orbit,get active(){return active}};
}
