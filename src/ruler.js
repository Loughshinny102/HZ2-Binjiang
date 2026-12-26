/* Measure the first real visible campus surface on each ray. Axes follow
   the glTF export (+x east, +y up, -z north), all distances in metres. */
import * as T from 'three';
export function makeRuler({db,camera,canvas,pickables,stop,hideCards,toast,request,visibility,walking,snapshot}){
 const $=id=>document.getElementById(id);
 let enabled=false,wasTrees=true,down=null,lastTap=0,lastXY=null,points=[];
 const active=new Set(),ray=new T.Raycaster(),index=new WeakMap();
 let faces=0;
 for(const mesh of pickables){
   let z=mesh;
   while(z&&!z.userData.zone)z=z.parent;
   if(!z||z.userData.kind!=='architecture')continue;
   const zone=z.userData.zone,key=zone+'/'+mesh.material.name;
   const range=db.runs[key],n=(mesh.geometry.index?.count??mesh.geometry.getAttribute('position').count)/3;
   if(!range||!Number.isInteger(n)||range.at(-1)[0]!==n)throw Error('Surface index mismatch '+key);
   index.set(mesh,range);faces+=n;
 }
 if(faces!==db.faces)throw Error('Missing campus faces '+faces+'/'+db.faces);
 const plate=$('ruler'),line=$('measureLine'),hint=$('mHint'),list=$('mPoints');
 plate.dataset.faces=faces;plate.dataset.groups=db.names.length;
 const f=n=>(Math.abs(n)<.005?0:n).toFixed(2),rise=n=>(n>.00499?'+':'')+f(n);
 function shown(o){for(;o;o=o.parent)if(!o.visible)return false;return true}
 function info(){
   if(points.length<2)return null;
   const [a,b]=points.map(x=>x.p),de=b.x-a.x,dn=a.z-b.z,dz=b.y-a.y,d=Math.hypot(de,dn);
   return {d,dz,L:Math.hypot(d,dz),foot:new T.Vector3(b.x,a.y,b.z)};
 }
 function details(){
   list.replaceChildren();const v=info();
   const coords=[];
   for(const [i,r] of points.entries()){
     const p=r.p;
     const row=document.createElement('div');
     const tag=document.createElement('i'),label=document.createElement('span'),z=document.createElement('small');
     tag.textContent='AB'[i];label.textContent=r.title;z.textContent='高 '+f(p.y);
     row.title=r.area+'　'+r.title+'　东 '+f(p.x)+'　北 '+f(-p.z)+'　高 '+f(p.y)+' 米';
     row.append(tag,label,z);list.append(row);
     coords.push({east:p.x,north:-p.z,up:p.y,group:r.id,face:r.face,part:r.key});
   }
   plate.dataset.hits=JSON.stringify(coords);
   $('mTotals').hidden=!v;
   if(v){$('mFlat').textContent=f(v.d);$('mRise').textContent=rise(v.dz);$('mDist').textContent=f(v.L)}
   $('mReset').disabled=$('mUndo').disabled=$('mShot').disabled=!points.length;
   hint.hidden=!!v;
   hint.textContent=points.length?'可旋转或缩放后，再点一处取 B 点。':'点击建筑、地面或水面取点。拖动仍可旋转，树冠不参与量距。';
   $('mNote').textContent=v?'模型估算 · 再点一处重选':'模型估算 · 高度相对本地零面';
   paint();
 }
 function toggle(force=!enabled){
   if(force===enabled||walking()&&force)return;
   plate.classList.remove('compact');$('mMin').setAttribute('aria-expanded','true');enabled=force;stop();hideCards();active.clear();down=null;lastXY=null;
   $('meter').setAttribute('aria-pressed',String(enabled));
   plate.hidden=line.hidden=!enabled;document.body.classList.toggle('measuring',enabled);
   if(enabled){wasTrees=$('trees').checked;$('trees').checked=false}
   else $('trees').checked=wasTrees;
   points=[];details();visibility();request();
 }
 function clear(){points=[];lastXY=null;details();request()}
 function undo(){points.pop();lastXY=null;details();request()}
 function pick(x,y){
   const b=canvas.getBoundingClientRect();
   if(!b.width||!b.height)return;
   ray.setFromCamera(new T.Vector2((x-b.left)*2/b.width-1,1-(y-b.top)*2/b.height),camera);
   ray.near=camera.near;ray.far=camera.far;
   const hits=ray.intersectObjects(pickables.filter(o=>index.has(o)&&shown(o)),false);
   const h=hits.find(hit=>Math.abs(hit.point.clone().project(camera).z)<=1);
   if(!h){toast('请在校内的模型表面取点');return}
   const list=index.get(h.object);
   let lo=0,hi=list.length-1;
   while(lo<hi){const mid=(lo+hi)>>1;if(h.faceIndex<list[mid][0])hi=mid;else lo=mid+1}
   const id=list[lo][1], [title,zone,key]=db.names[id];
   if(points.length===1&&points[0].p.distanceTo(h.point)<.011){toast('两点过近，请放大后再选择');return}
   if(points.length===2)points=[];
   points.push({p:h.point,o:h.object,id,key,face:h.faceIndex,title,area:db.zones[zone]});
   details();request();
 }
 function rect(c,x,y,w,h,r,color){
   c.fillStyle=color;c.beginPath();c.roundRect(x,y,w,h,r);c.fill();
 }
 function draw(c,w,h,factor,save=false){
   const u=w/factor,v=h/factor;
   c.save();c.scale(factor,factor);c.lineCap='round';c.lineJoin='round';
   const proj=p=>{
     const q=p.clone().project(camera);
     return {x:(1+q.x)*u*.5,y:(1-q.y)*v*.5,z:q.z,ok:Math.abs(q.z)<=1};
   };
   const xy=points.map(r=>proj(r.p)), summary=info();
   const reserved=save?[]:['switches','ruler','dock','brand','walk','help'].map(k=>$(k).getBoundingClientRect()).filter(r=>r.width&&r.height);
   const clearRect=(x,y,w,h)=>x-w>=3&&x+w<=u-3&&y-h>=3&&y+h<=v-3&&!reserved.some(r=>x+w>r.left-5&&x-w<r.right+5&&y+h>r.top-5&&y-h<r.bottom+5);
   let plateTag=null;
   const visible=xy.every(p=>p.ok&&p.x>=0&&p.x<=u&&p.y>=0&&p.y<=v);
   if(save&&!visible){c.restore();return false}
   function path(pairs,col,l,dash=[]){
     if(pairs.some(p=>!p.ok))return;
     c.setLineDash(dash);c.strokeStyle=col;c.lineWidth=l;c.beginPath();
     for(const [j,q] of pairs.entries())j?c.lineTo(q.x,q.y):c.moveTo(q.x,q.y);
     c.stroke();c.setLineDash([]);
   }
   function text(a,x,y,sz,weight,color,align='left'){
     c.fillStyle=color;c.font=weight+' '+sz+'px "Segoe UI","Microsoft YaHei UI",sans-serif';
     c.textBaseline='middle';c.textAlign=align;c.fillText(a,x,y);
   }
   if(summary){
     const [a,b]=xy,F=proj(summary.foot);
     if(Math.abs(summary.dz)>.14&&summary.d>.15){
       path([a,F,b],'#101d2785',3.5,[4,5]);path([a,F,b],'#fffcf2',1.7,[4,5]);
     }
     path(xy,'#fffcf1f0',5);path(xy,'#ac432e',2.6);
     if(a.ok&&b.ok){
       const dx=b.x-a.x,dy=b.y-a.y,len=Math.hypot(dx,dy)||1;
       const normalX=Math.sign(dx||1)*dy/len,normalY=-Math.abs(dx)/len;
       const label=f(summary.L)+' m';
       c.font='650 13px "Segoe UI",sans-serif';const sz=c.measureText(label).width+22;
       const offset=9+Math.abs(normalX)*sz*.5+Math.abs(normalY)*13;
       for(const t of [.5,.36,.64,.24,.76]){
         for(const sign of [1,-1]){
           const x=a.x+dx*t+normalX*offset*sign,y=a.y+dy*t+normalY*offset*sign;
           if(!clearRect(x,y,sz*.5,13)||xy.some(p=>Math.abs(p.x-x)<sz*.5+13&&Math.abs(p.y-y)<28))continue;
           rect(c,x-sz/2,y-13,sz,26,7,'#132c3deb');text(label,x,y+.5,13,650,'white','center');
           plateTag={x,y,w:sz};break;
         }
         if(plateTag)break;
       }
     }
   }
   for(const [i,q] of xy.entries()){
     if(!q.ok||q.x<0||q.x>u||q.y<0||q.y>v)continue;
     const color=i?'#b2432c':'#136570';
     const circle=(x,y,r,col)=>{c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()};
     const sign=xy.length===2?(q.x>xy[1-i].x?1:-1):(q.x<u*.5?1:-1);
     let pos=null;
     for(const [dx,dy]of [[sign*18,20],[sign*18,-20],[-sign*18,-20],[-sign*18,20],[0,29],[0,-29],[sign*34,0],[-sign*34,0],[sign*52,0],[-sign*52,0],[0,-61],[0,61]]){
       const x=q.x+dx,y=q.y+dy;
       if(!clearRect(x,y,12,12)||plateTag&&Math.abs(plateTag.x-x)<plateTag.w*.5+15&&Math.abs(plateTag.y-y)<28)continue;
       pos={x,y};reserved.push({left:x-12,right:x+12,top:y-12,bottom:y+12});break;
     }
     if(!pos){circle(q.x,q.y,5.2,'white');circle(q.x,q.y,3.25,color);continue}
     const {x,y}=pos;
     const link=[q,{x,y,ok:true}];path(link,'#fff',3.8);path(link,color,2);
     circle(x,y,12,'#fff');circle(x,y,10.4,color);text('AB'[i],x,y+.2,12,700,'#fff','center');
     circle(q.x,q.y,5.2,'white');circle(q.x,q.y,3.25,color);
   }
   if(save){
     const W=Math.min(344,u-40),H=summary?151:92;
     const options=[[19,19],[u-W-19,19],[19,v-H-19],[u-W-19,v-H-19]];
     const score=([x,y])=>{
       let s=1e9;
       for(let j=0;j<=32;j++){
         let q=j/32,B=xy.at(-1),X=xy[0].x*(1-q)+B.x*q,Y=xy[0].y*(1-q)+B.y*q;
         s=Math.min(s,Math.max(Math.abs(x+W/2-X)-W/2,Math.abs(y+H/2-Y)-H/2));
       }
       return s;
     };
     const [x,y]=options.sort((a,b)=>score(b)-score(a))[0];
     rect(c,x,y,W,H,12,'#fffef9f5');
     text('杭州二中  /  滨江校区',x+15,y+21,15,650,'#182e40');
     text('模型估算  ·  米',x+W-15,y+21,12,600,'#a3402e','right');
     for(let j=0;j<points.length;j++){
       const Y=y+49+24*j;
       let t=points[j].title;
       c.font='500 12px "Segoe UI","Microsoft YaHei UI",sans-serif';
       while(t.length&&c.measureText(t+'…').width>W-135)t=t.slice(0,-1);
       text('AB'[j],x+15,Y,13,700,j?'#ac432e':'#146674');
       text(t+(t===points[j].title?'':'…'),x+36,Y,12,500,'#233a47');
       text('高 '+f(points[j].p.y),x+W-15,Y,12,600,'#233a47','right');
     }
     if(summary){
       rect(c,x+15,y+90,W-30,1,.5,'#cfd6d8');
       for(const [j,t] of ['水平','高差 B−A','直线'].entries()){
         const X=x+15+j*(W-18)/3;
         text(t,X,y+107,11,500,'#49616e');
         text([f(summary.d),rise(summary.dz),f(summary.L)][j],X,y+129,18,650,j===2?'#ac432e':'#213b49');
       }
     }else text('高度相对模型本地零面',x+15,y+72,11,500,'#536572');
   }
   c.restore();return true;
 }
 function paint(){
   if(!enabled)return;
   if(points.some(q=>!shown(q.o))){clear();toast('所选表面已隐藏，请重新选点');return}
   const scale=Math.min(devicePixelRatio,2),w=Math.round(innerWidth*scale),h=Math.round(innerHeight*scale);
   if(line.width!==w||line.height!==h){line.width=w;line.height=h}
   const c=line.getContext('2d');c.clearRect(0,0,w,h);
   if(points.length)draw(c,w,h,scale);
 }
 function save(c,w,h){
   if(!enabled||!points.length)return false;
   return draw(c,w,h,Math.min(Math.max(w,h)/1470,Math.min(w,h)/405),true);
 }
 canvas.addEventListener('pointerdown',e=>{
   if(!enabled)return;
   active.add(e.pointerId);
   down=active.size===1&&e.button===0?{x:e.clientX,y:e.clientY,id:e.pointerId,t:performance.now()}:null;
 },true);
 canvas.addEventListener('pointermove',e=>{if(down&&Math.hypot(e.clientX-down.x,e.clientY-down.y)>6)down=null},true);
 canvas.addEventListener('pointercancel',e=>{active.delete(e.pointerId);down=null},true);
 canvas.addEventListener('pointerup',e=>{
   active.delete(e.pointerId);const a=down;down=null;
   if(!enabled||!a||a.id!==e.pointerId||performance.now()-a.t>700||Math.hypot(e.clientX-a.x,e.clientY-a.y)>6)return;
   const now=performance.now();
   if(lastXY&&now-lastTap<370&&Math.hypot(lastXY.x-e.clientX,lastXY.y-e.clientY)<9)return;
   lastTap=now;lastXY={x:e.clientX,y:e.clientY};pick(e.clientX,e.clientY);
 },true);
 window.addEventListener('blur',()=>{active.clear();down=null});
 $('meter').onclick=()=>{active.clear();toggle()};
 $('mReset').onclick=clear;$('mUndo').onclick=undo;
 $('mMin').onclick=()=>{
   const short=plate.classList.toggle('compact');
   $('mMin').setAttribute('aria-expanded',String(!short));
   $('mMin').title=short?'展开结果':'收起结果';paint();request();
 };
 $('mClose').onclick=()=>toggle(false);
 $('mShot').onclick=()=>{if(points.length){stop();snapshot(null,true)}};
 return {get active(){return enabled},toggle,undo,paint,save};
}
