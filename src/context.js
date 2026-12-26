// Optional streets, skyline, wooded hills and sky for the walking and orbit views.
// Converts only the off-site portion of the same geometry as the master.
import * as T from 'three';
import {glow} from './daylight.js';

export async function gunzip(id){
  const el=document.getElementById(id);
  let b64=el.textContent.trim();el.remove();
  const data=Uint8Array.fromBase64?Uint8Array.fromBase64(b64):Uint8Array.from(atob(b64),c=>c.charCodeAt(0));
  b64='';
  return await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
function streets(buffer,uniforms){
  const b=new Uint8Array(buffer);
  const head=new DataView(buffer).getUint32(0,true);
  const [meta,trees]=JSON.parse(new TextDecoder().decode(b.subarray(4,4+head)));
  let cursor=4+head;
  const palette=meta.palette.map(([n,v])=>{
    const flag=n.match(/^(cityglass|citywin|glass3)$/)?1:n.match(/^(blueWall|blueLite)$/)?2:
      n==='river'?3:n.match(/^(hill|plains)$/)?4:n==='light'?5:n.match(/^(city|city2|city3|cityDark|citylite)$/)?6:n.match(/^(cityroad|road)$/)?7:n.match(/^(steps|concrete|paving|path|stonePath)$/)?8:0;
    return [parseInt(v.slice(0,2),16),parseInt(v.slice(2,4),16),parseInt(v.slice(4,6),16),flag];
  });
  function decode(n){
    let a=new Int32Array(n),sum=0;
    for(let i=0;i<n;i++){
      sum+=b[cursor+i]|(b[cursor+n+i]<<8)|(b[cursor+2*n+i]<<16)|(b[cursor+3*n+i]<<24);
      a[i]=sum;
    }
    cursor+=4*n;return a;
  }
  const shader=new T.ShaderMaterial({
    side:T.DoubleSide,lights:true,uniforms:{...T.UniformsUtils.clone(T.UniformsLib.lights),...uniforms},
    vertexShader:`
    #include <common>
    #include <shadowmap_pars_vertex>
    uniform vec3 solar;
    attribute vec4 aTint;
    varying vec4 tint;
    varying vec3 site;
    void main(){
      vec4 worldPosition=modelMatrix*vec4(position,1.);
      vec3 transformedNormal=normalMatrix*(dot(normal,solar)<0.?-normal:normal);
      #include <shadowmap_vertex>
      site=position;
      tint=vec4(aTint.rgb,aTint.a*255.);
      gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
    }`,
    fragmentShader:`
    varying vec3 site;
    varying vec4 tint;
    #include <common>
    #include <packing>
    #include <shadowmap_pars_fragment>
    uniform vec3 solar,ambient,key,haze;
    uniform float night;
    float cell(vec2 q){
        vec3 p=fract(vec3(q.xyx)*vec3(.1031,.1030,.0973));
        p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
    }
    float directSun(){
      #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS>0
      DirectionalLightShadow sh=directionalLightShadows[0];
      vec4 uvw=vDirectionalShadowCoord[0];
      vec2 dist=abs(uvw.xy/uvw.w-.5);
      float mask=1.-smoothstep(.428,.499,max(dist.x,dist.y));
      if(mask<=0.) return 1.;
      float vis=getShadow(directionalShadowMap[0],sh.shadowMapSize,sh.shadowIntensity,sh.shadowBias,sh.shadowRadius,uvw);
      return mix(1.,vis,mask);
      #else
      return 1.;
      #endif
    }
    void main(){
      vec3 p=site;
      vec3 n=normalize(cross(dFdx(p),dFdy(p)));
      vec3 tint0=mix(tint.rgb/12.92,pow(max(vec3(0.),(tint.rgb+.055)/1.055),vec3(2.4)),step(.04045,tint.rgb));
      float tag=floor(tint.w+.5);
      float dist=length(p-cameraPosition);
      float edge=1.-smoothstep(220.,995.,dist);
      vec3 base=tint0;
      vec3 ambient0=ambient*(.57+.33*n.y)*mix(.62,1.,smoothstep(.0,8.,p.y+.6));
      float ndl=max(dot(solar,n),0.);
      vec3 illum=vec3(0.);
      if((tag==1.||tag==2.||tag==6.)&&abs(n.y)<.44) {
        // Divide distant massing into window bays with façade mullions.
        float tangent=dot(p.xz,normalize(vec2(-n.z,n.x)));
        vec2 unit=vec2(tangent/(tag==2.?1.38:2.26),p.y/(tag==2.?3.71:3.27));
        vec2 q=fract(unit);
        float side=abs(n.x)*.78+abs(n.z)*.48;
        float light=cell(floor(unit)+floor(n.xz*55.0));
        float g=step(.082,q.x)*step(q.x,.92)*step(.24,q.y)*step(q.y,.925);
        if(tag!=6.){
          float thick=step(.026,q.x)*step(.054,q.y);
          base=mix(vec3(.25,.29,.33),base*(.86+light*.36),mix(1.,thick,edge));
          base+=vec3(.017,.027,.038)*(.3+side)*smoothstep(6.,91.,p.y);
          g=thick;
        }else if(p.y>2.1){
          base*=1.-g*.36*edge;
        }else g=0.;
        illum=night*g*step(.755,light)*vec3(1.73,1.19,.63)*(.2+edge*.68);
      }
      if(tag==4.){
         float pat=cell(floor(p.xz*.076));
         base*=.74+.36*pat;
      }
      if(tag==3.)base*=vec3(.89,1.13,1.29);
      if(tag==5.)illum+=vec3(2.,1.63,.98)*night;
      if(tag==7.||tag==8.){
        // Coarse aggregate and filtered stone joints in the footways.
        vec2 q=p.xz;
        float a=cell(floor(q*13.71))-.5;
        float b=cell(floor(q*2.14))-.5;
        float sf=max(fwidth(q.x),fwidth(q.y));
        base*=.93+.147*a*(1.-smoothstep(.013,.18,sf))+.075*b*(1.-smoothstep(.13,.71,sf));
        if(tag==8.&&n.y>.63){
          vec2 f=abs(fract(q*vec2(1.25,2.5)+.5)-.5)*vec2(.8,.4);
          base*=.84+.16*smoothstep(0.,.006+sf*.42,min(f.x,f.y))+.16*smoothstep(.018,.14,sf);
        }
      }
      float vis=directSun();
      vec3 energy=base*(ambient0*(.76+.24*vis)+key*ndl*vis)+illum;
      float f=1.-exp(-max(0.,dist-125.)*.000386);
      gl_FragColor=vec4(mix(energy,haze,f),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`
  });
  let group=new T.Group();group.name='城市与江山';
  const levels=[15,16,17].map(n=>{
    const size=meta.parts.filter(o=>o.group===n).reduce((a,c)=>a+c.f,0);
    return {pos:new Float32Array(size*9),rgba:new Uint8Array(size*12),idx:0}
  });
  for(const c of meta.parts){
    const {n,f,scale}=c,xyz=decode(n*3),tri=decode(f*3);
    const a=levels[c.group-15];
    for(let t=0;t<f;t++){
      const rgba=palette[b[cursor++]];
      for(let k=t*3;k<t*3+3;k++){
        const i=tri[k],j=a.idx++;
        for(let z=0;z<3;z++)a.pos[j*3+z]=xyz[i+z*n]*scale;
        a.rgba.set(rgba,j*4);
      }
    }
  }
  if(cursor!==b.length)throw Error('Invalid off-campus mesh');
  levels.forEach((a,i)=>{
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.BufferAttribute(a.pos,3));
    geo.setAttribute('aTint',new T.BufferAttribute(a.rgba,4,true));
    geo.computeVertexNormals();geo.computeBoundingSphere();
    const layer=new T.Mesh(geo,shader);
    layer.name=['街路','街坊','江山'][i];layer.castShadow=i<2;
    layer.renderOrder=1;layer.receiveShadow=true;
    group.add(layer);
  });
  return {group,trees};
}
function avenue(trees,stock){
  // Reuse the actual crown, branch and twig meshes along the streets nearest the campus.
  // Each clone shares all buffers and textures, only the transforms and tint are new.
  const selected=new Map(),edge=matchMedia('(max-width:760px)').matches?30:56;
  const originals=new Map();
  for(const z of stock)if(z.userData.zone===13){
    const type=(z.userData.name||z.name).match(/(cam[012]|conifer|hedge|platanus)$/);
    if(type){
      const list=[];
      z.traverse(o=>{if(o.isInstancedMesh)list.push(o)});
      if(list.length)originals.set(type[0],list);
    }
  }
  const remainder=[];
  for(const t of trees){
    const [x,y,z,h,w,r,k,seed]=t;
    const d=Math.hypot(Math.max(0,x-260,-131-x),Math.max(0,z,-225-z));
    const kind=k===0?'hedge':k===1?'conifer':k===3?['cam0','cam1','cam2','platanus'][seed%4]:null;
    if(d<edge&&kind&&originals.has(kind)){
      if(!selected.has(kind))selected.set(kind,[]);
      selected.get(kind).push(t);
    }else remainder.push(t);
  }
  const batches=new T.Group();
  const matrix=new T.Matrix4(),p=new T.Vector3(),q=new T.Quaternion(),u=new T.Vector3(),up=new T.Vector3(0,1,0),tint=new T.Color();
  for(const [kind,list] of selected){
    for(const base of originals.get(kind)){
      const model=new T.InstancedMesh(base.geometry,base.material,list.length);
      list.forEach(([x,y,z,h,w,r,k,seed],i)=>{
        matrix.compose(p.set(x,y,z),q.setFromAxisAngle(up,r),u.set(w,h,w*.947));
        model.setMatrixAt(i,matrix);
        const shade=.842+.198*((seed*173%101)/100);
        model.setColorAt(i,tint.setRGB(shade,shade*.99,shade*.982));
      });
      model.castShadow=true;model.receiveShadow=true;model.computeBoundingSphere();batches.add(model);
    }
  }
  document.getElementById('world').dataset.avenue=String(trees.length-remainder.length);
  trees=remainder;
  const dummy=new T.Object3D(),groves=new T.Group();
  const mat=new T.MeshStandardMaterial({roughness:.95});
  const geo=new T.IcosahedronGeometry(1,0);
  const a=geo.getAttribute('position'),n=geo.getAttribute('normal');
  const cl=new T.Color(),colors=[];
  for(let i=0;i<a.count;i++){
    const x=a.getX(i),y=a.getY(i),z=a.getZ(i);
    n.setXYZ(i,x,y,z);
    const gain=.79+.315*y;cl.setRGB(gain,gain*1.018,gain*.97);colors.push(cl.r,cl.g,cl.b);
  }
  geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  mat.vertexColors=true;
  const con=new T.CylinderGeometry(.7,1.,1.,5,1);
  const count=trees.reduce((s,[x,y,z,h,w,r,k])=>s+(k===1?3:k===2?1:k===3?5:1),0);
  const canopy=new T.InstancedMesh(geo,mat,count),trunk=new T.InstancedMesh(con,new T.MeshStandardMaterial({roughness:1}),trees.length);
  const c=new T.Color();
  let i=0,j=0;
  for(const [x,y,z,h,w,r,k,seed] of trees){
    let n=seed,rand=()=>{n=(n*1664525+1013904223)>>>0;return n/4294967296};
    const tone=rand()*.62+.78;
    const co=k===1?0x425539:k===0?0x617832:k===2?0x4f653a:[0x526b36,0x637431,0x657c3a,0x506537][seed%4];
    if(k>0&&k!==2){
      dummy.position.set(x,y+.278*h,z);
      dummy.scale.set(w*.021,h*.59,w*.021);
      dummy.rotation.set(0,r,0);dummy.updateMatrix();
      trunk.setMatrixAt(i,dummy.matrix);trunk.setColorAt(i++,c.set(0x635442).multiplyScalar(tone));
    }
    const part=(a,b,d,rx,ry,rz,l)=>{
      dummy.position.set(x+a*w,y+b*h,z+d*w);
      dummy.scale.set(w*rx,h*ry,w*rz);
      dummy.rotation.set(0,r+rand()*.59,rand()*.175-.09);dummy.updateMatrix();
      canopy.setMatrixAt(j,dummy.matrix);
      canopy.setColorAt(j++,c.set(co).multiplyScalar(tone*l));
    };
    if(k===1){
      for(let m=0;m<3;m++)part(.01,.36+.207*m,.0,.384-m*.083,.285,.364-m*.078,1.+.13*m);
    }else if(k===2)part(0,.482,0,.637,.637,.574,1.);
    else if(k===3){
      for(let m=0;m<4;m++){
        const a=m*1.57+r;
        part(.207*Math.cos(a),.573+rand()*.087,.201*Math.sin(a),.302,.304,.307,.89+rand()*.22);
      }
      part(0,.726,0,.37,.309,.362,1.244);
    }else part(0,.5,0,.54,.67,.25,1.);
  }
  trunk.count=i;canopy.count=j;
  for(const model of [trunk,canopy]){
    model.castShadow=true;model.receiveShadow=true;model.computeBoundingSphere();groves.add(model);
  }
  groves.add(batches);
  return groves;
}
function hemisphere(textures,values){
  const uniforms={...values,clearSky:{value:textures[0]},amberSky:{value:textures[1]},lastSky:{value:textures[2]},blueSky:{value:textures[3]}};
  const sky=new T.ShaderMaterial({
    side:T.BackSide,depthWrite:false,toneMapped:false,
    uniforms,
    vertexShader:`
      varying vec3 ray;
      void main(){
        ray=position;
        vec4 q=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);
        gl_Position=q.xyww;
      }`,
    fragmentShader:`
      varying vec3 ray;
      uniform vec3 solar;
      uniform sampler2D clearSky,amberSky,lastSky,blueSky,filmSky;
      uniform vec3 filmControl;
      uniform vec3 horizon;
      void main(){
        vec3 v=normalize(ray);
        float h=asin(clamp(v.y,-1.,1.));
        float a=asin(clamp(solar.y,-1.,1.));
        float d=atan(v.x,-v.z)-atan(solar.x,-solar.z);
        float u=.598+d*.15915494;
        float y=max(.003,h*.63661977);
        vec3 day=texture2D(clearSky,vec2(u,clamp(y,.005,1.))).rgb;
        vec3 gold=texture2D(amberSky,vec2(u,y)).rgb;
        vec3 dusk=texture2D(lastSky,vec2(u,y)).rgb*vec3(1.13,.795,.59);
        vec3 night=texture2D(blueSky,vec2(u,y)).rgb;
        night*=mix(vec3(.033,.076,.156),vec3(.811,.723,.85),smoothstep(-.143,.014,a));
        float fade=smoothstep(.243,.787,a);
        vec3 sky=mix(mix(night,dusk,smoothstep(-.059,.086,a)),mix(gold,day,fade),smoothstep(.057,.334,a));
        float s=max(0.,dot(v,solar));
        vec3 shine=vec3(1.,.843,.603)*smoothstep(-.01,.035,a)*(pow(s,290.)*.207+smoothstep(.999922,.999977,s)*1.37);
        sky=mix(horizon,sky,smoothstep(-.073,.164,h));
        if(filmControl.x>.5){
          float col=.5+atan(v.x,-v.z)*.159154943+filmControl.y;
          vec3 recorded=texture2D(filmSky,vec2(col,y)).rgb*filmControl.z;
          sky=mix(horizon,recorded,smoothstep(-.123,.006,h));
          shine=vec3(0.);
        }
        sky=mix(sky,vec3(.129,.168,.143),.55*smoothstep(.0,.23,-h));
        gl_FragColor=vec4(sky+shine,1.);
        #include <colorspace_fragment>
      }`
  });
  const sphere=new T.Mesh(new T.SphereGeometry(1.,44,22),sky);
  sphere.frustumCulled=false;sphere.renderOrder=-4;
  return sphere;
}
export async function contextScene(scene,sun,sky,src,stock){
  const loader=new T.TextureLoader();
  const [data,hemi]=await Promise.all([gunzip('cityBinary'),Promise.all(src.map(async s=>{
    const tex=await loader.loadAsync(s);tex.colorSpace=T.SRGBColorSpace;tex.wrapS=T.RepeatWrapping;
    return tex;
  }))]);
  const uniforms={solar:{value:new T.Vector3()},key:{value:new T.Color()},ambient:{value:new T.Color()},night:glow,haze:{value:new T.Color()},horizon:{value:new T.Color()}};
  uniforms.filmSky={value:hemi[0]};
  uniforms.filmControl={value:new T.Vector3(0,0,1)};
  const {group,trees}=streets(data,uniforms);
  const greenery=avenue(trees,stock);
  group.add(greenery,hemisphere(hemi,uniforms));group.visible=false;
  scene.add(group);
  const tint=new T.Color();
  return {
    get enabled(){return group.visible},
    photo(texture=null,turn=0,gain=1){
      uniforms.filmSky.value=texture||hemi[0];
      uniforms.filmControl.value.set(texture?1:0,turn,gain);
    },
    show(flag,leaves){
      group.visible=flag;greenery.visible=leaves;
    },
    sync(){
      if(!group.visible)return;
      const u=uniforms;
      u.solar.value.copy(sun.position).sub(sun.target.position).normalize();
      u.key.value.copy(sun.color).multiplyScalar(sun.intensity*.268);
      u.ambient.value.copy(sky.color).multiplyScalar(sky.intensity*.493);
      const night=glow.value;
      const h=u.solar.value.y;
      u.horizon.value.set(0xcedbeb).lerp(tint.set(0xffdfbb),T.MathUtils.clamp((.728-h)*2.25,0,1)).lerp(tint.set(0x39557e),T.MathUtils.clamp((.12-h)*5,0,1));
      u.haze.value.copy(u.horizon.value).multiplyScalar(.92-night*.132);
    }
  };
}
