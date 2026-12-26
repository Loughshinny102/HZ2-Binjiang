'use strict';
const $=id=>document.getElementById(id);
const {shots,featured,places,pairs,tour,books}=JSON.parse($('inventory').textContent);
const {gallery}=books;
let opened=null;
const limit=(n,a,b)=>Math.max(a,Math.min(b,n));
const num=n=>('0'+n).slice(-2);
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
const model=$('open-model').getAttribute('href'),pano=$('open-tour').getAttribute('href');
function button(target,html,label,handler){
    const el=document.createElement('button');
    el.innerHTML=html;
    el.ariaLabel=label;
    el.title=label;
    el.onclick=handler;
    $(target).append(el);return el;
}
function select(target,index,move=true){
    const els=[...$(target).querySelectorAll('button')];
    els.forEach((el,i)=>{
        el.classList.toggle('active',i===index);
        if(i===index)el.setAttribute('aria-current','true');else el.removeAttribute('aria-current');
    });
    if(move){
        const q=els[index],nav=$(target);
        nav.scrollTo({left:nav.scrollLeft+q.getBoundingClientRect().left-nav.getBoundingClientRect().left+q.clientWidth/2-nav.clientWidth/2,behavior:reduce?'instant':'smooth'});
    }
}
function setMenu(open){
    $('menu').setAttribute('aria-expanded',String(open));
    $('nav').parentElement.classList.toggle('open',open);
}
$('menu').onclick=()=>setMenu($('menu').getAttribute('aria-expanded')!=='true');
document.addEventListener('click',e=>{if(!e.target.closest('#menu'))setMenu(false)});
let feature=-1,coverId=0;
async function showFeature(j){
    j=(j+featured.length)%featured.length;
    if(j===feature)return;
    feature=j;
    const d=shots[featured[j]],id=++coverId;
    let before=$('sky').querySelector('.active'),after=$('sky').querySelector('img:not(.active)');
    if(id===1)after=before;
    after.src=d.image;after.alt=d.title;
    $('featured-title').textContent=(d.key.startsWith('visions-')?'光影手记 · ':'')+d.title;
    $('i').textContent=num(j+1);
    select('parts',j,false);
    try{await after.decode()}catch{}
    if(id!==coverId)return;
    if(id>1){after.classList.add('active');before.classList.remove('active')}
}
$('n').textContent=num(featured.length);
featured.forEach((key,i)=>button('parts','',shots[key].title,()=>showFeature(i)));
$('next').onclick=()=>showFeature(feature+1);
$('prev').onclick=()=>showFeature(feature-1);
$('show-feature').onclick=()=>openShot(featured[feature]);
showFeature(0);

function getImage(path){
    const img=new Image();img.decoding='async';
    return new Promise((ok,fail)=>{
        img.onload=()=>ok(img);img.onerror=()=>fail(Error('Image unavailable '+path));img.src=path
    });
}
let pairId=0;
async function light(i){
    const p=pairs[i],id=++pairId;
    select('pairs',i);
    $('swap').textContent='正在载入两张 4K 原图';
    const delayed=setTimeout(()=>{if(id===pairId)$('swap').hidden=false},210);
    try{
        const [a,b]=await Promise.all([getImage(p.day),getImage(p.dusk)]);
        await Promise.allSettled([a.decode(),b.decode()]);
        if(id!==pairId)return;
        $('late').src=b.src;$('early').src=a.src;
        $('late').alt=p.title+' · 暮色';$('early').alt=p.title+' · 日光';
        $('at-night').href=pano+'#'+p.tour+'-dusk';
        $('sun-image').href=p.day;$('dusk-image').href=p.dusk;
        $('swap').hidden=true;
        $('compare').dataset.pair=p.key;
    }catch(e){
        if(id===pairId){$('swap').hidden=false;$('swap').textContent='请将网页与 renders 文件夹放在一起。'}
    }finally{clearTimeout(delayed)}
}
$('slide').oninput=e=>{
    $('compare').style.setProperty('--cut',e.target.value+'%');
    $('slide').setAttribute('aria-valuetext','日光占 '+Math.round(e.target.value)+'%');
};
$('slide').ondblclick=()=>{$('slide').value=50;$('slide').dispatchEvent(new Event('input'))};
pairs.forEach((p,i)=>button('pairs',p.title,'比较'+p.title+'的昼暮',()=>light(i)));
light(pairs.findIndex(it=>it.key==='hero'));

