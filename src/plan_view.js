'use strict';
// Coordinates are in the Blender local ENU frame. Each pixel resolves to the
// first hit on the building mesh before any appearance or lighting is applied.
let axisDepth=null,selectedXYZ=null,ruler=false,anchors=[],siteFlag=false,shownIndex=-1;
function mapPane(open){
    siteFlag=open;
    $('locator').classList.toggle('isOpen',open);
    $('mapSwitch').setAttribute('aria-pressed',String(open));
}
function initLocator(paths){
    $('grounds').innerHTML=paths.map(v=>'<path class="'+v.layer+'" d="'+v.d+'"/>').join('');
    $('mapSwitch').onclick=()=>mapPane(!siteFlag);
    $('closeMap').onclick=()=>mapPane(false);
    $('tape').onclick=()=>toggleTape(!ruler);
    $('clean').onclick=()=>{anchors=[];paintMap();drawRuler()};
}
function locatePhoto(d){
    const c=d.cam,xy=c.pos;
    const v=c.viewBox;
    $('map').setAttribute('viewBox',v.join(' '));
    $('sector').setAttribute('points',c.field.map(p=>p[0]+','+(-p[1])).join(' '));
    const size=Math.max(1,Math.max(v[2],v[3])/465);
    const arrow=d.yaw===null?'':'<path d="M0 -19 7 -6 0 -9 -7 -6Z" fill="#174968" stroke="#fff" stroke-width="1.2"/>';
    $('agent').innerHTML=`<g transform="translate(${xy[0]} ${-xy[1]}) rotate(${d.yaw||0}) scale(${size})">${arrow}<circle r="7.5" fill="#174968" stroke="white" stroke-width="3"/></g>`;
    const head=d.yaw===null?'正北俯视':'朝向 '+String(Math.round(d.yaw)%360).padStart(3,'0')+'°';
    $('details').textContent=head+'　高 '+number(d.z)+' m';
    $('pager').textContent=d.chapter+'　/　'+d.num;
    selectedXYZ=null;anchors=[];shownIndex=-1;axisDepth=null;paintMap();drawRuler();
}
function samplePoint(q){
    const pt=sampleIndex(q.x,q.y);
    if(pt<0||!axisDepth||!mask[pt])return null;
    const d=items[current],c=d.cam;
    const u=pt%w+.625,v=Math.floor(pt/w)+.625;
    const z=d.depth[0]+(axisDepth[pt]-1)*d.depth[1];
    const x=u/w-.5,y=(h/2-v)/w+c.shift;
    const extent=c.width||z*36/c.mm;
    const p=c.pos.map((a,i)=>a+z*c.forward[i]+(c.right[i]*x+c.up[i]*y)*extent);
    return {xyz:p,texel:pt,u:u/w,v:v/h,group:mask[pt]};
}
function plotPoint(q){
    if(pinned||ruler)return;
    const hint=samplePoint(q);
    if(shownIndex===(hint?.texel??-1))return;
    shownIndex=hint?.texel??-1;selectedXYZ=hint;
    paintMap();
}
function paintMap(){
    const cur=ruler?anchors:(selectedXYZ?[selectedXYZ]:[]);
    const art=$('targets'),label=$('pointNote');
    board.dataset.points=JSON.stringify(cur.map(p=>[p.texel,p.group,...p.xyz.map(a=>+a.toFixed(5))]));
    if(!cur.length){
        art.replaceChildren();
        label.textContent=ruler?'在线稿上选取两点':'点选线稿，在图上定位';
        return;
    }
    const factor=Math.max(1,Math.max(...items[current].cam.viewBox.slice(2))/468);
    let html='';
    if(cur.length===2){
        const [a,b]=cur.map(q=>q.xyz);
        html=`<line x1="${a[0]}" y1="${-a[1]}" x2="${b[0]}" y2="${-b[1]}" stroke="#ba3b21" stroke-width="3.2"/>`;
    }
    cur.forEach((a,i)=>{
        let [x,y]=a.xyz;
        html+=`<circle cx="${x}" cy="${-y}" r="${7.2*factor}" fill="${i?'#8b2b1c':'#ce4828'}" stroke="white" stroke-width="${2.5*factor}"/>`;
    });
    art.innerHTML=html;
    const z=cur.map(a=>a.xyz[2].toFixed(1));
    label.textContent=ruler?(z.length===1?'A 点高约 '+z[0]+' m':'A 高 '+z[0]+' m　B 高 '+z[1]+' m'):'选中表面高约 '+z[0]+' m';
}
function toggleTape(open){
    clearMark();
    ruler=open;anchors=[];selectedXYZ=null;
    $('tape').setAttribute('aria-pressed',String(ruler));
    $('what').hidden=ruler;$('rulerReport').hidden=!ruler;
    board.classList.toggle('measuring',ruler);
    if(open)cut(1);
    paintMap();drawRuler();
}
function takeHit(q){
    const v=samplePoint(q);
    if(!v){
        $('readout').textContent='请在线稿一侧选择可见的建筑或地面。';
        return;
    }
    if(anchors.length===2)anchors=[];
    anchors.push(v);paintMap();drawRuler();
}
function drawRuler(){
    const out=$('measureLine'),label=$('readout');
    if(!ruler||anchors.length===0){
        out.setAttribute('hidden','');out.replaceChildren();
        label.textContent='在线稿上选两点，估算模型内的三维距离。';
        board.dataset.measure='';
        return;
    }
    const pins=anchors.map(a=>[dx+a.u*zoom*board.clientWidth,dy+a.v*zoom*board.clientHeight]);
    let html='';
    if(anchors.length===1){
        label.textContent='已选 A 点。请再点另一处表面。';
        board.dataset.measure='';
    }else{
        const [a,b]=anchors.map(s=>s.xyz);
        const flat=Math.hypot(b[0]-a[0],b[1]-a[1]),height=Math.abs(b[2]-a[2]);
        const d=Math.hypot(height,flat);
        const [p0,p1]=pins;
        html=`<line x1="${p0[0]}" y1="${p0[1]}" x2="${p1[0]}" y2="${p1[1]}" stroke="white" stroke-width="5.6"/><line x1="${p0[0]}" y1="${p0[1]}" x2="${p1[0]}" y2="${p1[1]}" stroke="#b34126" stroke-width="2.3"/>`;
        label.innerHTML=`<b>约 ${d.toFixed(1)} m</b><em>水平 ${flat.toFixed(1)} m</em><em>高差 ${height.toFixed(1)} m</em>`;
        board.dataset.measure=[d,flat,height].map(n=>n.toFixed(6)).join(' ');
    }
    for(let i=0;i<pins.length;i++){
        const [x,y]=pins[i],o=y>39?-21:21;
        const u=clamp(x,12,board.clientWidth-12);
        html+=`<circle cx="${x}" cy="${y}" r="4.7" fill="#bd4726" stroke="white" stroke-width="2"/>
            <g transform="translate(${u} ${y+o})"><circle r="10.6" fill="#9b341f" stroke="#fff" stroke-width="1.5"/><text fill="#fff" stroke="none" font-size="12px" font-weight="600" text-anchor="middle" dominant-baseline="central">${'AB'[i]}</text></g>`
    }
    out.innerHTML=html;out.removeAttribute('hidden');
}
