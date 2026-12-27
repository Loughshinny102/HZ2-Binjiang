// SPDX-License-Identifier: GPL-3.0-or-later
// Translate a Three.js orbit rig along the centre ray and its local right.
// Both the lightweight viewer and the full scene use this same integrator.
// Distances are metres and elapsed times are milliseconds.
export function cameraKeys({camera,controls,lower,upper,plan,allowed,begin,request,finish}) {
  const held=new Set(), taps=new Set();
  let last=0,run=false,boost=false;
  const right=camera.position.clone(),front=right.clone(),axis=right.clone();
  const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
  const directions=['KeyW','KeyA','KeyS','KeyD'];
  function clear(){
    held.clear();taps.clear();last=0;boost=false;
    if(run){run=false;finish();request()}
  }
  function key(e){
    if(e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||e.isComposing)return false;
    if(e.target.closest?.('textarea,select,input:not([type=checkbox]),[contenteditable=true],dialog'))return false;
    const code=e.code;
    if(code==='ShiftLeft'||code==='ShiftRight'){
      if(run)boost=true;
      return false;
    }
    if(!directions.includes(code)||!allowed())return false;
    e.preventDefault();
    if(e.repeat||held.has(code))return true;
    if(!run){
      begin();run=true;
      // A short tap still moves on slow hardware, even when the two key
      // events arrive before the first scheduled animation frame.
      last=0;
    }
    held.add(code);taps.add(code);boost=e.shiftKey;request();
    return true;
  }
  function up(e){
    if(e.code==='ShiftLeft'||e.code==='ShiftRight')boost=e.shiftKey;
    if(!held.delete(e.code))return;
    if(!held.size&&!taps.size)clear();
    else request();
  }
  function step(time){
    if(!run)return false;
    if(!allowed()){clear();return false}
    const on=k=>Number(held.has(k)||taps.has(k));
    const ahead=on('KeyW')-on('KeyS'), side=on('KeyD')-on('KeyA');
    const dt=last?clamp((time-last)*.001,taps.size?1/60:0,.095):1/60;
    last=time;taps.clear();
    const norm=Math.hypot(ahead,side);
    if(norm>0&&dt>0){
      const p=camera.position, t=controls.target;
      const r=axis.subVectors(t,p).length();
      axis.multiplyScalar(1/Math.max(r,.0001));
      const yaw=controls.getAzimuthalAngle();
      right.set(Math.cos(yaw),0,-Math.sin(yaw));
      const map=plan();
      if(map){
        // Zoom is a separate action on the orthographic plan.
        front.set(-Math.sin(yaw),0,-Math.cos(yaw));
      }else{
        // The controller tracks the centre of shifted photographic lenses.
        // A UI view offset in overview mode also shifts the screen centre.
        const m=camera.projectionMatrix.elements;
        front.set(m[8]/m[0],m[9]/m[5],-1).applyQuaternion(camera.quaternion).normalize();
      }
      const span=2*r*Math.tan(Math.PI*camera.fov/360);
      const speed=map?clamp(span*.32,3.4,165):
        clamp(Math.min(r*.24,Math.max(4,p.y*.68)),3.25,86);
      const scale=dt*speed*(boost?2.8:1)/norm;
      const lo=controls.minDistance,hi=controls.maxDistance;
      const h0=Math.max(.45,lower.y-Math.max(lo*axis.y,hi*axis.y));
      const h1=upper.y-Math.min(lo*axis.y,hi*axis.y);
      const dh=front.y*ahead*scale;
      p.y=clamp(p.y+dh,Math.min(p.y,h0),Math.max(p.y,h1));
      // If the pivot reaches the ground, let it slide along the ray.
      // This keeps the heading fixed and prevents underground cameras.
      let radius=r;
      if(Math.abs(axis.y)>1e-9){
        const a=(lower.y-p.y)/axis.y, b=(upper.y-p.y)/axis.y;
        radius=clamp(clamp(r,Math.min(a,b),Math.max(a,b)),lo,hi);
      }
      p.x+=scale*(front.x*ahead+right.x*side);
      p.z+=scale*(front.z*ahead+right.z*side);
      t.copy(p).addScaledVector(axis,radius);
      t.clamp(lower,upper);
      p.copy(t).addScaledVector(axis,-radius);
    }
    if(!held.size)clear();
    return run&&norm>0;
  }
  addEventListener('keyup',up);
  addEventListener('blur',clear);
  addEventListener('pagehide',clear);
  document.addEventListener('visibilitychange',clear);
  document.addEventListener('focusin',e=>{
    if(e.target.closest?.('textarea,select,input:not([type=checkbox]),[contenteditable=true],dialog'))clear();
  });
  return {key,step,clear,get active(){return run}};
}
