'use strict';
// One Blob URL per angle, never serialized or embedded in a link.
const $=id=>document.getElementById(id);
const shots=JSON.parse($('angles').textContent), paper=$('paper'),box=$('imageBox');
const z2=n=>String(n).padStart(2,'0'), restrict=(n,lo,hi)=>Math.max(lo,Math.min(n,hi));
const photos=new Map(),pointers=new Map();
let active=-1,serial=0,cursor=0,view,tool='wipe',drag=null;
let preferCloud=false,renderTicket=0;
const zero=()=>({s:1,u:0,v:0});
const row=()=>shots[active],original=()=>photos.get(row().id);
// Per-camera model pixels only. A copied fragment is an opt-in way to reopen
// a set. Editing never puts local data in the browser history or in a URL.
const pinSets=new Map(),pinLimit=6,pins=()=>pinSets.get(row().id)||[];
let marking=false,pinTimer;
function pinPayload(){
    const {id,width,height}=row(),list=pins();
    if(!list.length)return '';
    return id+' · '+width+'×'+height+' px · '+list.map(pair=>'('+pair.join(',')+')').join(' ')+' · #'+id+'~'+list.flat().join(',');
}
function pinPose(){
    if(!marking||!pins().length)return;
    const layer=$('pinLayer'),d=row(),crop=paper.getBoundingClientRect(),model=$('model').getBoundingClientRect();
    layer.style.transform=$('world').style.transform;
    layer.style.setProperty('--inv',1/view.s);
    // Keep number tags legible near the cropped edges without shifting their dots.
    pins().forEach(([x,y],i)=>{
        const p=layer.children[i],u=model.left-crop.left+model.width*(x+.5)/d.width;
        const v=model.top-crop.top+model.height*(y+.5)/d.height;
        p.hidden=u<0||u>=crop.width||v<0||v>=crop.height;
        p.style.setProperty('--dx',restrict(u,12,crop.width-12)-u+'px');
        p.style.setProperty('--dy',v<29?'18px':'-18px');
    });
}
function pinNotice(message=''){
    clearTimeout(pinTimer);
    $('pinHint').hidden=!message&&!!pins().length;
    $('pinHint').textContent=message||'点按模型标位置，仅复制机位和坐标。';
    $('pinText').hidden=!$('pinHint').hidden;
    if(message)pinTimer=setTimeout(()=>pinNotice(),2300);
}
function pinPanel(){
    const list=pins(),d=row(),count=list.length;
    $('pinDock').hidden=!marking;
    $('pinMode').setAttribute('aria-pressed',String(marking));
    $('pinLayer').hidden=!marking||!count;
    document.body.classList.toggle('marking',marking);
    $('pinCount').textContent=count+' / '+pinLimit;
    $('pinUndo').disabled=$('pinClear').disabled=$('pinCopy').disabled=!count;
    $('pinCopy').textContent='复制坐标';
    $('pinText').title=$('pinText').value=marking?pinPayload():'';
    pinNotice();
    $('pinLayer').replaceChildren(...(marking?list:[]).map(([x,y],i)=>{
        const p=document.createElement('span');
        p.dataset.number=i+1;
        p.style.left=(x+.5)*100/d.width+'%';
        p.style.top=(y+.5)*100/d.height+'%';
        return p;
    }));
    pinPose();
}
function pinMode(on){
    marking=on;pinPanel();fit();
}
function editPins(list){
    pinSets.set(row().id,list);pinPanel();
    if(location.hash.includes('~'))location.replace('#'+row().id);
}
function addPin(e){
    if(document.body.dataset.ready!=='yes')return;
    const d=row(),r=$('model').getBoundingClientRect();
    if(!r.width||!r.height)return;
    const u=(e.clientX-r.left)/r.width,v=(e.clientY-r.top)/r.height,pt=point(e);
    if(u<0||u>=1||v<0||v>=1||pt.some(t=>t<0||t>=1))return;
    if(original()&&tool==='wipe'&&pt[0]<+$('split').value/100)
        return pinNotice('请点右侧模型，或拖动白线露出该处。');
    if(original()&&tool!=='wipe'&&+$('strength').value===100)
        return pinNotice('请调低实拍占比，露出模型。');
    const x=Math.floor(d.width*u),y=Math.floor(d.height*v);
    if(pins().some(([a,b])=>a===x&&b===y))return;
    if(pins().length===pinLimit)return pinNotice('已标满 '+pinLimit+' 处，可撤回或清空。');
    editPins([...pins(),[x,y]]);
}
$('pinMode').onclick=()=>pinMode(!marking);
$('pinClose').onclick=()=>pinMode(false);
$('pinUndo').onclick=()=>editPins(pins().slice(0,-1));
$('pinClear').onclick=()=>editPins([]);
$('pinText').onclick=e=>e.currentTarget.select();
$('pinCopy').onclick=async()=>{
    const text=pinPayload();
    if(!text)return;
    pinNotice();$('pinText').value=text;
    try{
        await navigator.clipboard.writeText(text);
        if(marking&&text===pinPayload())$('pinCopy').textContent='已复制';
    }catch{
        if(!marking||text!==pinPayload())return;
        $('pinText').focus({preventScroll:true});$('pinText').select();
        $('pinCopy').textContent='手动复制';
    }
};
function pose(){
    const {s,u,v}=view, w=paper.clientWidth,h=paper.clientHeight;
    $('world').style.transform='translate('+u*w+'px,'+v*h+'px) scale('+s+')';
    $('strokes').style.transform=$('world').style.transform;
    const ph=original();
    if(ph)$('sheet').style.transform='translate('+(u+s*ph.p.u)*w+'px,'+(v+s*ph.p.v)*h+'px) scale('+s*ph.p.s+')';
    $('zoom').textContent=Math.round(100*(tool==='align'&&ph?ph.p.s:s))+'%';
    pinPose();
    paper.style.cursor=drag?'grabbing':marking?'crosshair':s>1||tool==='align'?'grab':'zoom-in';
}
function fit(){
    const d=row();
    if(!d)return;
    const h=Math.min(box.clientWidth*d.height/d.width,box.clientHeight);
    const w=h*d.width/d.height;
    Object.assign(paper.style,{width:w+'px',height:h+'px',left:(box.clientWidth-w)/2+'px',top:(box.clientHeight-h)/2+'px'});
    pose();
}
function liveSplit(p){
    const slider=$('split');slider.value=restrict(p,0,100);
    paper.style.setProperty('--pct',slider.value+'%');
    slider.setAttribute('aria-valuetext','实拍 '+Math.round(+slider.value)+'%');
}
function showMode(kind){
    const ph=original();
    if(!ph)kind='wipe';
    document.body.dataset.tool=tool=kind;
    $('choose').hidden=$('privacy').hidden=!!ph;
    $('adjust').hidden=$('reveal').hidden=!ph;
    $('ribbon').hidden=$('slider').hidden=!ph||tool!=='wipe';
    $('fine').hidden=!ph||tool!=='align';
    $('fader').hidden=!ph||tool==='wipe';
    for(const k of ['wipe','align','mix'])$(k).setAttribute('aria-pressed',String(tool===k));
    if(ph){
        if($('original').getAttribute('src')!==ph.url)$('original').src=ph.url;
        if(tool==='align'&&[0,100].includes(+$('strength').value))$('strength').value='50';
        paper.style.setProperty('--alpha',$('strength').value/100);
    }else $('original').removeAttribute('src');
    $('roll').children[active].dataset.local=ph?'yes':'no';
    pose();
}
function centerCard(){
    const roll=$('roll'),btn=roll.children[active];
    if(roll.scrollWidth<=roll.clientWidth)return;
    const r=btn.getBoundingClientRect(),q=roll.getBoundingClientRect();
    roll.scrollLeft+=r.left-q.left-(q.width-r.width)/2;
}
function msg(t){$('msg').textContent=t}
function outline(on){
    $('outline').setAttribute('aria-pressed',String(on));
    $('strokes').hidden=!on;
    if(on){
        if($('trace').getAttribute('src')!==row().lines){
            $('trace').onerror=()=>{outline(false);msg('未找到该角度的轮廓线，请保留 drawings/site 文件夹。')};
            $('trace').src=row().lines;
        }
    }else $('trace').removeAttribute('src');
}
$('outline').onclick=()=>outline($('strokes').hidden);
// Weather changes only the rendered pixels, never the camera, split or alignment.
function light(){
    const d=row(),cloud=!!d.cloud&&preferCloud;
    const src=cloud?d.cloud:d.file,im=$('model'),ticket=++renderTicket;
    document.body.dataset.ready='no';
    document.body.dataset.weather=cloud?'overcast':'sunny';
    $('weather').hidden=!d.cloud;
    $('sunny').setAttribute('aria-pressed',String(!cloud));
    $('overcast').setAttribute('aria-pressed',String(cloud));
    $('full').href=src;
    im.onload=()=>{
        if(ticket!==renderTicket)return;
        fit();document.body.dataset.ready='yes';
    };
    im.onerror=()=>{
        if(ticket!==renderTicket)return;
        if(cloud){
            preferCloud=false;light();msg('未找到阴天图，已切回晴天。');
        }else msg('未找到该视角的渲染图，请保留同级工程目录。');
    };
    im.alt=d.title+(d.cloud?(cloud?'，阴天':'，晴天'):'');
    im.src=src;
}
function weather(on){
    if(!row().cloud||preferCloud===on)return;
    preferCloud=on;
    light();
}
$('sunny').onclick=()=>weather(false);
$('overcast').onclick=()=>weather(true);
function pick(n,initial=false){
    n=(n+shots.length)%shots.length;
    if(n===active)return;
    active=n;serial++;pointers.clear();drag=null;view=zero();
    const d=row();
    document.body.dataset.angle=d.id;
    document.body.dataset.portrait=d.height>d.width?'yes':'no';
    msg('');
    const [place,angle]=d.title.split(' · ');
    $('num').textContent=z2(n+1);
    $('name').textContent=place;$('angle').textContent=angle;$('desc').textContent=d.desc;$('note').textContent=d.note;
    $('ref').firstElementChild.textContent=d.link[0];$('ref').href=d.link[1];
    $('orbit').href='HZ2_Binjiang.html#site-'+d.id;
    $('orbit').title='从当前取景点进入三维模型，按窗口比例调整视野';
    $('dim').textContent=d.width+' × '+d.height;
    $('privacy').textContent='可拖入照片，仅在此页显示，关闭即清除。';
    for(const [i,el]of Array.from($('roll').children).entries())el.setAttribute('aria-current',String(i===n));
    pinPanel();
    light();
    outline(!$('strokes').hidden);
    $('strength').value=50;
    liveSplit(50);showMode('wipe');fit();centerCard();
    if(!initial&&location.hash!=='#'+d.id)location.replace('#'+d.id);
    document.title=d.title+' · 场地近景 | 杭州二中';
}
function deepLink(){
    const raw=location.hash.slice(1,98),id=raw.split('~',1)[0];
    const i=shots.findIndex(d=>d.id===id);
    pick(i<0?0:i,true);
    if(i<0){pinMode(false);return}
    if(raw===id)return;
    const parts=raw.length<=96?raw.slice(id.length+1).split(','):[];
    const d=row(),valid=parts.length>=2&&parts.length<=2*pinLimit&&parts.length%2===0&&
        parts.every((n,j)=>/^(0|[1-9]\d{0,3})$/.test(n)&&+n<(j%2?d.height:d.width));
    if(!valid){pinMode(false);return}
    pinSets.set(d.id,Array.from({length:parts.length/2},(_,j)=>[+parts[2*j],+parts[2*j+1]]));
    view=zero();pinMode(true);
}
shots.forEach((d,i)=>{
    const b=document.createElement('button'),im=document.createElement('img'),caption=document.createElement('b');
    b.title=d.title;b.setAttribute('aria-label',d.title);b.onclick=()=>pick(i);
    im.src=d.image;im.alt='';im.draggable=false;
    caption.textContent=z2(i+1)+'　'+['看台','北端','篮下','大屏','弯道','书院','馆前','筒拱','西门','石阶'][i];
    b.append(im,caption);$('roll').append(b);
});
function forget(){
    cursor++;const ph=original();
    if(ph){$('original').removeAttribute('src');URL.revokeObjectURL(ph.url);photos.delete(row().id)}
    showMode('wipe');msg('');
}
async function accept(file){
    const key=row().id,token=++cursor,version=serial;
    if(!file||!/^image\/(jpeg|png|webp|avif)$/i.test(file.type)){
        msg('请选择 JPG、PNG、WebP 或 AVIF 图片。');return;
    }
    let url=URL.createObjectURL(file);
    try{
        const img=new Image();img.src=url;await img.decode();
        if(token!==cursor||version!==serial)return;
        if(!img.naturalWidth||!img.naturalHeight)throw Error('empty');
        forget();photos.set(key,{url,p:zero()});url=null;
        view=zero();liveSplit(50);showMode('wipe');
        if(Math.abs(Math.log((img.naturalWidth/img.naturalHeight)/(row().width/row().height)))>.02)
            msg('照片比例与画面不同，可用「调位置」叠合局部。');
    }catch(e){if(version===serial&&token===cursor)msg('图片读取失败，可尝试 JPG 或 PNG。')}
    finally{if(url)URL.revokeObjectURL(url)}
}
$('file').onchange=e=>{const f=e.target.files[0];e.target.value='';if(f)accept(f)};
$('choose').onclick=$('change').onclick=()=>$('file').click();
$('clear').onclick=forget;
for(const k of ['wipe','align','mix'])$(k).onclick=()=>showMode(k);
$('straight').onclick=()=>{const ph=original();if(ph)ph.p=zero();pose()};
$('strength').oninput=e=>paper.style.setProperty('--alpha',+e.target.value/100);
$('split').oninput=e=>liveSplit(+e.target.value);
window.addEventListener('dragover',e=>{
    e.preventDefault();if(![...e.dataTransfer.types].includes('Files'))return;
    e.dataTransfer.dropEffect='copy';$('drop').hidden=false;
});
window.addEventListener('dragleave',e=>{if(!e.relatedTarget)$('drop').hidden=true});
window.addEventListener('drop',e=>{
    e.preventDefault();$('drop').hidden=true;
    if(e.dataTransfer.files.length)accept(e.dataTransfer.files[0]);
});
window.addEventListener('pagehide',ev=>{
    if(ev.persisted)return;
    for(const v of photos.values())URL.revokeObjectURL(v.url);
    photos.clear();
});
function reset(){if(tool==='align'&&original())original().p=zero();else view=zero();pose()}
function target(){return tool==='align'&&original()?original().p:view}
function bound(t){
    const v=t===view;
    t.u=restrict(t.u,v?1-t.s:.04-t.s,v?0:.96);
    t.v=restrict(t.v,v?1-t.s:.04-t.s,v?0:.96);
    pose();
}
function zoom(f,x=.5,y=.5){
    if(drag)drag.tap=false;
    const t=target(),a=t===view;
    if(!a){x=(x-view.u)/view.s;y=(y-view.v)/view.s}
    const s=restrict(t.s*f,a?1:.35,a?9:4),r=s/t.s;
    t.u=x+(t.u-x)*r;t.v=y+(t.v-y)*r;t.s=s;bound(t);
}
function point(e){
    const r=paper.getBoundingClientRect();
    return [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height];
}
function span(){
    const [a,b]=[...pointers.values()];
    return Math.hypot((a[0]-b[0])*paper.clientWidth,(a[1]-b[1])*paper.clientHeight);
}
paper.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-restrict(e.deltaY,-200,200)*.0019),...point(e))},{passive:false});
paper.ondblclick=e=>{
    if($('seam').contains(e.target)){liveSplit(50);return}
    if(marking)return;
    const f=target().s;
    if(Math.abs(f-1)<.001)zoom(2.1,...point(e));else reset();
};
paper.onpointerdown=e=>{
    if(e.button!==0||pointers.size>=2)return;
    paper.setPointerCapture(e.pointerId);
    const pt=point(e);pointers.set(e.pointerId,pt);
    if(pointers.size>1){drag={mode:'pinch',span:span()};return}
    if($('seam').contains(e.target)){
        drag={mode:'split'};$('split').focus({preventScroll:true});
    }else{
        const t=target();
        drag={mode:'pan',pt,u:t.u,v:t.v,t,tap:marking,x:e.clientX,y:e.clientY};
        paper.focus({preventScroll:true});pose();
    }
};
paper.onpointermove=e=>{
    if(!drag||!pointers.has(e.pointerId))return;
    const pt=point(e);pointers.set(e.pointerId,pt);
    if(drag.mode==='split')liveSplit(pt[0]*100);
    else if(drag.mode==='pinch'){
        if(pointers.size!==2)return;
        const [a,b]=[...pointers.values()],d=span();
        if(d>5&&drag.span>5)zoom(d/drag.span,(a[0]+b[0])/2,(a[1]+b[1])/2);
        drag.span=d;
    }else{
        if(drag.tap&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<5)return;
        drag.tap=false;
        const {t}=drag,f=t===view?1:view.s;
        t.u=drag.u+(pt[0]-drag.pt[0])/f;t.v=drag.v+(pt[1]-drag.pt[1])/f;bound(t);
    }
};
paper.onlostpointercapture=paper.onpointercancel=paper.onpointerup=e=>{
    if(!pointers.delete(e.pointerId))return;
    if(marking&&drag?.tap&&e.type==='pointerup'&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<5)addPin(e);
    if(!pointers.size)drag=null;
    else{const t=target();drag={mode:'pan',pt:[...pointers.values()][0],u:t.u,v:t.v,t}}
    pose();
};
function enlarge(){
    const big=document.body.classList.toggle('big');$('fill').setAttribute('aria-pressed',String(big));
    $('fill').setAttribute('aria-label',big?'退出大图':'放大工作区');fit();
    if(!big)centerCard();
}
$('plus').onclick=()=>zoom(1.33);$('minus').onclick=()=>zoom(1/1.33);$('zoom').onclick=reset;
$('fill').onclick=enlarge;
$('prev').onclick=()=>pick(active-1);$('next').onclick=()=>pick(active+1);
window.onkeydown=e=>{
    if(e.metaKey||e.ctrlKey||e.altKey)return;
    if(e.key==='Escape'&&marking){pinMode(false);return}
    if(e.key==='Escape'){if(document.body.classList.contains('big'))enlarge();else if(tool==='align')showMode('wipe');else reset();return}
    if(e.target.tagName==='INPUT'&&e.key.startsWith('Arrow'))return;
    if(e.key==='ArrowRight')pick(active+1);
    else if(e.key==='ArrowLeft')pick(active-1);
    else if(e.key==='+'||e.key==='=')zoom(1.25);
    else if(e.key==='-')zoom(.8);
    else if(e.key==='0')reset();
    else if(e.code==='KeyP'&&!e.repeat)pinMode(!marking);
    else if(e.code==='KeyL'&&!e.repeat)outline($('strokes').hidden);
    else if(e.code==='KeyW'&&!e.repeat&&row().cloud)weather(!preferCloud);
    else return;
    e.preventDefault();
};
window.onhashchange=deepLink;
new ResizeObserver(fit).observe(box);
window.addEventListener('resize',()=>{fit();centerCard()});
deepLink();
