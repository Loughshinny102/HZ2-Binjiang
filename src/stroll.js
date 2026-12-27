// First-person view on the sampled ground of the display model.
// The collision mask is local to the artwork. It is not a public access map.
import * as T from 'three';
const $=id=>document.getElementById(id);
const RAD=Math.PI/180;
const clamp=(x,l,h)=>Math.min(Math.max(l,x),h);
const format=t=>String(Math.round(t)).padStart(3,'0');
export async function makeWalker(meta,camera,canvas,request,jumpTarget,toast,collapse,returnOrbit,surface){
  const grid=new Uint8Array(surface);
  const {x0,y0,w,h,dx,stops}=meta;
  if(grid.length!==w*h)throw Error('步行图层不完整');
  let active=false,firstStep=false;
  let x=0,y=0,z=0,yaw=0,pitch=0,mileage=0,nearest=null,fov=64;
  let drag=null,pad=null,stickX=0,stickY=0,lastFeedback=0;
  const keys=new Set(), taps=new Set(),picture=$('walkMap'),scope=$('mapPane'),position=$('walkDot');
  const area=[-138,-16,284,240];
  function toPixel(x,y){
    return [(x-area[0])*100/(area[2]-area[0]),(area[3]-y)*100/(area[3]-area[1])];
  }
  function cell(i,j){
    return i>=0&&i<w&&j>=0&&j<h?grid[i+j*w]:0;
  }
  function sample(u,v){return cell(Math.floor((u-x0)/dx),Math.floor((v-y0)/dx))}
  function nearestOpen(u,v){
    const a=(u-x0)/dx-.5,b=(v-y0)/dx-.5;
    const r=104;
    let best=r*r,p=null;
    for(let j=Math.max(0,Math.round(b)-r);j<=Math.min(h-1,Math.round(b)+r);j++){
      for(let i=Math.max(0,Math.round(a)-r);i<=Math.min(w-1,Math.round(a)+r);i++){
        const d=(a-i)**2+(b-j)**2;
        if(d>=best||!cell(i,j))continue;
        if(!cell(i+2,j)||!cell(i-2,j)||!cell(i,j+2)||!cell(i,j-2))continue;
        best=d;p=[x0+dx*(i+.5),y0+dx*(j+.5)];
      }
    }
    return p;
  }
  function nextStop(u,v){
    let closest=stops[0],d=1e12;
    for(const s of stops){
      let q=(s.point[0]-u)**2+(s.point[1]-v)**2;
      if(q<d){closest=s;d=q}
    }
    return closest;
  }
  function nearestStop(){
    let s=nextStop(x,y);
    if(s===nearest)return;
    nearest=s;
    const key=s.key;
    const title=s.key==='corner'?'教学楼下':s.title;
    jumpTarget(key,title);
    $('walkSelect').value=key;
    for(const p of scope.querySelectorAll('button[data-location]'))p.classList.toggle('current',p.dataset.location===key);
  }
  function mapShow(flag){
    scope.classList.toggle('large',flag);
    $('mapExpand').setAttribute('aria-expanded',flag+'');
    $('mapExpand').title=flag?'收起全图':'展开全图';
    $('mapExpand').ariaLabel=$('mapExpand').title;
    $('walkHUD').classList.toggle('expanded',flag);
    if(flag){collapse();clearKeys()}
  }
  function push(pos,bearing,look,announce){
    const ground=sample(pos[0],pos[1]);
    if(!ground)return false;
    clearKeys();mapShow(false);drag=null;
    [x,y]=pos;z=ground*.01-.25+1.63;
    yaw=bearing*RAD;pitch=look*RAD;
    nearest=null;nearestStop();
    if(announce)toast(announce,1400);
    setLens(64);request();return true;
  }
  function jump(key,talk=true){
    const spot=stops.find(s=>s.key===key)||stops[0];
    const name=spot.key==='corner'?'教学楼下 · 一层':spot.title;
    return push(spot.point,spot.yaw,spot.pitch,talk?name:'');
  }
  function setLens(angle){
    fov=clamp(angle,32,86);
    camera.fov=fov;camera.updateProjectionMatrix();request();
  }
  function moveEast(step){
    if(!sample(x+step,y))return false;
    x+=step;return true;
  }
  function moveNorth(step){
    if(!sample(x,y+step))return false;
    y+=step;return true;
  }
  function walk(east,north){
    const mag=Math.hypot(east,north);
    if(!mag)return;
    const n=Math.ceil(mag/.046);
    const a=x,b=y;
    for(let t=0;t<n;t++){
      if(Math.abs(east)>Math.abs(north)){moveEast(east/n);moveNorth(north/n)}
      else{moveNorth(north/n);moveEast(east/n)}
    }
    const dist=Math.hypot(x-a,y-b);mileage+=dist;
    if(dist<mag*.089&&performance.now()-lastFeedback>5400){
      toast('已到模型通行边界 · 可转向或点小地图换位',1420);
      lastFeedback=performance.now();
    }
  }
  function flag(...codes){return codes.some(k=>keys.has(k)||taps.has(k))?1:0}
  function step(dt){
    // Ignore the preceding idle interval on the first motion frame.
    const d=firstStep?1/60:clamp(dt,taps.size?1/60:.0001,.136);
    firstStep=false;
    const side=flag('KeyD')-flag('KeyA')+stickX;
    const front=flag('KeyW','ArrowUp')-flag('KeyS','ArrowDown')+stickY;
    const turn=flag('ArrowRight','KeyE')-flag('ArrowLeft','KeyQ');
    yaw+=turn*d*1.25;
    const speed=(flag('ShiftLeft','ShiftRight')?5.8:pad?3.6:2.72)*d/Math.max(1,Math.hypot(side,front));
    taps.clear();
    walk((front*Math.sin(yaw)+side*Math.cos(yaw))*speed,(front*Math.cos(yaw)-side*Math.sin(yaw))*speed);
    const ground=sample(x,y);
    const height=1.63+ground*.01-.25;
    z=T.MathUtils.damp(z,height,11.,d);
    if(Math.abs(z-height)<.00045)z=height;
    camera.position.set(x,z,-y);
    camera.rotation.set(pitch,-yaw,0,'YXZ');
    const heading=(yaw/RAD%360+360)%360;
    const [a,b]=toPixel(x,y);
    position.style.left=a+'%';position.style.top=b+'%';
    position.style.transform='translate(-50%,-50%) rotate('+yaw+'rad)';
    $('heading').textContent=format(heading%360===0?0:Math.round(heading)%360)+'°';
    $('walkDistance').textContent=Math.round(mileage)+' m';
    nearestStop();
    $('world').dataset.walk=[nearest.key,x.toFixed(4),y.toFixed(4),z.toFixed(4),heading.toFixed(3),(pitch/RAD).toFixed(2),mileage.toFixed(3),fov,ground].join(' ');
    return !!(front||side||turn||Math.abs(z-height)>.0001);
  }
  function clearPad(){
    stickX=0;stickY=0;pad=null;$('thumb').style.transform='';
  }
  function clearKeys(){firstStep=false;keys.clear();taps.clear();clearPad();drag=null}
  function key(e){
    if(!active||e.isComposing||e.defaultPrevented||e.target.closest?.('textarea,select,dialog,input:not([type=checkbox]),[contenteditable=true]'))return false;
    if(!['KeyW','KeyA','KeyS','KeyD','KeyQ','KeyE','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','ShiftLeft','ShiftRight'].includes(e.code))return false;
    e.preventDefault();
    if(e.repeat||keys.has(e.code))return true;
    if(!e.code.startsWith('Shift')){
      if(scope.classList.contains('large'))mapShow(false);
      if(!pad&&![...keys].some(key=>!key.startsWith('Shift')))firstStep=true;
      taps.add(e.code);
    }
    keys.add(e.code);
    request();return true;
  }
  addEventListener('keyup',e=>{keys.delete(e.code)});
  addEventListener('blur',clearKeys);document.addEventListener('visibilitychange',clearKeys);
  canvas.addEventListener('pointerdown',e=>{
    if(!active)return;
    e.preventDefault();
    if(scope.classList.contains('large'))mapShow(false);
    collapse();$('walkSelect').blur();
    drag={id:e.pointerId,x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener('pointermove',e=>{
    if(!active||!drag||e.pointerId!==drag.id)return;
    const gain=(e.pointerType==='touch'?1.906:1.365)*fov*RAD/Math.max(320,innerHeight);
    yaw-=(e.clientX-drag.x)*gain;
    pitch=clamp(pitch+(e.clientY-drag.y)*gain,-1.48,1.48);
    drag.x=e.clientX;drag.y=e.clientY;request();
  });
  for(const ev of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(ev,e=>{
    if(drag?.id===e.pointerId)drag=null;
  });
  canvas.addEventListener('wheel',e=>{
    if(!active)return;
    e.preventDefault();setLens(fov+clamp(e.deltaY*.062,-9,9));
  },{passive:false});
  canvas.addEventListener('contextmenu',e=>{if(active)e.preventDefault()});
  const joystick=$('joystick');
  function touch(e){
    if(!active||pad!==e.pointerId)return;
    const box=joystick.getBoundingClientRect(),radius=box.width*.314;
    const dx=e.clientX-(box.left+box.width/2),dy=e.clientY-(box.top+box.height/2);
    const len=Math.max(radius,Math.hypot(dx,dy));
    stickX=dx/len;stickY=-dy/len;
    if(Math.hypot(dx,dy)<4){stickX=0;stickY=0}
    $('thumb').style.transform='translate('+stickX*radius+'px,'+-stickY*radius+'px)';
    request();
  }
  joystick.addEventListener('pointerdown',e=>{
    if(!active)return;
    e.preventDefault();collapse();mapShow(false);firstStep=true;pad=e.pointerId;joystick.setPointerCapture(pad);touch(e);
  });
  joystick.addEventListener('pointermove',touch);
  for(const ev of ['lostpointercapture','pointercancel','pointerup'])joystick.addEventListener(ev,e=>{if(e.pointerId===pad)clearPad()});
  for(const spot of stops){
    const s=document.createElement('option');s.value=spot.key;
    s.textContent=spot.key==='corner'?'教学楼下':spot.title;$('walkSelect').append(s);
    const b=document.createElement('button');
    const [a,c]=toPixel(...spot.point);b.style.left=a+'%';b.style.top=c+'%';
    b.dataset.location=spot.key;b.title=s.textContent;b.ariaLabel=s.textContent;
    b.onclick=()=>jump(spot.key);scope.append(b);
  }
  $('walkSelect').onchange=e=>{jump(e.target.value);e.target.blur()};
  $('walkSelect').onfocus=clearKeys;
  $('mapExpand').onclick=()=>mapShow(!scope.classList.contains('large'));
  $('mapDismiss').onclick=()=>mapShow(false);
  $('walkExit').onclick=returnOrbit;
  picture.addEventListener('click',e=>{
    if(!scope.classList.contains('large')){mapShow(true);return}
    const box=picture.getBoundingClientRect();
    const X=area[0]+(e.clientX-box.left)*(area[2]-area[0])/box.width;
    const Y=area[3]-(e.clientY-box.top)*(area[3]-area[1])/box.height;
    const q=nearestOpen(X,Y);
    if(q)push(q,yaw/RAD,pitch/RAD,'移至附近地面');
    else toast('请点选校内开阔的地面',1540);
  });
  return {
    get active(){return active},get yaw(){return yaw},get center(){return new T.Vector3(x,z,-y)},
    get expanded(){return scope.classList.contains('large')},
    enter(spot){active=true;mileage=0;jump(spot,false);$('walkHUD').hidden=false},
    leave(){active=false;clearKeys();mapShow(false);$('walkHUD').hidden=true;delete $('world').dataset.walk},
    startAt(x,y){return nextStop(x,y).key},
    readyAt(px,py){return !!sample(px,py)},
    recall(eye,heading,tilt,lens){
      if(!active||!push(eye,heading,tilt,''))return false;
      if(Number.isFinite(eye[2])&&Math.abs(z-eye[2])<.33)z=eye[2];
      setLens(lens);return true;
    },
    step,key,clearKeys,jump,hideMap:()=>mapShow(false),
    zoom(q){setLens(fov*Math.sqrt(q))}
  };
}

