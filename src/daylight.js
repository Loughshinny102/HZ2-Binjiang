import {dropSupport} from './glints.js';
// Binjiang sun directions in east, north, up. Civil time in Hangzhou (UTC+8).
// NOAA Solar Calculation Details, fractional-year approximation, no refraction.
import * as T from 'three';
import {waterMaterial,pavementMaterial} from './mirror.js';
const deg=Math.PI/180;
const {sin,cos,asin,atan2,min,max}=Math;
const clamp=x=>max(0,min(1,x));
const smooth=(a,b,q)=>{const x=clamp((q-a)/(b-a));return x*x*(3-2*x)};
export function position(date,minutes){
  const [yr,m,d]=date.split('-').map(Number);
  const t=Date.UTC(yr,0,1),next=Date.UTC(yr+1,0,1);
  const gamma=2*Math.PI*(Date.UTC(yr,m-1,d)-t+(minutes-720)*60000)/(next-t);
  const eq=229.18*(.000075+.001868*cos(gamma)-.032077*sin(gamma)-.014615*cos(2*gamma)-.040849*sin(2*gamma));
  const decl=.006918-.399912*cos(gamma)+.070257*sin(gamma)-.006758*cos(2*gamma)+.000907*sin(2*gamma)-.002697*cos(3*gamma)+.00148*sin(3*gamma);
  const phase=deg*30.1786,angle=deg*((minutes+eq+4*120.1332-60*8)*.25-180);
  const x=-cos(decl)*sin(angle);
  const y=sin(decl)*cos(phase)-cos(decl)*cos(angle)*sin(phase);
  const z=sin(decl)*sin(phase)+cos(decl)*cos(angle)*cos(phase);
  return {e:x,n:y,u:z,az:(atan2(x,y)/deg+360)%360,alt:asin(z)/deg};
}
export function lightStyle({alt,az}){
  const high=smooth(1,41,alt);
  const lit=smooth(-.74,13,alt);
  const night=1-smooth(-9,3,alt);
  const evening=1-smooth(2,15,alt);
  const tint=(a,b,c)=>new T.Color(a).lerp(new T.Color(b),high).lerp(new T.Color(c),night);
  return {sunColor:tint(0xffa660,0xfff1d9,0xb1cffc),
    sunIntensity:lit*(3.26+.38*high), skyColor:tint(0xdfe8ff,0xeaf6ff,0x8dacea),
    earthColor:tint(0xb88f7a,0xb1a99d,0x7184a9),
    skyIntensity:1.28+.118*high-.33*night, envPower:.48+.12*high-.305*night,
    gradient:[tint(0xffedcf,0xf5f7f7,0x677b9e),tint(0xf2e2d6,0xe3edf1,0x314969),tint(0xe8c7ad,0xc9dce3,0x192d47)],
    glow:Math.max(night,evening*.78), dusk:alt<13, sunBelow:alt<-.7};
}
export const glow={value:0};
export async function reflectionProbes(images){
  const loader=new T.TextureLoader();
  return await Promise.all(images.map(async s=>{
    const tex=await loader.loadAsync(s);
    tex.colorSpace=T.SRGBColorSpace;
    tex.mapping=T.EquirectangularReflectionMapping;
    return tex;
  }));
}
// Equirectangular probes baked at the crown of the fountain and the polished
// drops. Position guards isolate them from ordinary alloy rails in the GLB.
const metalMaps=[];
export async function prepareMetals(urls){
    const loader=new T.TextureLoader();
    const textures=await Promise.all(urls.map(url=>loader.loadAsync(url)));
    document.getElementById('world').dataset.metalMaps=String(textures.length);
    for(const tex of textures){
        tex.wrapS=T.RepeatWrapping;tex.wrapT=T.ClampToEdgeWrapping;
        tex.colorSpace=T.SRGBColorSpace;
        tex.anisotropy=4;tex.needsUpdate=true;
        metalMaps.push(tex);
    }
}
function polishedSurface(shader,key){
    const stone=key==='chrome',i=stone?0:2;
    shader.uniforms.morningMetal={value:metalMaps[i]};
    shader.uniforms.eveningMetal={value:metalMaps[i+1]};
    const sig='uniform sampler2D morningMetal;uniform sampler2D eveningMetal;\n';
    const where=stone?'distance(vSite.xz,vec2(7.39,-35.56))<3.0&&vSite.y>.56':
        'distance(vSite.xz,vec2(-62.13,-77.05))<3.56&&vSite.y<4.71';
    // Three's view space normal already handles back faces. The longitude
    // centre is geographic north (-Z) and v=1 in the texture is the zenith.
    const code=`
    if(${where}){
      vec3 n=normal;
      vec3 viewIncidence=-normalize(vViewPosition);
      vec3 dir=inverseTransformDirection(reflect(viewIncidence,n),viewMatrix);
      float loss=1.;
      ${stone?'':'dir=hzDropReflection(vSite,dir,loss);'}
      vec2 uvM=vec2(atan(dir.x,-dir.z)*.159154943092,asin(clamp(dir.y,-1.,1.))*.31830988618)+.5;
      vec2 dx=dFdx(uvM),dy=dFdy(uvM);
      dx.x-=round(dx.x);dy.x-=round(dy.x);
      float gloss=${stone?'2.54':'1.057'};
      vec3 daylight=textureGrad(morningMetal,uvM,dx*gloss,dy*gloss).rgb;
      vec3 late=textureGrad(eveningMetal,uvM,dx*gloss,dy*gloss).rgb;
      float grazingF=pow(1.-clamp(-dot(viewIncidence,n),0.,1.),3.);
      vec3 probe=mix(daylight,late,smoothstep(0.,.97,nightWeight))*loss;
      vec3 hdrLocal=${stone?'hzProbeGain*':''}probe*(.933+.74*probe)*(${stone?'1.036':'1.25'}+grazingF*.296);
      vec3 direct=reflectedLight.directSpecular;
      outgoingLight=mix(outgoingLight,hdrLocal+direct*.7,${stone?'.824':'.909'});
    }
    `;
    const ins='#include <opaque_fragment>';
    shader.fragmentShader=sig+(stone?'':dropSupport)+shader.fragmentShader.replace(ins,code+ins);
}
const sheen=[];
const installed=new Set();
const lightGrid={value:null};
const falloff=`
  uniform sampler2D lightGrid;
  vec3 level(vec2 uv,float layer){
    return texture2D(lightGrid,(clamp(uv,vec2(.001,.0017),vec2(.999,.9983))+
           vec2(mod(layer,4.),floor(layer*.25)))/vec2(4.,6.)).rgb;
  }
  vec3 fromLights(vec3 p){
    vec2 grid=(vec2(p.x,-p.z)+vec2(144.,5.))/vec2(384.,240.);
    float layer=clamp(sqrt(max(p.y,.0))*4.-.5,0.,22.99);
    vec3 q=mix(level(grid,floor(layer)),level(grid,floor(layer)+1.),fract(layer));
    return 2.5*q*q/(vec3(1.025)-q*q);
  }
`;
export async function prepareVolume(scene,url,fixtures){
  const t=await new T.TextureLoader().loadAsync(url);
  t.flipY=false;t.colorSpace=T.NoColorSpace;
  t.generateMipmaps=false;t.minFilter=t.magFilter=T.LinearFilter;t.needsUpdate=true;
  lightGrid.value=t;
  const geo=new T.BufferGeometry(),xyz=[],tint=[],sizes=[];
  for(const [x,y,z,r,g,b,w] of fixtures){
    xyz.push(x,z-.076,-y);
    tint.push(r,g,b);sizes.push(Math.min(1.4,.17+.078*Math.sqrt(w)));
  }
  geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(tint,3));
  geo.setAttribute('intensity',new T.Float32BufferAttribute(sizes,1));
  const mat=new T.ShaderMaterial({
    uniforms:{nightWeight:glow},transparent:true,depthWrite:false,
    blending:T.AdditiveBlending,toneMapped:false,
    vertexShader:`attribute float intensity;attribute vec3 color;
      varying vec4 vLamp;uniform float nightWeight;
      void main(){
        vec4 mv=modelViewMatrix*vec4(position,1.);
        gl_Position=projectionMatrix*mv;
        float d=-mv.z;
        gl_PointSize=clamp((2490.*intensity)/(d+1.),5.,146.);
        vLamp=vec4(color,intensity*nightWeight*smoothstep(0.4,3.,d));
      }`,
    fragmentShader:`varying vec4 vLamp;
      void main(){
        vec2 p=gl_PointCoord*2.-1.;
        float r=dot(p,p);
        float v=exp(-r*5.)*.162+exp(-r*55.)*.44+exp(-r*360.)*1.1;
        gl_FragColor=vec4(vLamp.rgb,v*vLamp.a);
      }`
  });
  const lamps=new T.Points(geo,mat);lamps.name='廊灯与庭院灯';lamps.renderOrder=7;
  scene.add(lamps);return lamps;
}
const shaderSnippets={
  // Illuminated classroom panes. Stable hashes in real campus coordinates.
  glass:`
    float loc = abs(normalize(vSiteNormal).z)>.7 ? vSite.x : vSite.z;
    vec2 rooms=vec2(floor((loc+0.43)/5.12),floor((vSite.y-1.15)*.247));
    float pick=fract(sin(dot(rooms,vec2(13.951,79.757))) * 4125.33);
    float tint=.68+.32*fract(rooms.x*2.58+rooms.y*1.31);
    float on=step(.288,pick)*step(.32,vSite.y)*step(abs(normalize(vSiteNormal).y),.93);
    vec3 tone=mix(vec3(1.,.53,.21),vec3(1.,.86,.59),tint*.75);
    vec3 row=vec3(.017,.035,.057)+on*tone*(.31+.65*pick)*tint;
    totalEmissiveRadiance += row*nightWeight*(1.-windowDetail*step(.5,vPane.z));
  `,
  light:`totalEmissiveRadiance += nightWeight*vec3(2.95,2.26,1.42);`,
  blueglass:`totalEmissiveRadiance += nightWeight*vec3(.028,.06,.12);`,
  canopy:`totalEmissiveRadiance += nightWeight*vec3(.057,.034,.016);`
};
const lanes=`
  // Integrate extremely narrow track stripes over the distant pixel footprint.
  // On close approach the original painted mesh takes over.
  vec2 rawXY=vec2(vSite.x,-vSite.z)-vec2(168.72,102.48);
  vec2 pXY=mat2(.9999863,-.0052359638,.0052359638,.9999863)*rawXY;
  float radial=length(vec2(pXY.x,max(abs(pXY.y)-40.,0.0)))-37.897186;
  float arcD=abs(radial-1.22*clamp(floor(radial/1.22+.5),0.,8.));
  float sprint=-pXY.x-37.897186;
  float aux=abs(sprint-1.22*clamp(floor(sprint/1.22+.5),0.,8.));
  float dashD=min(arcD,aux+max(0.,max(-65.47-pXY.y,pXY.y-73.29)));
  float footprint=.49*(abs(dFdx(radial))+abs(dFdy(radial)));
  float aa=clamp(footprint,.02,.58);
  float ink=(1.-smoothstep(max(0.,.041-aa),.041+aa,dashD))*smoothstep(.03,.094,footprint);
  ink*=min(.55,.077/max(.08,footprint))*step(vSite.y,.151)*step(.146,vSite.y);
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.81,.8,.73),ink);
`;
const ripples=`
  vec2 qp=vSite.xz*2.1;
  vec3 perturb=vec3(sin(dot(qp,vec2(2.27,1.17))+.31*sin(qp.y)*2.)+sin(3.73*qp.y+1.4*qp.x),
    0.,cos(dot(qp,vec2(1.45,1.27)))+.55*sin(dot(qp,vec2(-.89,5.81))));
  normal=normalize(normal+mat3(viewMatrix)*perturb*.033);
`;
import {windowShader} from './window_lights.js';
import {photographic} from './photo_balance.js';
export function prepare(mat){
  if(installed.has(mat))return;
  installed.add(mat);
  const k=mat.name;
  if(['water','chrome','glass','blueglass','solar','alloy'].includes(k))sheen.push(mat);
  if(k==='water'){mat.roughness=.115;mat.metalness=.28;mat.emissive.set(0x153233);mat.emissiveIntensity=.216}
  if(k==='chrome'){mat.roughness=.1;mat.metalness=.88}
  if(k==='glass')mat.roughness=.154;
  if(k==='blueglass')mat.roughness=.137;
  const inGrid=lightGrid.value!==null&&k!=='clear'&&k!=='light';
  if(!inGrid&&!shaderSnippets[k]&&k!=='tile_asphalt_track'&&k!=='water'&&k!=='tile_granite_tile_03')return;
  mat.customProgramCacheKey=()=>'Binjiang-'+k;
  mat.onBeforeCompile=shader=>{
    photographic(shader,k);
    shader.uniforms.nightWeight=glow;
    if(inGrid)shader.uniforms.lightGrid=lightGrid;
    shader.vertexShader='varying vec3 vSite;varying vec3 vSiteNormal;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvSite=position;vSiteNormal=normal;\n#ifdef USE_INSTANCING\nvSite=(instanceMatrix*vec4(position,1.)).xyz;vSiteNormal=normalize(mat3(instanceMatrix)*normal);\n#endif\n');
    shader.fragmentShader='varying vec3 vSite;varying vec3 vSiteNormal;\nuniform float nightWeight;\n'+shader.fragmentShader;
    if(shaderSnippets[k])shader.fragmentShader=shader.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+shaderSnippets[k]);
    if(inGrid){
      shader.fragmentShader=falloff+'\n'+shader.fragmentShader;
      const intensity=(k==='glass'||k==='blueglass')?.11:k==='water'?.32:k==='canopy'?.08:.78;
      const spill=`
        if(nightWeight>.006){
          vec3 straight=normalize(vSiteNormal);
          vec3 gridFlux=fromLights(vSite+.32*straight);
          totalEmissiveRadiance += (diffuseColor.rgb+.018)*gridFlux/(vec3(1.)+gridFlux*.31)*(${intensity}*nightWeight);
        }
      `;
      shader.fragmentShader=shader.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+spill);
    }
    if(k==='tile_asphalt_track')shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+lanes);
    if(k==='water')waterMaterial(shader);
    if(k==='tile_granite_tile_03')pavementMaterial(shader);
    if(k==='glass'||k==='blueglass')windowShader(shader);
    if((k==='chrome'||k==='alloy')&&metalMaps.length===4)polishedSurface(shader,k);
    if(k==='water')shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+ripples);
  };
}
export function reflections(probes){
  const g=glow.value;
  if(!probes?.length)return;
  const tex=g>.48?probes[1]:probes[0];
  for(const m of sheen){
    const fresh=!m.envMap;
    m.envMap=tex;
    m.envMapRotation.y=-Math.PI/2;
    m.envMapIntensity=({water:1.14,chrome:1.87,glass:1.32,blueglass:1.39,solar:.76,alloy:1.18}[m.name]||1)*(.97-.28*g);
    if(fresh)m.needsUpdate=true;
  }
}
