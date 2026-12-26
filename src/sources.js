(()=>{
'use strict';
const $=id=>document.getElementById(id);
const data=JSON.parse($('dataset').textContent);
const put=(k,v)=>$(k).textContent=v;
const places=data.photos;
const fix=(x,n=2)=>Number(x).toFixed(n);
const pix=x=>fix(x)+' px';
const stroke=(x,y,c,r)=>`<circle cx="${x}" cy="${y}" fill="${c}" r="${r}"/>`;
const stats=obj=>Object.entries(obj).map(([a,b])=>`<div><dt>${a}</dt><dd>${b}</dd></div>`).join('');
let current=0,mode=0,revision=0;
const urls=new Map(),img=$('image'),overlay=$('errors'),slide=$('mix');
const intro=$('photo');
const buttons=Array.from(places,(p,i)=>{
  const b=document.createElement('button');
  b.innerHTML=`<img alt="" src="${p.thumb}">${p.name}`;
  b.onclick=()=>choose(i);
  b.id='ref-'+p.key;
  $('choices').append(b);
  return b;
});
function setMix(){
  const x=Number(slide.value);
  img.style.setProperty('--cut',x+'%');
  $('real-label').hidden=x<14||slide.hidden;
  $('model-label').hidden=x>86&&!slide.hidden;
  $('cut').style.opacity=(x>0&&x<100)?'1':'0';
  slide.setAttribute('aria-valuetext','实拍 '+x+'%');
}
slide.oninput=setMix;
const lineData=data.lane;
const lanePoints=[
  ...lineData.mid.observed_x_px.map((x,j)=>{
    const dx=lineData.mid.dx_px[j];
    return ['中段第 '+(j+1)+' 条道线',x,lineData.mid.row_px,'x',null,Math.abs(dx),dx,0];
  }),
  ...lineData.start.observed_xy_px.map(([x,y],j)=>{
    const [dx,dy]=lineData.start.dxy_px[j];
    return ['终点线与第 '+(1+lineData.start.edge_indices[j])+' 条道线',x,y,'xy',null,Math.hypot(dx,dy),dx,dy];
  })
];
const basketPoints=data.baskets.checks.points.map(p=>[p.name,...p.observed_xy_px,'xy',null,p.error_px,...p.dxy_px]);
function reviewPoints(d){
  if(d.key===lineData.view)return lanePoints;
  if(d.key===data.baskets.view)return basketPoints;
  return null;
}
function setStats(){
  const d=places[current],s=d.solar;
  const review=reviewPoints(d),canCheck=!!review;
  if(canCheck)put('laneCheck','另选 '+review.length+' 处');
  $('laneCheck').hidden=!canCheck;
  $('modes').classList.toggle('withLane',canCheck);
  if(!canCheck&&mode===3)mode=0;
  put('img-source',d.credit);
  put('location',d.name);
  put('time',s?`${s.local_time}　北京时间\n估计太阳方位 ${fix(s.azimuth_north_clockwise,1)}°　高度 ${fix(s.elevation,1)}°`:d.isvr?'按全景透视取景，方位和焦距由标记推算。':d.key==='snowview'?'2013-01-04 14:45　北京时间':'未用拍摄时间约束光照');
  $('time').style.whiteSpace='pre-line';
  $('med').innerHTML=fix(d.med)+'<span>px</span>';
  $('rms').innerHTML=fix(d.rms)+'<span>px</span>';
  $('more').innerHTML=stats({'校准图尺寸':d.size.join(' × ')+' px','标记数量':d.points.length+' 处','拟合前均方根':pix(d.initial),'拟合后最大偏差':pix(d.worst),'留出重算中位偏差':pix(d.omitted.median),'留出重算最大偏差':pix(d.omitted.max)});
  $('original').href=d.source;
  $('full').href=d.src;
  overlay.setAttribute('viewBox','0 0 '+d.size.join(' '));
  $('point').innerHTML='<option value="-1">显示全部</option>'+(mode===3?reviewPoints(d):d.points).map((p,i)=>`<option value="${i}">${(i+1).toString().padStart(2,'0')}　${p[0]}</option>`).join('');
  draw();
}
function draw(){
  for(const b of $('modes').children)b.setAttribute('aria-pressed',String(+b.value===mode));
  $('point-inspector').hidden=!mode;
  overlay.innerHTML='';
  if(!mode)return;
  const d=places[current],which=Number($('point').value),offset=mode===2?8:5;
  const marks=mode===3?reviewPoints(d):d.points;
  const scale=Math.max(1,d.size[0]/Math.max(250,img.clientWidth)*.72);
  const marker=(pt,i)=>{
    if(which>=0&&i!==which)return '';
    const [,x,y,axes]=pt,dx=pt[offset+1],dy=pt[offset+2];
    const a=x+dx,b=y+dy;
    const D=`M${a-5.5*scale} ${b}h${11*scale}M${a} ${b-5.5*scale}v${11*scale}`;
    return `<g stroke-linecap="round">
       <path d="M${x} ${y}L${a} ${b}" stroke="#142635" stroke-width="${3.8*scale}"/>
       <path d="M${x} ${y}L${a} ${b}" stroke="#fff" stroke-width="${1.7*scale}"/>
       <circle cx="${x}" cy="${y}" fill="#ffd131" r="${4.1*scale}" stroke="#23190f" stroke-width="${1.5*scale}"/>
       <path d="${D}" stroke="#092438" stroke-width="${4*scale}"/>
       <path d="${D}" stroke="#75f5ff" stroke-width="${2*scale}"/>
       ${which<0?'':`<circle cx="${x}" cy="${y}" r="${15*scale}" stroke="white" stroke-width="2" fill="none"/>`}
      </g>`;
  };
  overlay.innerHTML=marks.map(marker).join('');
  if(which>=0){
    const q=marks[which],axis={xy:'水平及垂直',x:'仅水平',y:'仅垂直'}[q[3]];
    put('measure',`${axis}　偏差 ${pix(q[offset])}　坐标 (${q[1]}, ${q[2]})`);
  }else if(mode===3&&d.key===data.baskets.view){
    put('measure','旧球场另选 10 处位置，未参与拟合。按 1880 像素宽的照片计算，平面偏差的均方根为 '+pix(data.baskets.checks.rms_xy_px)+'。场地布局也参考过这张照片。');
  }else if(mode===3){
    put('measure','从草坪往外数。图中 12 处均未参与拟合。中段 8 条道线的水平误差为 '+pix(lineData.mid.rms_x_px)+'，终点线 4 个交点的平面误差为 '+pix(lineData.start.rms_xy_px)+'，均按 900 像素宽的校准图计算均方根。');
  }else put('measure',mode===1?'拟合时使用了照片中的标记。':'轮流留出一处标记，预测其位置。');
}
$('point').addEventListener('change',draw);
for(const b of $('modes').children)b.onclick=()=>{const old=mode;mode=Number(b.value);if(old===3||mode===3)setStats();else draw()};
new ResizeObserver(draw).observe(img);
function withRef(){
  const d=places[current];
  return urls.get(d.key)||(d.key==='gate'?'../references/gate2025.jpg':'');
}
async function choose(i){
  lens(false);anchor=[.5,.5];
  current=i;
  const family=places[i].family;
  for(let q of families)q.setAttribute('aria-pressed',String(+q.dataset.family===family));
  for(let j=0;j<buttons.length;j++)buttons[j].hidden=places[j].family!==family;
  $('choices').dataset.size=family?'6':'9';
  put('shotIndex',String(order.indexOf(i)+1).padStart(2,'0')+' / '+places.length);
  put('shotNote',places[i].note||'');
  const p=places[i],count=++revision;
  for(const [j,b]of buttons.entries())b.setAttribute('aria-pressed',String(i===j));
  const nav=$('choices'),btn=buttons[i];
  if(nav.scrollWidth>nav.clientWidth)nav.scrollLeft=btn.offsetLeft-nav.offsetLeft-.5*(nav.clientWidth-btn.clientWidth);
  img.style.aspectRatio=p.size.join(' / ');
  const source=withRef(),pair=!!source;
  slide.hidden=$('cut').hidden=intro.hidden=!pair;
  $('remove').hidden=!urls.has(p.key);
  $('local').hidden=p.key==='gate';
  $('loading').hidden=false;
  put('loading','载入中');
  put('upload-tip','');
  put('help',pair?'拖动分界线查看实拍与模型的差别。':'此处显示渲染。参考照片可在原站打开。');
  setMix();setStats();
  const im=$('render');
  im.src=p.src;
  const jobs=[im.decode()];
  if(pair){intro.src=source;jobs.push(intro.decode())}
  else intro.removeAttribute('src');
  try{
    await Promise.all(jobs);
    if(revision!==count)return;
    $('loading').hidden=true;
    img.dataset.key=p.key;
    document.body.dataset.ready='yes';
  }catch(e){
    if(revision===count)put('loading','未能读取图片，请检查本地文件。');
  }
}
$('add').onchange=async()=>{
  const file=$('add').files[0],idx=current,rev=revision;
  $('add').value='';
  if(!file)return;
  const d=places[idx],u=URL.createObjectURL(file);
  try{
    const image=new Image();image.src=u;await image.decode();
    if(revision!==rev){URL.revokeObjectURL(u);return}
    const ratio=image.naturalWidth/image.naturalHeight;
    if(Math.abs(ratio*d.size[1]/d.size[0]-1)>.008)throw new Error('aspect');
    if(urls.has(d.key))URL.revokeObjectURL(urls.get(d.key));
    urls.set(d.key,u);
    await choose(idx);
    if(current===idx)put('upload-tip','所选照片仅在本页临时显示。请核对机位及裁切。');
  }catch(e){
    URL.revokeObjectURL(u);
    if(revision===rev)put('upload-tip',e.message==='aspect'?'比例不符。请使用与原图相同的裁切。':'无法读取所选图像。');
  }
};
$('remove').onclick=()=>{
  const k=places[current].key;
  if(urls.has(k))URL.revokeObjectURL(urls.get(k));
  urls.delete(k);
  choose(current);
};
$('local').querySelector('label').onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();$('add').click()}};
let zoomReading=false,anchor=[.5,.5];
const loupe=$('loupe'),glass=$('glass');
function lensPaint(){
  if(!zoomReading||!$('loading').hidden||!$('render').naturalWidth)return;
  const r=img.getBoundingClientRect(),size=loupe.getBoundingClientRect().width;
  const u=anchor[0],v=anchor[1],x=u*r.width,y=v*r.height;
  const left=Math.max(2,Math.min(r.width-size-2,x-size/2));
  const top=Math.max(2,Math.min(r.height-size-2,y-size/2));
  loupe.style.left=left+'px';loupe.style.top=top+'px';
  const t=loupe.getContext('2d'),w=loupe.width,k=w/size;
  t.imageSmoothingEnabled=true;t.imageSmoothingQuality='high';
  t.fillStyle='#162a3b';t.fillRect(0,0,w,w);
  const scale=3.27*k,axes=[(x-left)*k-x*scale,(y-top)*k-y*scale,r.width*scale,r.height*scale];
  t.drawImage($('render'),...axes);
  if(!intro.hidden&&intro.naturalWidth){
    let a=axes[0]+axes[2]*Number(slide.value)/100;
    if(a>0){
      t.save();t.beginPath();t.rect(0,0,a,w);t.clip();t.drawImage(intro,...axes);t.restore();
      t.fillStyle='#fff';t.fillRect(a-1,0,2,w);
    }
  }
}
function lens(flag){
  zoomReading=flag;
  loupe.hidden=!flag;glass.setAttribute('aria-pressed',String(flag));
  lensPaint();
}
glass.onclick=()=>lens(!zoomReading);
for(const ev of ['pointerdown','pointermove'])img.addEventListener(ev,e=>{
  if(!zoomReading)return;
  const r=img.getBoundingClientRect();
  anchor=[Math.max(0,Math.min(1,(e.clientX-r.left)/r.width)),Math.max(0,Math.min(1,(e.clientY-r.top)/r.height))];
  lensPaint();
});
slide.addEventListener('input',lensPaint);
addEventListener('resize',lensPaint);
const families=Array.from($('families').querySelectorAll('[data-family]'));
for(const q of families)q.onclick=()=>choose(places.findIndex(d=>d.family===+q.dataset.family));
const order=places.map((d,i)=>i).sort((a,b)=>places[a].family-places[b].family);
const moveBy=step=>choose(order[(order.indexOf(current)+step+places.length)%places.length]);
$('stepBack').onclick=()=>moveBy(-1);
$('stepNext').onclick=()=>moveBy(1);
addEventListener('keydown',e=>{
  if(e.key==='Escape')lens(false);
  if(e.target.closest('input,select,textarea')||e.altKey||e.ctrlKey||e.metaKey)return;
  if(e.key==='ArrowLeft'&&$('photos').getBoundingClientRect().bottom>innerHeight*.333){moveBy(-1);e.preventDefault()}
  if(e.key==='ArrowRight'&&$('photos').getBoundingClientRect().bottom>innerHeight*.333){moveBy(1);e.preventDefault()}
});