const categories=['全部',...new Set(gallery.map(k=>shots[k].chapter)),'场地近景','8K 精选'];
let category=0,expanded=false,current=0,ax=0,ay=0,ratio=1,nativeScale=1,fitScale=1,activeGesture=null;
const paper=$('paper'),photo=$('full'),box=$('viewer');
function display(i,extend=false){
    category=i;expanded=extend;
    select('chapters',i);
    const large=i===categories.length-1;
    let list=large?books.large:i===categories.length-2?books.site:gallery.filter(k=>i===0||shots[k].chapter===categories[i]);
    let capped=!i&&!extend&&list.length>9;
    $('cards').replaceChildren();
    (capped?list.slice(0,9):list).forEach(k=>{
        const d=shots[k];
        const b=button('cards','<span class="art"><img alt="" decoding="async" loading="lazy"></span><span class="how"><b>'+d.num+'</b>'+d.title+'<svg><use href="#i-expand"/></svg></span>',d.title,()=>openShot(k));
        b.className='card';b.querySelector('img').src=d.image;
        if(large)b.querySelector('.how b').textContent='8K';
    });
    $('more').hidden=i!==0;
    $('more').setAttribute('aria-expanded',String(expanded));
    $('more').firstElementChild.textContent=capped?'查看全部 '+list.length+' 张':'收起图集';
}
categories.forEach((name,i)=>button('chapters',name,'图集 · '+name,()=>display(i)));
$('more').onclick=()=>{
    const previous=expanded;display(category,!expanded);
    if(previous)$('gallery').scrollIntoView({block:'start'});
    else $('cards').children[9]?.focus({preventScroll:true});
};
display(0);
const seasons=[
    ['春','花下的长廊把湖岸和图书馆连在一起。'],
    ['夏','荷花贴着水面，雨后阳光越过球网。'],
    ['秋','从宿舍窗下沿树行走到游泳馆。'],
    ['冬','日光退去，淳佑桥边亮起暖灯。']
];
function showSeason(i){
    select('quarters',i);
    $('almanac').replaceChildren();
    $('intro').textContent=seasons[i][1];
    books.seasons.slice(i*4,i*4+4).forEach((k,j)=>{
        const d=shots[k];
        const b=button('almanac','<img loading="lazy" alt="" decoding="async"><span>'+d.title.slice(4)+'</span><svg><use href="#i-expand"/></svg>',d.title,()=>openShot(k));
        b.className='visual';
        b.querySelector('img').src=d.image;
    });
}
seasons.forEach(([label],i)=>button('quarters',label,label+'季图景',()=>showSeason(i)));
showSeason(0);
const notes=[
    '阳光从外廊的栏杆间穿过。一架纸飞机飞向 203 教室。',
    '第四道的起跑器已经就位。宿舍楼下，熊猫守着一排排书。',
    '涌泉石映着天空，一片梧桐叶从外廊前飘过。',
    '桥下落雨，食堂外的红伞已经收起。校门口的积水映着晚霞。'
];
function showTriptych(i){
    select('hours',i);
    const spread=$('sequence');
    spread.replaceChildren();
    const ids=books.visions.slice(3*i,3*i+3);
    const ratio=k=>shots[k].frame[1]/shots[k].frame[0];
    const spreadRatio=1/(ratio(ids[0])+ratio(ids[1]))+1/ratio(ids[2]);
    spread.style.setProperty('--spread',spreadRatio);
    spread.style.setProperty('--left',1/(ratio(ids[0])+ratio(ids[1]))+'fr');
    spread.style.setProperty('--right',1/ratio(ids[2])+'fr');
    $('verso').textContent=notes[i];
    ids.forEach((k,j)=>{
        const d=shots[k];
        const credit=d.lens+' mm'+(d.stop?'　ƒ/'+d.stop:'');
        const card=button('sequence','<img loading="lazy" alt="" decoding="async"><span><b></b><em></em></span><svg><use href="#i-expand"/></svg>',d.title+' · '+credit,()=>openShot(k));
        card.className='visual print';
        card.querySelector('b').textContent=d.title;
        card.querySelector('em').textContent=credit;
        card.querySelector('img').src=d.image;
        card.style.setProperty('--prop',1/ratio(k));
    });
}
notes.forEach((_,i)=>{
    const name=shots[books.visions[i*3]].part;
    button('hours',name,name+'三联画',()=>showTriptych(i));
});
showTriptych(0);
['hall-shot','court-shot','flight-shot','west-shot'].forEach((id,i)=>{
    const k=books.studies[i];
    $(id).querySelector('img').src=shots[k].image;
    $(id).onclick=()=>openShot(k);
});
function syncPhoto(){
    const bw=paper.clientWidth,bh=paper.clientHeight;
    if(!bw||!bh)return;
    const w=photo.naturalWidth||3840,h=photo.naturalHeight||2160;
    fitScale=Math.min(bw/w,bh/h);
    nativeScale=Math.max(1,1/(fitScale*devicePixelRatio));
    const W=w*fitScale*ratio,H=h*fitScale*ratio;
    const lx=Math.max(0,(W-bw)/2),ly=Math.max(0,(H-bh)/2);
    ax=limit(ax,-lx,lx);ay=limit(ay,-ly,ly);
    photo.style.width=W+'px';photo.style.height=H+'px';
    photo.style.transform='translate(-50%,-50%) translate('+ax+'px,'+ay+'px)';
    $('pixel').querySelector('span').textContent=ratio>1.01?'适应窗口':'100%';
    $('pixel').ariaLabel=ratio>1.01?'适应窗口':'原始大小';
    $('pixel').querySelector('use').setAttribute('href',ratio>1.01?'#i-minus':'#i-plus');
    paper.style.cursor=ratio>1.01?activeGesture?'grabbing':'grab':'zoom-in';
}
function reset(){ax=ay=0;ratio=1;syncPhoto()}
function photoAt(i){
    current=(i+opened.length)%opened.length;
    const d=shots[opened[current]];activeGesture=null;
    photo.alt=d.title;photo.onload=syncPhoto;photo.src=d.file;
    photo.onerror=()=>{photo.onerror=null;photo.src=d.image};
    $('photo-id').textContent=(opened===books.large?'8K　':'')+d.num+' / '+opened.length;
    const desk=d.key.replace(/^large-/,'');
    const canRead=books.gallery.includes(desk);
    $('openFrame').hidden=!canRead;
    if(canRead)$('openFrame').href='preview/HZ2_Binjiang.html#lens-'+desk;else $('openFrame').removeAttribute('href');
    $('reading').hidden=!canRead;
    if(canRead)$('reading').href='preview/HZ2_Architecture.html#'+desk;else $('reading').removeAttribute('href');
    $('siteCompare').hidden=opened!==books.site;
    if(opened===books.site)$('siteCompare').href='preview/HZ2_Site.html#'+d.key.slice(5);else $('siteCompare').removeAttribute('href');
    $('large').hidden=!d.large;
    if(d.large)$('large').href=d.large;else $('large').removeAttribute('href');
    $('photo-title').textContent=d.title;
    $('source').href=d.file;select('strip',current);
    reset();
}
function openShot(k){
    const seq=Object.values(books).find(arr=>arr.includes(k));
    if(seq!==opened){
        opened=seq;$('strip').replaceChildren();
        seq.forEach((key,i)=>{
            const item=button('strip','<img alt="" loading="lazy">',shots[key].title,()=>photoAt(i));
            item.firstChild.src=shots[key].image;
        });
    }
    box.showModal();box.scrollLeft=0;photoAt(opened.indexOf(k));$('close').focus({preventScroll:true});
}
function zoom(z,x,y){
    const r=paper.getBoundingClientRect();
    x=x===undefined?0:x-r.left-r.width/2;y=y===undefined?0:y-r.top-r.height/2;
    const prev=ratio;ratio=limit(z,1,Math.max(4,nativeScale*2.7));
    ax=x-(x-ax)*ratio/prev;ay=y-(y-ay)*ratio/prev;syncPhoto();
}
function pixel(x,y){if(ratio>1.01)reset();else zoom(Math.max(1.4,nativeScale),x,y)}
$('pixel').onclick=()=>pixel();
$('before').onclick=()=>photoAt(current-1);
$('after').onclick=()=>photoAt(current+1);
$('close').onclick=()=>box.close();
box.addEventListener('close',()=>{
    if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});
    photo.onerror=photo.onload=null;photo.removeAttribute('src');points.clear();activeGesture=null;
});
$('wide').onclick=async()=>{
    try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{}
};
paper.addEventListener('wheel',e=>{e.preventDefault();zoom(ratio*Math.exp(limit(-e.deltaY,-225,225)*.00165),e.clientX,e.clientY)},{passive:false});
const points=new Map();
paper.onpointerdown=e=>{
    e.preventDefault();paper.setPointerCapture(e.pointerId);
    points.set(e.pointerId,{x:e.clientX,y:e.clientY});
    activeGesture={x:e.clientX,y:e.clientY,t:e.timeStamp,pinch:points.size>1};
};
paper.onpointermove=e=>{
    const p=points.get(e.pointerId);
    if(!p||!activeGesture)return;
    if(points.size>=2){
        const q=Array.from(points.values()).find(v=>v!==p);
        const coef=Math.hypot(e.clientX-q.x,e.clientY-q.y)/Math.max(2,Math.hypot(q.x-p.x,q.y-p.y));
        zoom(ratio*coef,(e.clientX+q.x)/2,(e.clientY+q.y)/2);
    }else if(ratio>1.01){ax+=e.clientX-p.x;ay+=e.clientY-p.y;syncPhoto()}
    p.x=e.clientX;p.y=e.clientY;
};
function release(e){
    if(!points.has(e.pointerId))return;points.delete(e.pointerId);
    if(points.size>0||!activeGesture)return;
    const q=activeGesture;activeGesture=null;
    if(e.type!=='pointerup'||q.pinch){syncPhoto();return}
    const dx=e.clientX-q.x,dy=e.clientY-q.y;
    if(Math.hypot(dx,dy)<7&&e.timeStamp-q.t<535)pixel(e.clientX,e.clientY);
    else if(ratio<=1.01&&Math.abs(dx)>65&&Math.abs(dx)>1.7*Math.abs(dy))photoAt(current+(dx>0?-1:1));
    else syncPhoto();
}
['pointerup','lostpointercapture','pointercancel'].forEach(k=>paper.addEventListener(k,release));
document.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey)return;
    const k=e.key.toLowerCase();
    if(k==='escape')setMenu(false);
    if(!box.open)return;
    if(k==='arrowright')photoAt(current+1);
    if(k==='arrowleft')photoAt(current-1);
    if(k==='='||k==='+')zoom(ratio*1.23);
    if(k==='-')zoom(ratio/1.23);
    if(k==='0')reset();
});

