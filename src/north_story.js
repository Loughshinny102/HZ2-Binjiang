(()=>{
 const $=id=>document.getElementById(id);
 const book=JSON.parse($('dataset').textContent).north, camera=book.skyline.observations;
 const area=$('northlook'), tabs=[...$('northNav').children], svg=$('northScene');
 const full=[0,0,1880,1280],zoomFrames=[[882,82,440,299.574],[592,123,412,280.51],[756,-149,677,460.94]];
 let page=0, pos=0, close=false, ready=false;
 const toggle=(e,on)=>e.setAttribute('aria-pressed',String(on));
 const study=()=>page===3;
 function refresh(){
    if(!area.open)return;
    const inspect=study(), source=inspect?camera[pos]:book.views[page], map=inspect&&$('northOSM').checked;
    const pick=inspect?null:source.points[pos];
    const view=close?(inspect?zoomFrames[pos]:[Math.max(0,Math.min(994,pick.xy[0]-443)),Math.max(0,Math.min(1280-886*1280/1880,pick.xy[1]-443*1280/1880)),886,886*1280/1880]):
        (inspect&&pos===2&&map?[-121,-164.77,2122,1444.77]:full);
    if($('northFrame').getAttribute('href')!==source.image)$('northFrame').setAttribute('href',source.image);
    svg.setAttribute('viewBox',view.join(' '));
    $('northZoom').textContent=close?'返回全图':'查看局部';
    $('northShow').closest('label').title=inspect?'显示屋顶投影的读点':'显示可点选的数字';
    $('northOSMBox').hidden=!inspect;
    $('northKey').hidden=!map;
    $('northStudy').hidden=!inspect;
    $('northFull').href=source.image;
    $('northOriginal').href=inspect?source.url:book.layout_source;
    $('northOriginal').textContent=inspect?source.name+'实景 ↗':'航拍原景 ↗';
    $('northProject').href=page<2?book.project_photos:'https://www.openstreetmap.org/way/626573870';
    $('northProject').textContent=page<2?'施工照片 · 第 13 页':'地图轮廓 ↗';
    const r=view[2]/Math.max(310,svg.getBoundingClientRect().width);
    $('northBackdrop').innerHTML=view[1]<0?'<rect x="-210" width="2330" y="-190" height="191" fill="url(#northHatch)"/>':'';
    tabs.forEach((t,i)=>toggle(t,i===page));
    [...$('northChoices').children].forEach((c,i)=>toggle(c,i===pos));
    let ink='';
    if(inspect){
        const mark=source.measured, model=source.estimated, old=source.flat_osm;
        const small=svg.clientWidth<540, side=close?(small?3.1:4.1):3.27;
        const median=book.skyline.median_px;
        $('northTitle').textContent='同一轮廓，两种标高';
        $('northHint').textContent=pos===2&&map?'斜纹区超出原画幅上边界':'参考画幅 1880 × 1280';
        $('northText').textContent='保持相机和地图底面不动，比较塔顶投影与实景标记之间的距离。'+(pos===2&&map?'若按地图中的 160 米建造，两个角点都会越过画幅上缘。':'连线越短，该点越接近实景中的位置。');
        $('northStats').innerHTML=[['当前视角',mark.length+' 处读点'],['三视角合计',book.skyline.mark_count+' 处读点'],['地图标高中位偏差',median.osm_160.toFixed(2)+' px'],['斜顶模型中位偏差',median.profile.toFixed(2)+' px']].map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('');
        $('northScope').textContent='模型檐口约 94 至 102 米。三个视角的读点参与了高度选择，像素差只能评价这些视角的吻合程度。';
        for(let i=0;i<mark.length;i++){
            const [x,y]=mark[i],[u,v]=model[i],[X,Y]=old[i];
            if(map){
                ink+='<path d="M'+x+' '+y+'L'+X+' '+Y+'" fill="none" stroke="#ffabc7" stroke-width="'+1.6*r+'" stroke-dasharray="'+4.1*r+' '+3.2*r+'"/>';
                ink+='<g transform="translate('+X+' '+Y+') rotate(45) scale('+r+')"><rect x="-3.7" y="-3.7" width="7.4" height="7.4" stroke="#491e36" stroke-width="1.1" fill="#ff94bd"/></g>';
            }
            ink+='<path d="M'+x+' '+y+'L'+u+' '+v+'" fill="none" stroke="#b7fcff" stroke-width="'+1.41*r+'"/>';
        }
        for(let i=0;i<mark.length;i++){
            const [x,y]=mark[i],[u,v]=model[i],a=side*r;
            ink+='<circle cx="'+x+'" cy="'+y+'" r="'+a+'" fill="#ffd35e" stroke="#512300" stroke-width="'+1.11*r+'"/>';
            ink+='<rect x="'+(u-a)+'" y="'+(v-a)+'" width="'+2*a+'" height="'+2*a+'" stroke="#001e2a" fill="none" stroke-width="'+3.12*r+'"/>';
            ink+='<rect x="'+(u-a)+'" y="'+(v-a)+'" width="'+2*a+'" height="'+2*a+'" fill="none" stroke="#81fff6" stroke-width="'+1.75*r+'"/>';
        }
    }else{
        $('northTitle').textContent=source.title;
        $('northText').textContent=pick.text;
        $('northHint').textContent='点数字查看细节';
        const small=svg.clientWidth<610;
        const draw=(p,i)=>{
            const [x,y]=p.xy,scale=(small&&!close ? .76 : 1)*r,chosen=i===pos;
            return '<g transform="translate('+x+' '+y+') scale('+scale+')" data-pin="'+i+'"><title>'+p.label+'</title><circle r="17" fill="#000" fill-opacity=".001"/><circle r="13" fill="'+(chosen?'#ab3e26':'#112e41')+'" stroke="white" stroke-width="1.65"/><text fill="white" font-weight="600" text-anchor="middle" style="font-size:13.8px" y="4.8">'+(i+1)+'</text></g>';
        };
        source.points.forEach((p,i)=>{if(i!==pos)ink+=draw(p,i)});
        ink+=draw(pick,pos);
    }
    $('northLabels').innerHTML=$('northShow').checked?ink:'';
    svg.setAttribute('aria-label',inspect?source.name+'屋顶投影对照':source.title+'，当前标记为'+pick.label);
 }
 function rebuild(){
    let rows=study()?camera:book.views[page].points;
    $('northChoices').replaceChildren(...rows.map((p,i)=>{
        let el=document.createElement('button');el.type='button';
        if(!study()){
            const b=document.createElement('b');b.textContent='0'+(i+1);el.append(b);
        }
        el.append(document.createTextNode(study()?p.name:p.label));
        el.onclick=()=>{pos=i;refresh()};
        return el;
    }));
    refresh();ready=true;
 }
 tabs.forEach((t,i)=>t.onclick=()=>{page=i;pos=0;close=study();rebuild()});
 $('northLabels').onclick=e=>{
    const hit=e.target.closest('[data-pin]');
    if(hit){pos=Number(hit.dataset.pin);refresh()}
 };
 $('northShow').onchange=$('northOSM').onchange=refresh;
 $('northZoom').onclick=()=>{close=!close;refresh()};
 const init=()=>{if(area.open)ready?refresh():rebuild()};
 area.addEventListener('toggle',init);
 new ResizeObserver(init).observe($('northScene'));
 init();
})();