const fromLink=()=>places.findIndex(p=>location.hash==='#ref-'+p.key);
choose(Math.max(0,fromLink()));
function jumpIntoView(){
  const i=fromLink();
  const to=document.getElementById(location.hash.slice(1));
  if(!to)return;
  if(i>=0){
    if(i!==current)choose(i);
    requestAnimationFrame(()=>$('photos').scrollIntoView({block:'start',behavior:'instant'}));
  }else if(to.tagName==='DETAILS'){
    to.open=true;
    requestAnimationFrame(()=>to.scrollIntoView({block:'start',behavior:'instant'}));
  }
}
addEventListener('load',jumpIntoView);
addEventListener('hashchange',jumpIntoView);

const plan=$('plan'),area=$('area'),zones=data.parts;
const shape=(d,i)=>`<path d="${d}" data-id="${i}"/>`;
$('outlines').innerHTML=data.bounds.map(shape).join('');
$('mesh').innerHTML=zones.map((p,i)=>shape(p.shape,i)).join('');
$('osm').innerHTML=zones.map((p,i)=>shape(p.osm,i)).join('');
$('pick').innerHTML=zones.map((p,i)=>shape(p.shape,i)).join('');
area.innerHTML=zones.map((p,i)=>`<option value="${i}">${p.name}</option>`).join('');
$('trees').innerHTML=data.trees.map(([x,y,id,m])=>`<circle cx="${x}" cy="${y}" r="${m>0?4.8:2.6}" class="${m?'adjusted':''}"><title>OSM ${id}${m?' · 已移 '+fix(m)+' m':''}</title></circle>`).join('');
$('panos').innerHTML=data.locations.map(([x,y,title,key])=>`<a href="../preview/HZ2_Panorama.html#${key}" target="_blank" rel="noopener" aria-label="前往全景 · ${title}"><title>${title}</title><circle cx="${x}" cy="${y}" r="11.2"/></a>`).join('');
let zoomed=false;
function region(n){
  area.value=n;
  for(const layer of ['mesh','osm','pick'])for(const [i,p] of Array.from($(layer).children).entries())p.classList.toggle('chosen',i===n);
  const q=zones[n],a=q.stats;
  $('iou').innerHTML=fix(a[3],1)+'<span>%</span>';
  $('offset').innerHTML=fix(a[6])+'<span>m</span>';
  $('spatial').innerHTML=stats({'地图面积':fix(a[0],1)+' m²','模型投影面积':fix(a[1],1)+' m²','覆盖地图比例':fix(a[2],1)+'%','质心东西差':fix(a[4])+' m','质心南北差':fix(a[5])+' m','所选网格顶高':fix(a[7])+' m'});
  $('ways').innerHTML='OSM　'+q.ids.map(id=>`<a href="https://www.openstreetmap.org/way/${id}" target="_blank" rel="noopener">${id}</a>`).join('　');
  const lines={
    0:'合并行政楼、教学楼和连廊计算。投影包含玻璃塔，楼间架空部分与屋面按可见形态重建。',
    1:'图书馆东侧按赤子之钟两张照片调整弧形转角和逐层退台。',
    2:'音乐厅近入口处两株树因台阶调整了位置。勾选树位可查看。',
    3:'开放建筑数据将公寓高度记为 40 米。模型参考窗列和层数重新估计。',
    7:'体育馆西门、馆名和门楣结合校方照片及较新的场馆报道调整。东门暗部、长墙完整分格是估计。',
    8:'泳馆的八道天窗与教师公寓的屋面设备参考俯视图。教师公寓前的临时棚已撤去。南侧四个深窗和东南角分别核对。',
    9:'按六个视角估计北楼与相邻建筑。质心相差 7.22 米，包含门厅及附属体量，楼高按立面推算。',
    10:'开放建筑记录的高度为 20 米。模型按单层廊架与照片推算，保留低矮长廊。',
    11:'桁架和膜面参照校方照片与 2026 年比赛图。旧航拍中的露天球场保留在七个历史镜位。',
    12:'图下的跑道校核使用内外侧标线，投影范围还包含直道。',
    13:'草坪和北部绿块合并比较。南北伸展会影响质心。',
    14:'操场航拍显示东侧四片排球场、西侧篮球场和北侧练习区。图下另列标线校核。',
    15:'该处直接采用地图铺地轮廓。高度一致的投影来自同源数据。',
    16:'岸线与简化地图相差较大，采用五个视角中的桥头、驳岸和两岸参照物估计水边。桥心与地图步道中点相差约 7.65 米。'
  };
  put('remark',lines[n]||(n>=17&&n<32?'西侧校舍仅按改造前的公开建筑轮廓复原，层数和屋面细部为推测。':'数值保留至模型坐标的显示精度。质心差为模型减地图，向东、向北为正。'));
  const bb=$('pick').children[n].getBBox();
  const z=zoomed?Math.min(4,1126/(bb.width+60),633.375/(bb.height+60)):1;
  const w=1126/z,h=633.375/z;
  const x=Math.max(0,Math.min(1126-w,bb.x+(bb.width-w)/2)),y=Math.max(0,Math.min(633.375-h,bb.y+(bb.height-h)/2));
  plan.setAttribute('viewBox',[x,y,w,h].join(' '));
  const len=z>2?20:50;
  const ruler=document.querySelector('.ruler');
  ruler.style.width=len*200/w+'%';ruler.textContent=len+' m';
  $('zoom').setAttribute('aria-pressed',String(zoomed));
  $('zoom').title=zoomed?'返回总平面':'放大选择区';
  $('zoom').setAttribute('aria-label',$('zoom').title);
  $('zoom').querySelector('use').setAttribute('href',zoomed?'#i-minus':'#i-plus');
  plan.dataset.area=String(n);
}
for(const l of document.querySelectorAll('#layers input')){
  const toggle=()=>$(l.value).style.display=l.checked?'':'none';
  toggle();l.onchange=toggle;
}
$('pick').onclick=e=>{const id=e.target.dataset.id;if(id!==undefined)region(+id)};
area.onchange=()=>region(+area.value);
$('zoom').onclick=()=>{zoomed=!zoomed;region(+area.value)};
region(0);

