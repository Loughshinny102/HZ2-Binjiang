'use strict';
const $=id=>document.getElementById(id);
const {items,groups,home,plan}=JSON.parse($('plates').textContent);
$('plates').remove();$('home').href=home;
const board=$('board'),bar=$('rule'),canvas=$('paint'),status=$('object'),tip=$('tips');
const w=1920,h=1080,ctx=canvas.getContext('2d');
canvas.width=w;canvas.height=h;
let current=-1,serial=0,side=.5,zoom=1,dx=0,dy=0,pinned=0,hovered=0,mask=null,blit=null,ready=false;
let mark=0,pinch=null,drag=null,pt=new Map(),lastTap=0;
const clamp=(v,a,b)=>Math.min(Math.max(a,v),b);
const number=v=>Number(v).toLocaleString('en',{maximumFractionDigits:2});
const linkIndex=()=>Math.max(0,items.findIndex(q=>q.key===(location.hash.slice(1)||'hero')));
function cut(t){
    if(t===0&&ruler)toggleTape(false);
    side=clamp(t,0,1);
    board.style.setProperty('--edge',100*side+'%');
    bar.hidden=side===1||side===0;
    bar.setAttribute('aria-valuenow',Math.round(100*side));
    bar.setAttribute('aria-valuetext','线稿 '+Math.round(100*side)+'%');
    $('rawFlag').hidden=side*board.clientWidth<133;
    $('lightFlag').hidden=(1-side)*board.clientWidth<142;
    for(const [id,yes]of [['raw',side===1],['light',!side],['split',side>0&&side<1]])$(id).setAttribute('aria-pressed',String(yes));
    if(!side){pinned=0;display(0)}
    if(!pinned&&!hovered)instruction();
}
function bound(){
    const a=board.clientWidth,b=board.clientHeight;
    dx=clamp(dx,(1-zoom)*a,0);dy=clamp(dy,(1-zoom)*b,0);
    const css='translate('+dx+'px,'+dy+'px) scale('+zoom+')';
    $('base').style.transform=css;$('overlay').style.transform=css;
    $('ratio').textContent=Math.round(zoom*100)+'%';
    $('plus').disabled=zoom>=6.;$('minus').disabled=zoom<=1.0001;
    board.classList.toggle('minify',zoom>1.01);drawRuler();
}
function magnify(z,x,y){
    if(x===undefined){x=board.clientWidth/2;y=board.clientHeight/2}
    const next=clamp(z,1,6);
    dx=x-(x-dx)*next/zoom;dy=y-(y-dy)*next/zoom;
    zoom=next;bound();
}
function fit(){
    const outer=$('visual');
    const H=outer.clientHeight-parseFloat(getComputedStyle(outer).paddingBottom);
    const next=Math.max(1,Math.min(outer.clientWidth,H*16/9));
    const old=board.clientWidth||next;
    board.style.width=next+'px';board.style.height=(next*9/16)+'px';
    dx*=next/old;dy*=next/old;
    bound();cut(side);
}
function instruction(){
    status.textContent=side===0?'切换到线稿或对照模式，点选模型构件。':side===1?'在线稿上点选构件，再点一次取消高亮。':'拖动分界线，在线稿上点选构件。';
}
function display(id){
    if(hovered===id&&id===0){instruction();return}
    if(hovered!==id){
        hovered=id;board.dataset.component=String(id);
        if(!id){ctx.clearRect(0,0,w,h);instruction()}
        else{
            const [area,name]=groups[id];
            let region=document.createElement('span');region.textContent=area;
            const strong=document.createElement('b');strong.textContent=name;
            status.replaceChildren(region,strong);
            status.title=area+' / '+name;
            // Write only the selected mesh group. Pixel ids never leave this tab.
            if(!blit)blit=ctx.createImageData(w,h);
            const out=new Uint32Array(blit.data.buffer);
            for(let i=0;i<out.length;i++)out[i]=mask[i]===id?0xff215ffc:0;
            ctx.putImageData(blit,0,0);
        }
    }
    if(!id)status.title='';
    $('unlock').hidden=!pinned;
    board.dataset.pin=String(pinned);
}
function clearMark(){
    pinned=0;display(0);$('unlock').hidden=true;
    board.dataset.pin='0';board.dataset.component='0';
    selectedXYZ=null;shownIndex=-1;paintMap();
}
function sampleIndex(x,y){
    if(!mask||!ready||x<0||y<0||x>=side*board.clientWidth||y>=board.clientHeight)return -1;
    const u=Math.floor((x-dx)*w/(zoom*board.clientWidth));
    const v=Math.floor((y-dy)*h/(zoom*board.clientHeight));
    return (u>=0&&u<w&&v>=0&&v<h)?u+v*w:-1;
}
function point(ev){
    const rect=board.getBoundingClientRect();
    return {x:ev.clientX-rect.left,y:ev.clientY-rect.top,id:ev.pointerId};
}
function showLocal(q){
    if(pinned||drag||pinch||ruler)return;
    display(mask?.[sampleIndex(q.x,q.y)]||0);plotPoint(q);
}
function decodeIndex(img){
    const temp=document.createElement('canvas');temp.width=w;temp.height=h;
    const g=temp.getContext('2d',{willReadFrequently:true});
    g.drawImage(img,0,0);
    const bytes=g.getImageData(0,0,w,h).data,v=new Uint16Array(w*h);
    const seen=new Set();axisDepth=new Uint16Array(w*h);
    for(let i=0;i<v.length;i++){
        const code=bytes[4*i]+256*(bytes[4*i+1]&1);
        axisDepth[i]=(bytes[4*i+1]>>1)+(bytes[4*i+2]<<7);
        v[i]=code;seen.add(code);
    }
    const expected=items[current].ids;
    if(seen.size!==expected.length||!expected.every(q=>seen.has(q)))throw Error('Component index failed');
    board.dataset.groups=seen.size;
    temp.width=temp.height=1;
    return v;
}
async function select(index,force=false){
    const i=(index+items.length)%items.length;
    if(i===current&&!force)return;
    const token=++serial,d=items[i];current=i;ready=false;
    locatePhoto(d);
    board.dataset.ready='loading';board.dataset.key=d.key;
    $('progress').hidden=false;$('progress').textContent='载入线稿与原图';
    $('num').textContent=d.num;$('title').textContent=d.title;
    $('select').value=String(i);
    $('openDrawing').href=d.drawing;$('openPhoto').href=d.name;
    $('pano').href='HZ2_Panorama.html#'+d.link;
    $('model').href='HZ2_Binjiang.html'+(d.link.startsWith('skywalk')?(d.link.endsWith('-dusk')?'#skywalk-dusk':''):'#walk-'+d.link);
    $('lens').textContent=(d.f?'焦距 '+number(d.f)+' mm':'正射幅宽 '+d.width+' m')+'　·　机位高 '+number(d.z)+' m';
    document.title=d.title+' · 建筑读图 ｜ 杭州二中';
    if(location.hash!=='#'+d.key)history.replaceState(null,'','#'+d.key);
    for(const [j,el]of [...$('thumbs').children].entries()){
        if(j===i)el.setAttribute('aria-current','true');else el.removeAttribute('aria-current')
    }
    const active=$('thumbs').children[i];
    $('thumbs').scrollLeft=active.offsetLeft-$('thumbs').clientWidth/2+active.clientWidth/2;
    clearMark();zoom=1;dx=dy=0;fit();mask=null;lastTap=0;
    const m=new Image();
    $('photo').alt=d.title+' · Cycles';$('drawing').alt=d.title+' · 建筑线稿';
    try{
        $('photo').src=d.name;$('drawing').src=d.drawing;m.src=d.index;
        await Promise.all([$('photo').decode(),$('drawing').decode(),m.decode()]);
        if(token!==serial)return;
        mask=decodeIndex(m);
        ready=true;board.dataset.ready='yes';$('progress').hidden=true;
    }catch(e){
        if(token!==serial)return;
        console.error(e);board.dataset.ready='error';
        $('progress').textContent='请将线稿、渲染图和预览文件保留在原有文件夹中。';
    }
}
initLocator(plan);
let chapter=-1,opt;
items.forEach((d,i)=>{
    if(chapter!==d.chapter){chapter=d.chapter;opt=document.createElement('optgroup');opt.label=chapter;$('select').append(opt)}
    opt.append(new Option(d.num+'　'+d.title,String(i)));
    const b=document.createElement('button');b.type='button';
    b.title=d.title;b.setAttribute('aria-label',d.num+' '+d.title);
    const img=document.createElement('img');img.alt='';img.src=d.thumb;img.draggable=false;
    const index=document.createElement('span');index.textContent=d.num;
    b.append(img,index);b.onclick=()=>select(i);$('thumbs').append(b);
});
$('select').onchange=e=>select(+e.target.value);
$('thumbs').addEventListener('wheel',e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)){e.preventDefault();$('thumbs').scrollLeft+=e.deltaY}},{passive:false});
$('raw').onclick=()=>cut(1);$('split').onclick=()=>cut(.5);$('light').onclick=()=>cut(0);
$('next').onclick=()=>select(current+1);$('prev').onclick=()=>select(current-1);
$('plus').onclick=()=>magnify(zoom*1.38);$('minus').onclick=()=>magnify(zoom/1.38);
$('ratio').onclick=()=>magnify(1);$('unlock').onclick=clearMark;
$('wide').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{}};
$('help').onclick=()=>tip.showModal();$('close').onclick=()=>tip.close();
tip.addEventListener('click',e=>{if(e.target===tip){
    const r=tip.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)tip.close();
}});
board.addEventListener('wheel',e=>{
    if(e.ctrlKey&&e.deltaMode!==0)return;
    e.preventDefault();const q=point(e);magnify(zoom*Math.exp(-clamp(e.deltaY,-255,255)*.002),q.x,q.y);
    showLocal(q);
},{passive:false});
function two(){
    const [a,b]=[...pt.values()];
    return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,r:Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))};
}
board.addEventListener('pointerdown',e=>{
    if(e.button!==0||pt.size>=2||!ready)return;
    const q=point(e);pt.set(q.id,q);
    board.setPointerCapture(q.id);
    if(pt.size===2){pinch=two();drag=null;board.classList.remove('sliding');return}
    const rule=e.target.closest('#rule');
    drag={...q,move:false,slider:!!rule,tx:dx,ty:dy,sub:q.x/board.clientWidth-side};
    if(rule){board.classList.add('sliding');if(!pinned)display(0)}
});
board.addEventListener('pointermove',e=>{
    const q=point(e);
    if(!pt.has(q.id)){
        if(e.pointerType==='mouse'&&!mark)mark=requestAnimationFrame(()=>{mark=0;showLocal(q)});
        return;
    }
    pt.set(q.id,q);
    if(pinch&&pt.size===2){
        const now=two();dx+=now.x-pinch.x;dy+=now.y-pinch.y;
        magnify(zoom*now.r/pinch.r,now.x,now.y);pinch=now;return;
    }
    if(!drag||q.id!==drag.id)return;
    const vx=q.x-drag.x,vy=q.y-drag.y;
    if(!drag.move&&Math.hypot(vx,vy)<4)return;
    drag.move=true;
    if(drag.slider)cut(clamp(q.x/board.clientWidth-drag.sub,.025,.975));
    else if(zoom>1.001){board.classList.add('panning');dx=drag.tx+vx;dy=drag.ty+vy;bound()}
    else if(side>0&&side<1&&Math.abs(vx)>Math.abs(vy)){cut(clamp(q.x/board.clientWidth,.025,.975))}
});
function release(e){
    const q=point(e);
    if(!pt.has(q.id))return;
    pt.delete(q.id);
    if(e.type==='pointerup'&&!pinch&&drag&&!drag.slider&&!drag.move){
        const now=performance.now();
        if(ruler)takeHit(q);
        else if(lastTap&&now-lastTap.t<340&&Math.hypot(q.x-lastTap.x,q.y-lastTap.y)<20){
            clearMark();magnify(zoom>1.01?1:2.35,q.x,q.y);lastTap=0;
        }else{
            lastTap={...q,t:now};
            const id=mask?.[sampleIndex(q.x,q.y)]||0;
            pinned=id===pinned?0:id;
            if(!pinned)clearMark();else{selectedXYZ=samplePoint(q);display(pinned);paintMap()}
        }
    }
    if(pt.size<2)pinch=null;
    if(!pt.size){drag=null;board.classList.remove('panning','sliding')}
}
for(const name of ['pointerup','pointercancel','lostpointercapture'])board.addEventListener(name,release);
board.addEventListener('pointerleave',()=>{if(mark)cancelAnimationFrame(mark);mark=0;if(!pinned&&!pt.size&&!ruler)clearMark()});
bar.addEventListener('keydown',e=>{
    if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){
        e.stopPropagation();e.preventDefault();
        cut(e.key==='Home'?.025:e.key==='End'?.975:clamp(side+(e.key==='ArrowLeft'?-.025:.025),.025,.975));
    }
});
addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||tip.open||e.target.tagName==='SELECT')return;
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();select(current+(e.key==='ArrowLeft'?-1:1))}
    if(e.key==='1')cut(1);if(e.key==='2')cut(.5);if(e.key==='3')cut(0);
    if(e.key==='='||e.key==='+')magnify(zoom*1.35);
    if(e.key==='-')magnify(zoom/1.35);
    if(e.key==='0')magnify(1);
    if(e.key==='Escape'){if(ruler)toggleTape(false);else if(pinned)clearMark();else mapPane(false)}
});
addEventListener('hashchange',()=>select(linkIndex()));
new ResizeObserver(fit).observe($('visual'));
addEventListener('resize',fit);
select(linkIndex());
