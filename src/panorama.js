'use strict';
const $=k=>document.getElementById(k);
const items=JSON.parse($('locations').textContent);
const canvas=$('pan'),D=Math.PI/180;
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const n2=i=>String(1+i).padStart(2,'0'),norm=i=>(i%items.length+items.length)%items.length;
const limit=(n,a,b)=>Math.max(a,Math.min(b,n));
const index=key=>items.findIndex(d=>d.key===key);
const press=(k,x)=>$(k).setAttribute('aria-pressed',String(!!x));
function click(key,fn){$(key).addEventListener('click',fn)}
const vs=`#version 300 es
out vec2 screen;
void main(){
    float x=float((gl_VertexID<<1)&2);
    float y=float(gl_VertexID&2);
    screen=vec2(x,y)*2.-1.;
    gl_Position=vec4(screen,0.,1.);
}`;
const fs=`#version 300 es
precision highp float;
in vec2 screen;
uniform sampler2D equator;
uniform sampler2D previous;
uniform float blend;
uniform vec2 metric;
uniform vec3 front;
uniform vec3 rightDir;
uniform vec3 above;
out vec4 pixel;
const vec2 scaleUV=vec2(0.1591549431,-0.3183098862);
void main(){
    vec2 m=screen*metric;
    vec3 ray=normalize(front+rightDir*m.x+above*m.y);
    vec2 uv=vec2(atan(ray.x,ray.y),asin(clamp(ray.z,-1.,1.)))*scaleUV+vec2(.5);
    // Match derivatives on both sides of the longitudinal seam.
    vec2 dx=dFdx(uv),dy=dFdy(uv);
    dx.x-=round(dx.x);dy.x-=round(dy.x);
    vec3 rgb=textureGrad(equator,uv,dx,dy).rgb;
    if(blend<1.){
        vec3 old=textureGrad(previous,uv,dx,dy).rgb;
        rgb=mix(old,rgb,blend);
    }
    pixel=vec4(rgb,1.);
}`;
let gl,program,texture,uniforms={},chosen=-1,rendered=-1,session=0,loading=false,pins=false,preparing=0;
let state={h:0,v:0,fov:66},goal={...state};
let azVel=0,elVel=0,last=0,anim=0,play=false,markers=[],busy=false,clean=false;
let ground={index:index('hero'),pose:null};
const fingers=new Map();
const xy=p=>[(p[0]-27.1)/563+.5,.5-(p[1]-117)/(563*9/16)];
function init(){
    gl=canvas.getContext('webgl2',{depth:false,alpha:false,antialias:false,desynchronized:false,powerPreference:'low-power'});
    if(!gl)throw Error('WebGL 2 unavailable');
    const shader=(type,c)=>{
        let s=gl.createShader(type);gl.shaderSource(s,c);gl.compileShader(s);
        if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
        return s;
    };
    program=gl.createProgram();
    gl.attachShader(program,shader(gl.VERTEX_SHADER,vs));gl.attachShader(program,shader(gl.FRAGMENT_SHADER,fs));
    gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    for(let t of ['equator','metric','front','rightDir','above','blend','previous'])uniforms[t]=gl.getUniformLocation(program,t);
    gl.uniform1i(uniforms.equator,0);
    gl.uniform1f(uniforms.blend,1);gl.uniform1i(uniforms.previous,0);
    const e=gl.getExtension('EXT_texture_filter_anisotropic');
    if(e)uniforms.aniso=e;
    sync();
}
function sync(){
    if(!gl)return;
    const d=Math.min(Math.max(1.15,devicePixelRatio),2.15,4096/innerWidth,2720/innerHeight);
    canvas.width=Math.round(innerWidth*d);canvas.height=Math.round(innerHeight*d);
    gl.viewport(0,0,canvas.width,canvas.height);
    draw();
}
function alertText(s,timeout=0){
    clearTimeout(alertText.t);$('loading').hidden=!s;
    if(!s)return;
    $('loading').textContent=s;
    if(timeout>0)alertText.t=setTimeout(()=>$('loading').hidden=true,timeout);
}
function makeButton(el,label,handler){
    const btn=document.createElement('button');
    btn.title=btn.ariaLabel=label;btn.onclick=handler;$(el).append(btn);
    return btn;
}
function build(){
    for(const [i,s] of items.entries()){
        const name=n2(i)+'  '+s.title;const go=()=>load(i);
        const b=makeButton('film',name,go);
        b.innerHTML='<img draggable="false" alt="" src="'+s.light[0].thumb+'"><b>'+s.title+'</b>';
        const m=makeButton('maplist',name,go);
        m.innerHTML='<b>'+n2(i)+'</b>'+s.title;
        const p=makeButton('plan',name,go);
        let [x,y]=xy(s.p);p.textContent=String(i+1);
        p.style.left=(x*100)+'%';p.style.top=(y*100)+'%';p.dataset.i=String(i);
    }
}
function mark(i){
    ['film','maplist','plan'].forEach(k=>[...$(k).querySelectorAll('button')].forEach((b,j)=>{
        b.classList.toggle('active',i===j);
        if(i===j)b.setAttribute('aria-current','location');else b.removeAttribute('aria-current');
    }));
    $('film').children[i].scrollIntoView({block:'nearest',inline:'center',behavior:reduce?'instant':'smooth'});
    const a=items[i];
    const slug=a.key+(evening?'-dusk':'');
    if(location.hash!=='#'+slug)try{history.replaceState(null,'','#'+slug)}catch{}
    $('mood').textContent=(evening?'暮色':'日光')+' · 360° 环视';
    const verb=evening?'看日光':'看暮色';
    $('time').querySelector('use').setAttribute('href',evening?'#i-sun':'#i-eve');
    $('time').querySelector('span').textContent=verb;
    $('time').title=verb+' (T)';$('time').ariaLabel=verb;
    press('time',evening);
    const high=a.key==='skywalk';
    const action=high?'回到'+items[ground.index].title:'升至空中看校园';
    $('sky').title=action+' (A)';$('sky').ariaLabel=action;
    press('sky',high);
    [...$('film').children].forEach((b,j)=>{
        const img=b.children[0],source=items[j].light[+evening].thumb;if(img.src!==source)img.src=source
    });
    $('place').textContent=a.title;$('detail').textContent=a.detail;
    $('index').textContent=n2(i)+'  /  '+String(items.length).padStart(2,'0');
    $('origin').href=a.light[+evening].file;
    $('origin').firstChild.data=a.light[+evening].width===8192?'8K 全景图 ':'全景试片 ';
    $('model').href='HZ2_Binjiang.html#'+a.target+(evening?'-dusk':'');
    const [x,y]=xy(a.p);
    $('fan').style.left=(100*x)+'%';$('fan').style.top=(100*y)+'%';
    markers=[];$('pins').replaceChildren();
    for(let key of a.links){
        let j=index(key);if(j<0)continue;
        let b=makeButton('pins','转到'+items[j].title,()=>load(j));
        b.innerHTML='<svg><use href="#forward"/></svg>'+items[j].title;
        let [x,y,z]=items[j].p.map((v,k)=>v-a.p[k]);
        // Arrows indicate the bearing of the next viewpoint, not a physical walkway.
        if(a.p[2]<49)z=(key==='skywalk'?.48:-.115)*Math.hypot(x,y);
        if(key==='skywalk')b.title='升至空中视角 (A)';
        markers.push({b,x,y,z,label:items[j].title});
    }
}
function pose(){
    const it=items[chosen];
    if(!it)return;
    let fov=it.fov;
    if(innerWidth<innerHeight*.84)fov=Math.min(99,fov*1.32);
    goal={h:it.yaw,v:it.pitch,fov};state={...goal};
    azVel=elVel=0;
    draw();
}
function decodeBytes(s){
    if(Uint8Array.fromBase64)return Uint8Array.fromBase64(s);
    const t=atob(s),arr=new Uint8Array(t.length);
    for(let i=0;i<t.length;i++)arr[i]=t.charCodeAt(i);
    return arr;
}
// Only one optional local 8K tile is read per view. A 4K copy of every
// sphere stays embedded for tablets or when taking just this HTML file.
const waiting=new Map();
window.hz2Texture=(id,b64)=>waiting.get(id)?.(b64);
function detail(id){
    if(!/^(day|dusk)-[a-z]+$/.test(id))return Promise.resolve(null);
    return new Promise(resolve=>{
        const s=document.createElement('script');
        let timer;
        function finish(v){
            if(waiting.get(id)===finish)waiting.delete(id);
            s.remove();clearTimeout(timer);resolve(v);
        }
        waiting.get(id)?.(null);
        waiting.set(id,finish);s.onerror=()=>finish(null);
        s.src='detail/'+id+'.js';s.async=true;
        timer=setTimeout(()=>finish(null),6800);
        document.head.append(s);
    });
}
let evening=false,shownEvening=false,departing=null,bloom=0;
function endFade(){
    if(bloom)cancelAnimationFrame(bloom);bloom=0;
    gl.uniform1f(uniforms.blend,1);
    gl.uniform1i(uniforms.previous,0);
    if(departing){gl.deleteTexture(departing);departing=null}
    gl.activeTexture(gl.TEXTURE0);
}
function dissolve(old){
    departing=old;
    gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,old);gl.activeTexture(gl.TEXTURE0);
    gl.uniform1i(uniforms.previous,1);
    const start=performance.now();
    function step(now){
        if(gl.isContextLost())return;
        let u=limit((now-start)/810,0,1);
        gl.uniform1f(uniforms.blend,u*u*(3-2*u));
        if(u===1)endFade();else bloom=requestAnimationFrame(step);
        draw();
    }
    step(start);
}
async function readBitmap(frame,hd,cap){
    let src=hd?await detail(frame.id):null,w=src?frame.width:frame.small;
    const bytes=decodeBytes(src||$('eq-'+frame.id).textContent.trim());
    const target=Math.min(w,cap);
    let opt={imageOrientation:'none',colorSpaceConversion:'none'};
    if(target!==w)Object.assign(opt,{resizeWidth:target,resizeHeight:target/2,resizeQuality:'high'});
    return createImageBitmap(new Blob([bytes],{type:'image/webp'}),opt);
}
function upload(bitmap){
    const t=gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,t);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    if(uniforms.aniso)gl.texParameterf(gl.TEXTURE_2D,uniforms.aniso.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(uniforms.aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,bitmap);
    gl.generateMipmap(gl.TEXTURE_2D);
    bitmap.close();
    const error=gl.getError();
    if(error!==gl.NO_ERROR){
        gl.deleteTexture(t);gl.bindTexture(gl.TEXTURE_2D,texture);
        throw Error('纹理载入 '+error);
    }
    return t;
}
function changeHour(){
    if(chosen===-1||loading)return;
    evening=!evening;
    return load(chosen,true,true);
}
function skyLink(){
    if(chosen<0||loading)return;
    const high=index('skywalk');
    if(chosen!==high)load(high);
    else load(ground.index,false,false,ground.pose);
}
async function load(which,force=false,preserve=false,restore=null){
    const i=norm(which);
    map(false);spin(false);cleanView(false);fingers.clear();
    if(i===rendered&&!loading&&!force&&shownEvening===evening){pose();return}
    if(items[i].key==='skywalk'&&rendered>=0&&rendered!==i)ground={index:rendered,pose:{...state}};
    const id=++session;
    const a=items[i],frame=a.light[+evening],fallback=$('base');
    chosen=i;busy=loading=true;
    const cap=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),8192);
    const lite=(navigator.deviceMemory||8)<4||matchMedia('(pointer:coarse)').matches&&Math.min(innerWidth,innerHeight)<=900;
    const hd=!lite&&cap>=frame.width;
    if(rendered<0){fallback.style.backgroundImage='url('+frame.thumb+')';fallback.hidden=false}
    $('pins').hidden=true;
    alertText((preserve?(evening?'暮色':'日光')+' · ':'正在打开 ')+a.title);
    await new Promise(requestAnimationFrame);
    if(id!==session)return;
    try{
        endFade();
        let bitmap=await readBitmap(frame,hd,cap);
        if(id!==session){bitmap.close();return}
        const crossfade=preserve&&rendered===i&&texture&&!reduce&&!lite;
        let width=bitmap.width;
        let old=texture;
        if(!crossfade&&old){gl.deleteTexture(old);texture=old=null}
        try{texture=upload(bitmap)}
        catch(error){
            if(!hd)throw error;
            if(old)gl.deleteTexture(old);
            old=texture=null;
            bitmap=await readBitmap(frame,false,Math.min(4096,cap));
            if(id!==session){bitmap.close();return}
            width=bitmap.width;texture=upload(bitmap);
        }
        loading=false;rendered=i;shownEvening=evening;
        mark(i);
        if(restore){goal={...restore};state={...goal};azVel=elVel=0;draw()}
        else if(!preserve)pose();else{goal={...state};azVel=elVel=0;draw()}
        $('pins').hidden=!pins;fallback.hidden=true;
        if(crossfade&&old)dissolve(old);
        else if(!reduce)canvas.animate([{opacity:.64},{opacity:1}],{duration:290,easing:'ease-out'});
        alertText('');busy=false;
        canvas.dataset.scene=a.key;
        canvas.dataset.light=evening?'dusk':'day';
        canvas.dataset.width=String(width);
        canvas.dataset.ready='yes';
    }catch(e){
        if(id!==session)return;
        console.error(e);loading=busy=false;canvas.dataset.ready='error';
        alertText('载入失败。请使用新版 Edge 或 Chrome，或打开相邻的 panoramas 文件夹。');
        if(rendered>=0){chosen=rendered;evening=shownEvening}
    }
}
function saveView(){
    if(busy||!texture||rendered<0)return;
    spin(false);endFade();
    const w=canvas.width,h=canvas.height;
    // Capture the exact viewport aspect, without browser buttons, in one render pass.
    const scale=Math.min(3840,gl.getParameter(gl.MAX_RENDERBUFFER_SIZE))/Math.max(innerWidth,innerHeight);
    try{
        canvas.width=Math.round(innerWidth*scale);canvas.height=Math.round(innerHeight*scale);
        gl.viewport(0,0,canvas.width,canvas.height);draw();
        const name='杭州二中-'+items[rendered].title+(evening?'-暮色':'-日光')+'.png';
        canvas.toBlob(blob=>{
            if(!blob){alertText('当前设备无法导出画面',2100);return}
            let link=document.createElement('a');
            link.download=name;link.href=URL.createObjectURL(blob);link.click();
            setTimeout(()=>URL.revokeObjectURL(link.href),7000);
        },'image/png');
    }finally{
        canvas.width=w;canvas.height=h;
        gl.viewport(0,0,w,h);draw();
    }
}
function map(show){$('floor').hidden=!show;press('map',show);if(show){spin(false);alignMap()}}
function alignMap(){
    const q=$('plan'),w=q.clientWidth,h=q.clientHeight;
    if(!w||!h)return;
    const svg=$('leads'),centres=[];
    svg.replaceChildren();
    svg.setAttribute('viewBox','0 0 '+w+' '+h);
    const element=(tag,attrs)=>{
        let node=document.createElementNS('http://www.w3.org/2000/svg',tag);
        for(let k in attrs)node.setAttribute(k,attrs[k]);
        svg.append(node);
    };
    // Keep the active pin true to the view and offset only overlapping neighbours.
    const buttons=Array.from(q.querySelectorAll('button'));
    buttons.sort((a,b)=>Number(+b.dataset.i===chosen)-Number(+a.dataset.i===chosen));
    for(let btn of buttons){
        const i=+btn.dataset.i,item=items[i];
        btn.hidden=false;
        const [x,y]=xy(item.p),px=x*w,py=y*h;
        let radius=btn.offsetWidth*.5, u=px, v=py;
        if(i!==chosen){
            let score=Infinity;
            for(let j=0;j<=720;j++){
                let a=j*2.399963, d=1.36*Math.sqrt(j);
                let sx=px+d*Math.cos(a),sy=py+d*Math.sin(a);
                if(sx<radius+1||sy<radius+1||sx>w-radius-1||sy>h-radius-1)continue;
                if(centres.some(([ax,ay,r])=>Math.hypot(sx-ax,sy-ay)<r+radius+2.4))continue;
                let penalty=d;
                // Avoid moving over other survey points when possible.
                for(const b of buttons){
                    const item2=items[+b.dataset.i];
                    if(b===btn)continue;
                    const [bx,by]=xy(item2.p);
                    penalty+=Math.max(0,radius*1.36-Math.hypot(bx*w-sx,by*h-sy))*.75;
                }
                if(penalty<score){score=penalty;u=sx;v=sy}
                if(d>score+.01)break;
            }
        }
        centres.push([u,v,radius+(i===chosen?1.6:0)]);
        btn.style.left=u+'px';btn.style.top=v+'px';
        if(Math.hypot(u-px,v-py)>radius*.91){
            for(let [stroke,sw]of [['#213744',3],['#fff',1.2]]){
                element('line',{x1:px,y1:py,x2:u,y2:v,stroke,'stroke-width':sw});
            }
            element('circle',{cx:px,cy:py,r:2.24,fill:'#fff',stroke:'#213744','stroke-width':'1'});
        }
    }
}
function project(f,r,u,m){
    let taken=[];
    const order=markers.map(t=>({t,d:t.x*f[0]+t.y*f[1]+t.z*f[2]}));
    for(const {t,d}of order){
        t.b.hidden=true;
        if(d<1)continue;
        let x=.5*innerWidth+(r[0]*t.x+r[1]*t.y)*m/d;
        let y=.5*innerHeight-(u[0]*t.x+u[1]*t.y+u[2]*t.z)*m/d;
        if(x<73||x>innerWidth-98||y<111||y>innerHeight-173)continue;
        if(taken.some(([a,b])=>Math.abs(x-a)<122&&Math.abs(y-b)<47))continue;
        t.b.hidden=false;
        t.b.style.transform='translate('+Math.round(x)+'px,'+Math.round(y)+'px) translate(-50%,-50%)';
        taken.push([x,y]);
    }
}
function draw(){
    if(!gl||!texture||loading||gl.isContextLost())return;
    const h=state.h*D,v=state.v*D,ch=Math.cos(h),sh=Math.sin(h),cv=Math.cos(v),sv=Math.sin(v);
    const f=[sh*cv,ch*cv,sv],right=[ch,-sh,0],up=[-sh*sv,-ch*sv,cv];
    const scale=Math.tan(state.fov*.5*D);
    gl.uniform2f(uniforms.metric,innerWidth/innerHeight*scale,scale);
    gl.uniform3fv(uniforms.front,f);gl.uniform3fv(uniforms.rightDir,right);gl.uniform3fv(uniforms.above,up);
    gl.drawArrays(gl.TRIANGLES,0,3);
    $('north').style.transform='rotate('+(-state.h)+'deg)';
    $('fan').style.transform='translate(-50%,-50%) rotate('+state.h+'deg)';
    if(pins)project(f,right,up,innerHeight/(2*scale));
}
function request(){if(!anim)anim=requestAnimationFrame(tick)}
function tick(time){
    anim=0;const dt=Math.max(.001,Math.min(.064,(time-last)/1000));last=time;
    if(loading||rendered<0)return;
    if(!fingers.size&&!reduce){
        goal.h+=azVel*dt;goal.v+=elVel*dt;
        const r=Math.exp(-dt*6.87);azVel*=r;elVel*=r;
    }
    if(play)goal.h+=dt*5.1;
    goal.v=limit(goal.v,-89.8,89.8);goal.fov=limit(goal.fov,25,102);
    const factor=reduce?1:1-Math.exp(-dt*(fingers.size?46:18));
    let drift=0;
    for(const k of ['h','v','fov']){drift+=Math.abs(goal[k]-state[k]);state[k]+=(goal[k]-state[k])*factor}
    if(!play&&!fingers.size&&drift<.005&&Math.abs(azVel)+Math.abs(elVel)<.03){azVel=elVel=0;state={...goal};draw();return}
    draw();
    if(play||drift>.005||Math.abs(azVel)+Math.abs(elVel)>.026)request();
}
function spin(yes){
    play=!!yes;press('orbit',play);azVel=elVel=0;
    if(play)request();
}
function zoom(step){spin(false);goal.fov=limit(goal.fov*step,25,102);request()}
function cleanView(flag){clean=flag;document.body.classList.toggle('clean',clean);map(false)}
function bind(){
    canvas.addEventListener('pointerdown',e=>{
        if(busy)return;
        if(!$('floor').hidden){map(false);return}
        e.preventDefault();canvas.setPointerCapture(e.pointerId);spin(false);
        fingers.set(e.pointerId,{x:e.clientX,y:e.clientY,t:e.timeStamp});
    });
    canvas.addEventListener('pointermove',e=>{
        const p=fingers.get(e.pointerId);if(!p||busy)return;
        if(fingers.size===1){
            const dx=e.clientX-p.x,dy=e.clientY-p.y;
            const k=state.fov/innerHeight;
            const h=-dx*k/Math.max(.68,Math.cos(state.v*D)),v=dy*k;
            goal.h+=h;goal.v+=v;
            const dt=Math.max(8,e.timeStamp-p.t)/1000;
            azVel=limit(.55*azVel+.45*h/dt,-125,125);elVel=limit(.55*elVel+.45*v/dt,-82,82);
        }else{
            const q=Array.from(fingers.values()).find(o=>o!==p);
            goal.fov*=Math.hypot(p.x-q.x,p.y-q.y)/Math.max(3,Math.hypot(e.clientX-q.x,e.clientY-q.y));
            azVel=elVel=0;
        }
        goal.v=limit(goal.v,-89.8,89.8);goal.fov=limit(goal.fov,25,102);
        Object.assign(p,{x:e.clientX,y:e.clientY,t:e.timeStamp});request();
    });
    function release(e){
        const p=fingers.get(e.pointerId);
        if(p&&e.timeStamp-p.t>89)azVel=elVel=0;
        fingers.delete(e.pointerId);request();
    }
    for(const k of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(k,release);
    canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(limit(e.deltaY,-320,320)*.00112))},{passive:false});
    canvas.addEventListener('dblclick',()=>cleanView(!clean));
    canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();alertText('正在恢复画面')});
    canvas.addEventListener('webglcontextrestored',()=>{texture=null;init();load(chosen,true)});
    click('time',changeHour);click('capture',saveView);
    click('hide',()=>cleanView(true));click('back',()=>cleanView(false));
    click('prev',()=>load(chosen-1));click('next',()=>load(chosen+1));
    click('map',()=>map($('floor').hidden));click('close',()=>map(false));
    click('plus',()=>zoom(.795));click('minus',()=>zoom(1.259));
    click('compass',()=>{spin(false);goal.h=Math.round(goal.h/360)*360;request()});
    click('reset',()=>{spin(false);pose()});click('orbit',()=>spin(!play));
    click('waypoints',()=>{pins=!pins;press('waypoints',pins);$('pins').hidden=!pins;map(false);draw()});
    click('full',async()=>{
        try{if(!document.fullscreenElement)await document.documentElement.requestFullscreen();else await document.exitFullscreen()}
        catch{alertText('可尝试浏览器全屏快捷键 F11',2100)}
    });
    click('sky',skyLink);
    addEventListener('keydown',e=>{
        if(e.metaKey||e.ctrlKey||e.altKey)return;
        const k=e.key.toLowerCase();
        if(k==='escape'){cleanView(false);spin(false);return}
        if(k==='h')cleanView(!clean);if(k==='m')map($('floor').hidden);
        if(k==='a'&&!e.repeat)skyLink();
        if(k==='r'){spin(false);pose()}
        if(k==='t')changeHour();if(k==='s')saveView();
        if(k===']')load(chosen+1);if(k==='[')load(chosen-1);
        if(k>='1'&&k<='9'&&k.length===1)load(+k-1);
        if(k==='='||k==='+')zoom(.795);
        if(k==='-')zoom(1.259);
        if(k.startsWith('arrow')){
            e.preventDefault();spin(false);
            if(k==='arrowleft')goal.h-=12;if(k==='arrowright')goal.h+=12;
            if(k==='arrowup')goal.v+=9;if(k==='arrowdown')goal.v-=9;
            request();
        }
    });
    addEventListener('resize',()=>{sync();if(!$('floor').hidden)alignMap()});
    addEventListener('hashchange',()=>navigate());
    document.addEventListener('visibilitychange',()=>{if(document.hidden)spin(false)});
}
function navigate(){
    const before=evening;
    const slug=location.hash.slice(1).replace(/^gilt$/,'hero-dusk');
    evening=slug.endsWith('-dusk');
    const i=Math.max(0,index(slug.replace(/-dusk$/,'')));
    return load(i,evening!==before,i===rendered&&evening!==before);
}
try{
    build();init();bind();navigate();
}catch(e){
    console.error(e);
    $('base').style.backgroundImage='url('+items[0].light[0].thumb+')';canvas.hidden=true;
    $('origin').href=items[0].light[0].file;
    canvas.dataset.ready='error';
    alertText('全景漫游需要 WebGL 2。请改用 Edge 或 Chrome，或打开旁边 panoramas 文件夹中的全景图。');
}