const T=data.track,F=data.fit;
$('track-fit').innerHTML=stats({'航拍拟合内缘半径':fix(F.radius_m,3)+' m','模型内缘半径':fix(T.design_radius_m,3)+' m','拟合直道 / 模型直道':fix(F.one_straight_m,3)+' / '+fix(T.design_straight_m,3)+' m','点到模型线均方根':fix(T.design_rmse_m,3)+' m'});
let graph='<g transform="translate(310 178) scale(3.03)">';
for(let n=8;n>=0;n--){
  const r=T.design_radius_m+n*F.assumptions.lane_m,l=T.design_straight_m/2;
  graph+=`<rect x="${-l-r}" y="${-r}" width="${(r+l)*2}" height="${2*r}" rx="${r}" fill="${n===8?'#324d61':n===0?'#c6dadc':'none'}" stroke="white" stroke-width=".32"/>`;
}
graph+=T.fit.map(([x,y,i,d,g])=>`<circle cx="${y}" cy="${x}" r="1.28" fill="#ff8653" stroke="#362523" stroke-width=".29"><title>内起第 ${i+1} 条线　偏差 ${fix(g,3)} m</title></circle>`).join('');
graph+='</g><g fill="#213e50" text-anchor="middle"><text x="310" y="168" font-size="42" font-weight="600">400 m</text><text x="310" y="207" font-size="18">8 道　/　9 条分界线</text><text x="562" y="33" font-size="18">N　→</text><text x="310" y="345" font-size="14">局部坐标　·　按假定尺度展开</text></g>';
$('oval').innerHTML=graph;
// Floor marks in metres. Solve the two projective equations for (x,y).
const court=data.courts;
const [bw,bh,east,inner,sy,ny,vw,vh,bx,by,hy,hw]=court.adopted;
function local(u,v){
  const [r,s,t]=court.homography;
  const a=r[0]-u*t[0],b=r[1]-u*t[1],c=u*t[2]-r[2];
  const d=s[0]-v*t[0],e=s[1]-v*t[1],f=v*t[2]-s[2];
  return [(e*c-b*f)/(a*e-b*d),(a*f-c*d)/(a*e-b*d)];
}
const [ox,oy,tilt]=court.placement;
const phase=tilt*Math.PI/180,pole=.3*Math.PI/180;
const ex=168.72+40*Math.sin(pole)-ox,ey=102.48-40*Math.cos(pole)-oy;
const ax=ex*Math.cos(phase)+ey*Math.sin(phase),ay=-ex*Math.sin(phase)+ey*Math.cos(phase);
let plot='<rect width="730" height="516" rx="7" fill="#e9f0f1"/><g transform="translate(316 458) scale(8.04 -8.04)">';
for(let k=8;k>=0;k--){
  const r=120/Math.PI-.3+1.22*k;
  plot+=`<path d="M ${ax-r},${ay} A ${r} ${r} 0 0 1 ${ax+r},${ay}v16 h${-2*r}Z" fill="${k===8?'#b25943':k===0?'#91a791':'none'}" stroke="white" stroke-width=".144"/>`;
}
plot+='<g id="courtTrackDots">';
for(const [u,v,i,dev]of court.lane_controls){
  const [x,y]=local((u+172)*1.5,(v+222)*1.5);
  plot+=`<circle cx="${x}" cy="${y}" r=".406" fill="#122f44" stroke="#b6e4f6" stroke-width=".087"><title>弯道采样 · 与模型线相差 ${fix(Math.abs(dev),2)} m</title></circle>`;
}
plot+=`</g><rect width="${bw}" height="${bh}" fill="#ac553d"/><g stroke="white" stroke-width=".126" fill="#447971">`;
for(let x of [inner,east])for(let y of [sy,ny]){
  plot+=`<g transform="translate(${x} ${y})"><rect x="-4.5" y="-9" width="${vw}" height="${vh}"/><path d="M-4.5 -3h9M-4.5 3h9"/><path d="M-5.1 0h10.2" stroke="#173b48" stroke-width=".27"/></g>`;
}
plot+=`<g transform="translate(${bx} ${by})"><rect x="-7.5" y="-14" width="15" height="28"/><path d="M-7.5 0h15"/><circle r="1.8" fill="#b65b40"/>`;
function keylines(y,dir){
  return `<g transform="translate(0 ${y}) scale(1 ${dir})"><rect x="-2.45" width="4.9" height="5.8" fill="#b65b40"/><circle cy="5.8" r="1.8" fill="none"/><path d="M-6.68 0v2.7a6.78 6.78 0 0 0 13.36 0V0" fill="none"/></g>`;
}
plot+=keylines(-14,1)+keylines(14,-1)+`</g><g transform="translate(${bx} ${hy})"><rect x="-7.5" width="${hw}" height="8.35" fill="none"/>`+keylines(0,1)+'</g></g><g id="courtFieldDots">';
for(let [name,u,v,U,V]of court.controls){
  const [x,y]=local(u,v),[m,n]=local(U,V);
  plot+=`<path d="M ${x} ${y} L ${m} ${n}" stroke="#143e49" stroke-width=".171"/><circle cx="${x}" cy="${y}" r=".413" fill="#ffdb57" stroke="#552d16" stroke-width=".118"><title>${name} · ${pix(Math.hypot(U-u,V-v))}</title></circle>`;
}
plot+='</g></g><g font-size="18" font-weight="500" fill="#173c4f" text-anchor="middle"><text x="594" y="84">四片排球场</text><text x="405" y="84">篮球练习区</text><text x="130" y="60" fill="#132f39">弯道采样</text><text x="680" y="33">N ↑</text><text x="400" y="492">篮球场</text><text x="128" y="481">10 m</text></g><path d="M 88 455v6h80.4v-6" fill="none" stroke="#183846" stroke-width="2"/>';
$('courtPlan').innerHTML=plot;
$('fieldPts').onchange=()=>$('courtFieldDots').style.display=$('fieldPts').checked?'':'none';
$('trackPts').onchange=()=>$('courtTrackDots').style.display=$('trackPts').checked?'':'none';
$('courtMetrics').innerHTML=stats({'模型场地尺寸':fix(bw,1)+' × '+fix(bh,1)+' m','场地标记中位偏差':pix(court.court_px.median),'场地标记最大偏差':pix(court.court_px.max),'弯道采样中位偏差':fix(court.track_m.median,3)+' m'});

