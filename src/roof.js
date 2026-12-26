// Standalone under the comparison page, using the same 563 m orthographic camera.
(()=>{
'use strict';
const $=id=>document.getElementById(id);
const data=JSON.parse($('dataset').textContent);
const {cells,names,summary}=data.roofs,view=$('roofView'),select=$('roofArea');
const center=data.roofCenter,project=([x,y])=>[(563+2*(x-center[0])).toFixed(2),(316.6875-2*(y-center[1])).toFixed(2)];
const valid=[...Array.from({length:12},(_,n)=>n),...Array.from({length:17},(_,n)=>n+17)];
const keyOf=(x,y)=>x+'/'+y;
const find=new Map(cells.map((c,i)=>[keyOf(c.col,c.row),i]));
const labels={main:'本部主要建筑',west:'西区原校舍'};
const groups=['main','west',...valid];
const choice=k=>labels[k]||names[k];
select.innerHTML=groups.map(n=>`<option value="${n}">${choice(n)}</option>`).join('');
const corners=cells.map(c=>c.polygon.map(project).map(q=>q.join(',')).join(' '));
$('roofBorders').innerHTML=data.bounds.map(p=>`<path d="${p}"/>`).join('');
$('roofEdges').innerHTML=data.parts.map((b,i)=>valid.includes(i)?`<path d="${b.shape}" data-part="${i}"/>`:'').join('');
$('roofCells').innerHTML=corners.map((shape,i)=>`<polygon points="${shape}" data-cell="${i}"/>`).join('');
const tiles=Array.from($('roofCells').children),edges=Array.from($('roofEdges').children);
let area='main',cut=.75,mode='delta',pin=null,large=false;
const whole='0 0 1126 633.375',n=(v,k=2)=>v===null?'—':v.toFixed(k),m=(v,d=false)=>v===null?'—':(d&&v>0?'+':'')+n(v)+' m';
const signed=['#1f547e','#30769b','#6ea6bf','#a0c2d3','#d5dee0','#e2c49e','#d99871','#c36045','#963e35'];
const series=['#dae5e7','#c1d6db','#a4c6d5','#83b1cc','#649abb','#4a80ac','#356694','#255077','#193658'];
function ramp(c){
  let v=c[mode];
  if(v===null)return 'url(#nullGrid)';
  const value=mode==='delta'?(v+8)/2:(v-6)/3;
  return (mode==='delta'?signed:series)[Math.max(0,Math.min(8,Math.round(value)))];
}
function relevant(i){return area==='main'?i>=0&&i<=9:area==='west'?i>=17&&i<=31:i===area}
function report(){
  const s=summary.find(d=>d.group===area&&d.threshold===cut),val=s.median_abs_delta_m;
  const head=$('roofMain');
  head.innerHTML=`<div>配对网格<strong>${s.pairs}<span> 格</span></strong></div><div>绝对差中位数<strong>${n(val)}${val===null?'':'<span> m</span>'}</strong></div>`;
  head.dataset.pairs=String(s.pairs);
  const rows=[['达到覆盖率',s.screened+' 格'],['其中缺少预测',s.missing+' 格'],['卫星估计中位数',m(s.predicted_m)],['模型屋面中位数',m(s.model_m)],['模型减预测的中位差',m(s.model_minus_pred_m,true)]];
  $('roofMeasures').innerHTML=rows.map(([a,b])=>`<div><dt>${a}</dt><dd>${b}</dd></div>`).join('');
  let note='';
  if(!s.screened)note='没有达到该覆盖率的网格。细长或狭小的屋面可能无法覆盖一个完整网格。可降低筛选门槛查看。';
  else if(!s.pairs)note='这些网格在原始数据中均缺测。现有模型依据地图和可用影像建立。';
  else if(area===9)note='降低门槛后只能读到楼群边缘的少数网格。结合建造年代，这些值不适合用作综合楼楼高。';
  else if(area==='west')note='旧校舍的模型高度主要按层数估算。细小屋面与周边地物容易混入同一预测格，请同时看平面。';
  else if(area==='main')note='本部按 10 组楼筛选。小型构筑物和后加的球场屋盖不计入。调整覆盖率可查看结果是否稳定。';
  else if(s.pairs<4)note='本组可比较的网格很少，结果会明显受单格影响。';
  else note='相邻网格有共同的观测条件。该差值用来发现偏差，没有现场测量的楼高作基准。';
  $('roofComment').textContent=note;
}
function label(i){
  const box=$('cellReport'),g=$('roofPin');
  if(i===null){delete box.dataset.cell;box.textContent='点选网格，查看原值与模型取样。';g.replaceChildren();return}
  const c=cells[i],enough=c.area>=cut,has=c.model!==null;
  const yes=enough&&c.value!==null&&relevant(c.id);
  const note=!has?'未命中屋面':!enough?'覆盖率不足':c.value===null?'卫星缺测':!relevant(c.id)?'范围外':'计入统计';
  const title=c.id>=0?names[c.id]:'非建筑格';
  box.innerHTML=`<div><b>${title}</b><span>${note}</span></div><div class="cellHeights">
     <span>估计 <b>${m(c.value)}</b></span><span>模型 <b>${m(c.model)}</b></span><span>差值 <b>${yes?m(c.delta,true):'—'}</b></span></div>
     <div class="gridMeta">UTM 51N　·　列 ${c.col}　行 ${c.row}　·　屋面覆盖 ${n(100*c.area,1)}%</div>`;
  g.innerHTML=`<polygon points="${corners[i]}" stroke="#fff" stroke-width="5"/><polygon points="${corners[i]}" stroke="#18222a" stroke-width="2"/>`;
  box.dataset.cell=String(i);
}
function setView(){
  $('roofZoom').disabled=typeof area!=='number';
  $('roofZoom').textContent=large?'返回全图':'放大本组';
  $('roofZoom').setAttribute('aria-pressed',String(large));
  if(!large){view.setAttribute('viewBox',whole);return}
  const element=edges.find(p=>+p.dataset.part===area);
  let r=element.getBBox();
  if(r.width<1){view.setAttribute('viewBox',whole);return}
  const width=Math.max(200,r.width+70,(r.height+70)*16/9);
  const height=width*9/16;
  view.setAttribute('viewBox',[r.x+r.width/2-width/2,r.y+r.height/2-height/2,width,height].join(' '));
}
function paint(reset=false){
  for(let i=0;i<cells.length;i++){
    const c=cells[i],t=tiles[i],within=relevant(c.id),ok=c.area>=cut;
    let color='transparent',alpha=0;
    if(mode==='value'&&c.value!==null){color=ramp(c);alpha=.21}
    if((ok&&within)||(ok&&typeof area!=='number')){
       color=ramp(c);alpha=within?.97:.42;
    }else if(!ok&&within&&c.id>=0&&mode==='model'){color=ramp(c);alpha=.21}
    if(t.getAttribute('fill')!==color)t.setAttribute('fill',color);
    t.setAttribute('fill-opacity',alpha);
    t.classList.toggle('selectedGroup',ok&&within);
  }
  for(const el of edges)el.classList.toggle('focus',typeof area==='number'&&+el.dataset.part===area);
  for(const b of $('roofMode').children)b.setAttribute('aria-pressed',String(b.dataset.m===mode));
  for(const b of $('roofLimit').children)b.setAttribute('aria-pressed',String(+b.dataset.p===cut));
  const diff=mode==='delta',palette=diff?signed:series;
  $('roofScale').innerHTML=`<span>${diff?'较低　−8':'≤ 6'}</span><div>${palette.map(c=>`<i style="background:${c}"></i>`).join('')}</div><span>${diff?'+8 m　较高':'≥ 30 m'}</span><span class="stripe">缺测</span>`;
  const belongs=c=>relevant(c.id)&&c.area>=cut;
  if(reset||pin===null)pin=cells.findIndex(c=>belongs(c)&&c.value!==null);
  if(pin<0)pin=cells.findIndex(belongs);
  if(pin<0)pin=cells.findIndex(c=>relevant(c.id));
  if(pin<0)pin=null;
  report();setView();label(pin);
}
function switchGroup(k){
  area=k;select.value=String(k);
  if(typeof k!=='number')large=false;
  paint(true);
}
$('roofZoom').onclick=()=>{large=!large;setView()};
select.onchange=()=>switchGroup(/^[0-9]+$/.test(select.value)?Number(select.value):select.value);
for(const b of $('roofMode').children)b.onclick=()=>{mode=b.dataset.m;paint()};
for(const b of $('roofLimit').children)b.onclick=()=>{cut=+b.dataset.p;paint(true)};
view.onclick=e=>{
  const cur=e.target.closest('[data-cell]');if(!cur)return;
  const i=+cur.dataset.cell;
  pin=i;label(pin);
  view.focus({preventScroll:true});
};
view.onkeydown=e=>{
  const v={ArrowUp:[0,-1],ArrowRight:[1,0],ArrowDown:[0,1],ArrowLeft:[-1,0]}[e.key];
  if(!v||pin===null)return;e.preventDefault();e.stopPropagation();
  const c=cells[pin],n=find.get(keyOf(c.col+v[0],c.row+v[1]));
  if(n!==undefined){pin=n;label(pin)}
};
$('roofCurrent').onclick=()=>{
  const group=+$('area').value;
  $('heights').open=true;large=valid.includes(group);switchGroup(large?group:'main');
  $('heights').scrollIntoView({block:'start',behavior:'instant'});
  history.replaceState(null,'','#heights');
};
$('heights').addEventListener('toggle',()=>{if($('heights').open)setView()});
// A change of aggregation is intentional. CNBH works per grid cell, this analysis per footprint.
paint(true);
})();
