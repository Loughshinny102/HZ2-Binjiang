(() => {
  const el = s => document.getElementById('pa-'+s)
  if (!el('plot')) return
  const data=JSON.parse(el('observations').textContent)
  const tags=['操场上空','草坪北望','旧篮球场','跑道直道','泳馆西南角']
  const notes=[
    '从上方看时，金属包边和屋面都很亮，接缝位置较难辨认。',
    '右侧屋面向后延伸，最右三点超出正面包边的投影范围。',
    '篮球架挡住了右侧的拱边，只取无遮挡的一段。',
    '按施工方照片的原始像素计算。最靠右的一点超出比较范围。',
    '这个方向只剩五个定位参照，透视对相机姿态尤其敏感。'
  ]
  const photo=el('photo'), alt=el('variant'), svg=el('plot')
  tags.forEach((tag,i)=>photo.append(new Option(tag,i)))
  photo.value='1'
  function draw(){
    const id=+photo.value, v=data[id], j=+alt.value
    const xData=v.observed.map(p=>p[0])
    const yData=[...v.observed.map(p=>p[1]),...v.trace.flatMap(p=>p.slice(1))]
    const W=660,X0=Math.min(...xData),X1=Math.max(...xData),Y0=Math.min(...yData),Y1=Math.max(...yData)
    const s=(W-56)/(X1-X0)
    const H=Math.max(178,Math.ceil((Y1-Y0)*s+86))
    const px=x=>+(28+(x-X0)*s).toFixed(2)
    const py=y=>+((H-28-(Y1-Y0)*s)/2+(y-Y0)*s).toFixed(2)
    const path=k=>v.trace.map((p,i)=>(i?'L':'M')+px(p[0])+' '+py(p[k])).join('')
    const mark=X1-X0>410?40:X1-X0>155?20:10
    const ruler=mark*s
    const raw=v.observed.map(([x,y],i)=>{
      const a=px(x),b=py(y)
      const tip='<title>源图位置 ('+x+', '+y+')</title>'
      return v.in_common_span[i]?
      '<circle cx="'+a+'" cy="'+b+'" r="5.2" fill="#fff" stroke="#142e40" stroke-width="2.3">'+tip+'</circle>':
      '<path d="M'+(a-5)+' '+(b-5)+'l10 10m-10 0l10 -10" stroke="#818f99" stroke-width="2.4">'+tip+'</path>'
    }).join('')
    const rulerText='<g transform="translate(28 '+(H-15)+')" fill="none" stroke="#647989"><path d="M0 0h'+ruler+'M0 -6v7M'+ruler+' -6v7" stroke-width="1.7"/><text x="'+(ruler+12)+'" y="3" fill="#526775" stroke="none" font-size="19">'+mark+' px</text></g>'
    svg.setAttribute('viewBox','0 0 '+W+' '+H)
    svg.setAttribute('height',H)
    svg.setAttribute('width',W)
    svg.setAttribute('aria-label',tags[id]+'的南端包边，实拍读点、现模型和'+alt.selectedOptions[0].text+'的投影')
    svg.innerHTML='<path d="'+path(1+j)+'" stroke="#af3f25" stroke-dasharray="10 7" stroke-width="3" fill="none"/><path d="'+path(1)+'" fill="none" stroke="#1d5868" stroke-width="3.6"/>'+raw+rulerText
    el('count').textContent=v.compared+' / '+v.samples
    el('err').textContent=v.median_abs_y[0].toFixed(2)+' px'
    el('alt').textContent=v.median_abs_y[j].toFixed(2)+' px'
    el('caption').textContent=v.resolution.join(' × ')+' 像素，'+v.controls+' 处定位参照。偏差取竖向距离绝对值的中位数。'+notes[id]
    el('ref').href='#ref-'+v.key
    el('web').href=v.source
  }
  photo.addEventListener('change',draw)
  alt.addEventListener('change',draw)
  draw()
})();