// The two close studies use the same 3-D coordinates as the master.
const labels83=['广场向西北','涌泉池与君复体育馆','池畔向东','冬日向南'];
const detailKeys=['sc35','sc39','sc12','snowview'];
function layerSwitch(toggle,group){
  const q=$(toggle),g=$(group);
  const flip=()=>g.style.display=q.checked?'':'none';
  q.onchange=flip;flip();
}
function areaPath(series,xy,loop){
  return 'M'+series.map(p=>xy(p).map(v=>fix(v,3)).join(' ')).join('L')+(loop?'Z':'');
}
function study(i){
  const p=data.profiles[i],all=[...p.initial.boundary_px,...p.detailed.boundary_px,...p.outline_px];
  const x=all.map(a=>a[0]),y=all.map(a=>a[1]);
  const x0=Math.min(...x),x1=Math.max(...x),y0=Math.min(...y),y1=Math.max(...y);
  const scale=Math.min(668/(x1-x0),334/(y1-y0));
  const xy=([u,v])=>[370+scale*(u-(x1+x0)/2),223+scale*(v-(y1+y0)/2)];
  let html='<g stroke="#d5dfe4" stroke-width=".9">';
  for(let x=10;x<740;x+=36)html+='<path d="M'+x+' 0v426"/>';
  for(let y=8;y<426;y+=36)html+='<path d="M0 '+y+'h740"/>';
  html+='</g><text x="23" y="33" font-size="19">'+labels83[i]+'</text>';
  html+='<g id="firstRim"><path fill="#ebac842a" stroke="#ab4828" stroke-width="2.6" stroke-dasharray="8 6" d="'+areaPath(p.initial.boundary_px,xy,true)+'"/></g>';
  html+='<g id="finalRim"><path fill="#40869a26" stroke="#005d78" stroke-width="3.8" d="'+areaPath(p.detailed.boundary_px,xy,true)+'"/></g>';
  html+='<g id="pictureRim"><path fill="none" stroke="#9b6813" stroke-width="1.6" d="'+areaPath(p.outline_px,xy,true)+'"/>';
  for(let [j,q]of p.outline_px.entries()){
    let [u,v]=xy(q);
    html+='<circle cx="'+u+'" cy="'+v+'" r="4.33" fill="#ffd254" stroke="#734108" stroke-width="1.5"><title>轮廓点 '+(j+1)+'　('+q.join(', ')+')</title></circle>';
  }
  $('outlineProof').innerHTML=html+'</g>';
  for(let [j,b]of Array.from($('stoneHeads').children).entries()){
    b.setAttribute('aria-pressed',String(i===j));
    b.onclick=()=>study(j);
  }
  put('outlineCaption',['金石交界','保留顶面的凹陷','石座下缘','雪层下的石面'][i]);
  put('outlineText',p.title+'　·　'+p.outline_px.length+' 处轮廓点');
  $('outlineStats').innerHTML=stats({'初版':pix(p.initial.radial[0]),'细化后':pix(p.detailed.radial[0]),'细化后最大偏差':pix(p.detailed.radial[2])});
  $('visitStone').href='#ref-'+detailKeys[i];
  for(let [tog,g]of [['showFixed','pictureRim'],['showOld','firstRim'],['showCarved','finalRim']])layerSwitch(tog,g);
}
study(1);
for(let a of document.querySelectorAll('.detailBox a[href^="#ref-"]'))a.onclick=e=>{
  e.preventDefault();
  const id=a.hash.slice(5);
  const k=places.findIndex(d=>d.key===id);
  if(k<0)return;
  history.replaceState(null,'',a.hash);
  choose(k);$('photos').scrollIntoView({block:'start'});
};
{
  const q=data.landing;
  const xy=([x,y])=>[78+11.14*x,64-10.95*y];
  let draw='<rect y="59" width="740" height="246" fill="#e9eff1"/>';
  draw+='<g id="stepStrokes">';
  for(let block of ['lower','upper']){
    for(let k=4;k>0;k--){
      let row=q.edges[block+k];
      const A=xy(row[0]),B=xy(row[3]);
      const boundary=areaPath(row,xy,false);
      draw+='<path fill="'+(block=='upper'?'#c9dde2':'#f7f5f1')+'" d="'+boundary+' L'+B[0]+' 59 L'+A[0]+' 59 Z"/><path fill="none" stroke="#0a536b" stroke-width="1.74" d="'+boundary+'"/>';
    }
  }
  draw+='<path stroke="#33556b" stroke-width="3" d="M71 63 H682" /><g fill="#718d9d">';
  for(const x of [15.1,18.37,31.35,34.57])draw+='<rect x="'+(xy([x,0])[0]-6)+'" y="53" width="12" height="16"/>';
  draw+='</g><rect fill="#567789" x="523" y="50" width="78" height="51" rx="3"/><circle fill="#567789" cx="96" cy="74" r="21"/><path d="M321 230l69 3" stroke="#8b582d" stroke-width="8"/></g>';
  draw+='<g id="stepSaved">';
  for(let [tag,m]of Object.entries(q.points)){
    let [x,y]=xy(m.local_xyz);
    draw+='<circle cx="'+x+'" cy="'+y+'" r="4.56" fill="#ffcb55" stroke="#6b4811" stroke-width="1.675"><title>局部坐标 ('+m.local_xyz.join(', ')+') m</title></circle>';
  }
  draw+='</g><g text-anchor="middle" font-size="19"><text x="352" y="36">蕙兰之厅</text><text x="96" y="36">钟楼</text><text x="562" y="36">玻璃塔</text><text x="362" y="137">上平台</text><text x="449" y="251">中间平台</text><text x="471" y="311">广场</text><text x="98" y="286">10 m</text></g>';
  draw+='<path d="M42 297v7h111.4v-7" stroke="#33556b" stroke-width="2" fill="none"/>';
  draw+='<path fill="#b2cdd6" stroke="#245975" stroke-width="2" d="M43 415V367h136v6h13v6h13v6h13v6h205v6h13v6h13v6h13v6h234H43Z"/>';
  draw+='<g font-size="18" text-anchor="middle"><text x="116" y="354">1.027 m</text><text x="319" y="379">0.545 m</text><text x="594" y="394">0.063 m</text></g>';
  $('stepPlot').innerHTML=draw;
  $('stepStats').innerHTML=stats({'参照点中位偏差':pix(q.median_px),'估读位置':Object.keys(q.points).length+' 处','踏步': '4 级 + 4 级'});
  layerSwitch('stepMarks','stepSaved');layerSwitch('stepModel','stepStrokes');
}