const projection=p=>[(p.x-27.1)/563+.5,.5-(p.y-117)/(563*9/16)];
$('ortho').src=shots.ortho.image;
let site=16;
function locate(j){
    site=j;
    const d=places[j];
    select('plan',j,false);select('index',j,false);
    $('destination').textContent=d.name;$('num').textContent=num(j+1);
    $('found').href=model+'#place-'+d.number;
    $('on-foot').href=model+'#walk-'+d.pano;
    $('near').href=pano+'#'+d.pano;
    $('near').querySelector('span').textContent=tour[d.pano]+'环视';
    $('related').onclick=()=>openShot(d.still);
    align();
}
places.forEach((d,i)=>{
    const label='定位到'+d.name;
    button('plan',String(d.number),label,()=>locate(i));
    button('index','<b>'+num(d.number)+'</b>'+d.name,label,()=>{
        locate(i);
        const r=$('selection').getBoundingClientRect();
        if(r.bottom<0||r.top>innerHeight-40)$('plan').scrollIntoView({block:'center'});
    });
});
function align(){
    const w=$('plan').clientWidth,h=$('plan').clientHeight;
    if(!w||!h)return;
    const svg=$('leads'),nodes=[...$('plan').querySelectorAll('button')];
    svg.replaceChildren();svg.setAttribute('viewBox','0 0 '+w+' '+h);
    const pos=places.map(p=>{
        let [a,b]=projection(p);
        return [a*w,b*h];
    });
    const taken=[];
    const order=places.map((_,i)=>i).sort((a,b)=>Number(b===site)-Number(a===site));
    for(const j of order){
        let [x,y]=pos[j];
        const el=nodes[j],r=.5*el.offsetWidth+(j===site?2.8:0);
        let best=1e9,u=x,v=y;
        for(let k=0;k<2400;k++){
            let d=1.21*Math.sqrt(k),a=k*2.399963;
            if(d>best)break;
            let sx=x+d*Math.cos(a),sy=y+d*Math.sin(a);
            if(sx<r+1||sy<r+1||sx>w-1-r||sy>h-1-r)continue;
            if(taken.some(([px,py,t])=>Math.hypot(sx-px,sy-py)<t+r+2))continue;
            let score=d;
            if(j!==site){
                pos.forEach(([px,py],i)=>{
                    if(i!==j)score+=.75*Math.max(0,r*1.4-Math.hypot(sx-px,sy-py))
                });
            }
            if(score<best){u=sx;v=sy;best=score}
        }
        taken.push([u,v,r]);el.style.left=u+'px';el.style.top=v+'px';
        if(Math.hypot(u-x,v-y)>r*.92){
            const element=(type,attrs)=>{
                let e=document.createElementNS('http://www.w3.org/2000/svg',type);
                for(let key in attrs)e.setAttribute(key,attrs[key]);svg.append(e);
            };
            element('line',{x1:x,y1:y,x2:u,y2:v});
            element('circle',{cx:x,cy:y,r:1.65,fill:'#fff'});
        }
    }
}
locate(site);
new ResizeObserver(align).observe($('plan'));
addEventListener('resize',()=>{if(box.open)syncPhoto()});
document.body.dataset.ready='yes';
