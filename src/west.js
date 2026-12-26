(()=>{
const $=id=>document.getElementById(id), d=JSON.parse($('dataset').textContent).west;
const view=$('westView'), marks=$('westMarks'), group=$('westGroup'), detail=$('westPoint');
const all=d.groups.flatMap(g=>g.points), px=n=>n.toFixed(2)+' px';
for(const [name,value] of [['西区全图 · 51 点','total'],['定位用点 · 25 点','fit'],['未参与求解 · 26 点','test'],...d.groups.map(g=>[g.name+' · '+g.n+' 点',String(g.k)])]){
  group.append(new Option(name,value));
}
$('westImage').setAttribute('href',d.image);
$('fullWest').href=d.image;
let wide=false,focus=null,active=[];
function loadGroup(key,tag=null){
  wide=false;group.value=key;
  const g=d.groups.find(p=>String(p.k)===key), stats=g||d[key];
  active=g?g.points:key==='total'?all:all.filter(p=>p.fit===(key==='fit'));
  focus=active.find(p=>p.tag===tag)||null;
  const entries=[['原估高中位偏差',px(stats.before.median)],['复原后中位偏差',px(stats.after.median)],['复原后最大偏差',px(stats.after.max)]];
  if(g)entries.unshift(['参照高度',g.initial.toFixed(2)+' m']);
  $('westStats').innerHTML=entries.map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('');
  let note=g?'地图编号 '+(544755000+g.k)+'。':'勾选「原估高」可查看按假定层数直接拉伸轮廓得到的粉色三角。';
  if(g&&g.k===66)note+='最南端的斜角入口和弧形屋顶分开建模。粉色三角取自地面轮廓，青框取对应塔顶、女儿墙和外挑屋檐。塔身被全景标签遮挡，入口细节仅作推定。';
  else if(g)note+='复原檐口约 '+g.eaves[0].toFixed(2)+' 米。'+({53:'北侧低屋面。轮廓对照取外挑屋檐，不含高起的屋脊。',54:'南侧白屋盖。屋脊朝南北方向，檐口比北楼高约 3.8 米。',60:'从南端的玻璃楼梯间沿楼梯转角一直看向连廊。女儿墙和局部凸出的楼梯间分开处理。',42:'依据俯瞰图中可见的两层立面估计檐口。此处与 2020 年栅格高度有明显分歧。',43:'这两座方楼在影像里形制相似，取相同层高，前后两侧仍有偏差。',45:'相邻方楼采用相同的窗格与高度。',55:'旧影像里能分辨出长连廊两侧的栏杆，棚架尺寸为估计值。',58:'仅两个角点读数。蓝色雨棚位于小球场北半部，坡度为推定。'}[g.k]||'');
  else note+='前后使用同一相机，复原值包含挑檐和不同高度的屋盖。';
  $('westNote').textContent=note;
  for(const b of document.querySelectorAll('[data-openwest]'))b.setAttribute('aria-pressed',String(b.dataset.openwest===key));
  detail.replaceChildren();
  const sel=document.createElement('select');sel.id='westPick';sel.setAttribute('aria-label','逐点读数');
  sel.append(new Option('选择角点',''));
  for(const p of active)sel.append(new Option(p.tag+' · '+(p.fit?'定位':'复核'),p.tag));
  detail.append(sel,document.createElement('span'));
  sel.onchange=()=>{focus=active.find(p=>p.tag===sel.value)||null;render()};
  sel.value=focus?.tag||'';
  render();
}
function render(){
  const g=group.value;
  let frame=[432,262,1128,768];
  if(wide)frame=[0,0,1880,1280];
  else if(!isNaN(Number(g))){
    const b=active.flatMap(p=>[p.ref,p.proxy,p.projected]), X=b.map(p=>p[0]),Y=b.map(p=>p[1]);
    const x=Math.min(...X),y=Math.min(...Y),l=Math.max(...X)-x,h=Math.max(...Y)-y;
    let w=Math.max(153,l*1.31,h*2.013),k=w*1280/1880;
    frame=[x+(l-w)/2,y+(h-k)/2,w,k];
  }
  view.setAttribute('viewBox',frame.join(' '));
  const r=frame[2]*.0064, pencil='#142b40', obs='#ffd453', neo='#65ecff', prior='#ff8cbb';
  $('westOut').textContent=wide?'聚焦西区':isNaN(Number(g))?'切到全景':'返回西区';
  const lines=$('wJoin').checked,display=$('wObs').checked;
  let svg='';
  for(const p of active){
    const [x,y]=p.ref,[u,v]=p.projected,[a,b]=p.proxy;
    const path=(ax,ay,bx,by,c)=>'<path d="M'+ax+' '+ay+'L'+bx+' '+by+'" stroke="'+c+'" stroke-width="'+r*.39+'" />';
    svg+='<g data-west="'+p.tag+'"><title>'+p.tag+' · '+px(p.after)+'</title>';
    if($('wBase').checked){
      if(lines&&display)svg+=path(x,y,a,b,prior);
      svg+='<path d="M'+a+' '+(b-r*1.3)+'l'+r*1.22+' '+r*2.2+'h'+(-r*2.44)+'z" fill="'+prior+'" stroke="'+pencil+'" stroke-width="'+r*.28+'"/>';
    }
    if($('wNew').checked){
      if(lines&&display)svg+=path(x,y,u,v,neo);
      svg+='<rect x="'+(u-r)+'" y="'+(v-r)+'" width="'+r*2+'" height="'+r*2+'" fill="'+neo+'" stroke="'+pencil+'" stroke-width="'+r*.27+'"/>';
    }
    if(display)svg+='<circle r="'+r*.777+'" cx="'+x+'" cy="'+y+'" fill="'+obs+'" stroke="'+pencil+'" stroke-width="'+r*.312+'"/>';
    if(p===focus)svg+='<circle r="'+r*2.47+'" cx="'+x+'" cy="'+y+'" fill="none" stroke="#fff" stroke-width="'+r*.331+'"/>';
    svg+='<circle r="'+r*1.85+'" cx="'+x+'" cy="'+y+'" fill="transparent"/></g>';
  }
  marks.innerHTML=svg;
  detail.lastElementChild.textContent=focus?'原估高 '+px(focus.before)+'　复原 '+px(focus.after)+'　高度 '+focus.site[2].toFixed(2)+' m':'选择角点，查看估高与复原的偏差。';
}
group.onchange=()=>loadGroup(group.value);
for(const id of ['wObs','wNew','wBase','wJoin'])$(id).onchange=render;
$('westOut').onclick=()=>{if(!wide&&!isNaN(Number(group.value)))loadGroup('total');else{wide=!wide;render()}};
for(const b of document.querySelectorAll('[data-openwest]'))b.onclick=()=>loadGroup(b.dataset.openwest);
marks.onclick=e=>{
  const item=e.target.closest('[data-west]');
  if(!item)return;
  loadGroup(item.dataset.west.split('-')[0],item.dataset.west);
};
loadGroup('total');
})();