{
  const f=data.flight,blocks=f.groups,select=$('flightGroup'),panel=$('flightView');
  const addOption=(id,title)=>{
    let t=document.createElement('option');t.value=id;t.textContent=title;select.append(t);
  };
  addOption('all','全校　/　64 个角点');
  addOption('fit','定位用点　/　22 个角点');
  addOption('reserve','单独复核　/　42 个角点');
  for(let q of blocks)addOption(q.key,q.label+'　·　'+(f.controls.includes(q.key)?'定位':'复核'));
  const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
  const t=f.building_check;
  $('flightImage').setAttribute('href',f.image);
  $('fullFlight').href=f.image;
  const fieldColor='#70eaff',fileColor='#ffcb48';
  function aerial(){
    const key=select.value;
    const one=blocks.find(b=>b.key===key);
    const sets=one?[one]:key==='all'?blocks:blocks.filter(b=>f.controls.includes(b.key)===(key==='fit'));
    const context=key==='heqin',mark=$('fObs').checked,model=$('fPhys').checked;
    let rect=[313,325,1195,813.62];
    if(one){
      const pts=[...one.ref,...one.projected,...(context?t.projected:[])];
      const x=pts.map(q=>q[0]),y=pts.map(q=>q[1]);
      const x0=Math.min(...x),x1=Math.max(...x),y0=Math.min(...y),y1=Math.max(...y);
      const width=Math.max(159,(x1-x0)*1.55,(y1-y0)*2.07),height=width*1280/1880;
      rect=[(x0+x1-width)*.5,(y0+y1-height)*.5,width,height];
    }
    panel.setAttribute('viewBox',rect.join(' '));
    $('flightOut').hidden=!one;
    $('northCase').hidden=context;
    const r=rect[2]/(one?150:186);
    let s='';
    if($('fOsm').checked&&(context||key==='reserve'||key==='all')){
      s+='<polygon id="flightOSM" fill="#ef8aba25" stroke="#ff9bc9" stroke-width="'+r*.48+'" stroke-dasharray="'+r*1.8+' '+r*.67+'" points="'+t.projected.map(q=>q.join(',')).join(' ')+'"/>';
      if(context&&model)s+='<polygon fill="#67eaff13" stroke="'+fieldColor+'" stroke-width="'+r*.44+'" points="'+one.projected.map(q=>q.join(',')).join(' ')+'"/>';
    }
    for(const b of sets){
      for(let j=0;j<b.ref.length;j++){
        const [x,y]=b.ref[j],[u,v]=b.projected[j],error=Math.hypot(x-u,y-v);
        s+='<g data-marker="'+b.key+'"><title>'+esc(b.label)+'　'+(j+1)+'　'+pix(error)+'</title>';
        if(mark&&model&&$('fLines').checked)s+='<path d="M'+x+' '+y+' L'+u+' '+v+'" stroke="#151d2b" stroke-width="'+r*.76+'"/><path d="M'+x+' '+y+' L'+u+' '+v+'" stroke="#ffffff" stroke-width="'+r*.36+'"/>';
        if(model)s+='<rect x="'+(u-r)+'" y="'+(v-r)+'" width="'+(2*r)+'" height="'+(2*r)+'" stroke="#142d41" stroke-width="'+(r*.34)+'" fill="'+fieldColor+'"/>';
        if(mark)s+='<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fileColor+'" stroke="#4e3010" stroke-width="'+r*.31+'"/>';
        if(!one)s+='<circle cx="'+x+'" cy="'+y+'" r="'+r*1.67+'" fill="transparent" style="cursor:zoom-in"/>';
        s+='</g>';
      }
    }
    $('flightMarks').innerHTML=s;
    let n,summary;
    if(one){
      n=(f.controls.includes(key)?'定位用点':'单独复核')+'　'+one.n+' 个角点';
      const values={'本组用途':n,'中位偏差':pix(one.median),'最大偏差':pix(one.worst)};
      if(context)values['同高度地图轮廓的中位偏差']=pix(t.osm_at_equal_height.median);
      $('flightStats').innerHTML=stats(values);
      summary=context?'把 OSM 的平面轮廓抬到模型的 46.8 米檐口高度，画成粉色虚线。四角与航拍的偏差均受檐口出挑和相机角度影响。逐组撤去定位点复算，模型轮廓在六次比较中都更接近这幅航拍。':'在原始参考图上量取直线距离。缩放画面不改变这些数值。树冠、平台标签和远处屋檐会给读数带来误差。';
    }else{
      $('flightStats').innerHTML=stats({'定位点中位偏差':pix(f.fit.median),'复核点中位偏差':pix(f.test.median),'复核点最大偏差':pix(f.test.worst)});
      summary='偏差以参考图像素计。复核点未参与这次相机定位。建模时也参考过这套全景中的其他取景，无法据此推算实地精度。';
    }
    put('flightNote',summary);
  }
  function showGroup(key){select.value=key;aerial()}
  $('flightMarks').onclick=e=>{const pick=e.target.closest('[data-marker]');if(pick)showGroup(pick.dataset.marker)};
  $('flightOut').onclick=()=>showGroup('all');
  $('northCase').onclick=()=>showGroup('heqin');
  for(const k of ['fObs','fPhys','fLines','fOsm','flightGroup'])$(k).onchange=aerial;
  aerial();
}
for(const link of document.querySelectorAll('a[href^="http"]')){link.setAttribute('target','_blank');link.setAttribute('rel','noopener noreferrer')}
})();
