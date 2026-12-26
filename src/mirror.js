// Projective water reflections, clipped to the three measured planes of the model.
// An oblique near plane in the virtual camera removes geometry below the water.
// See E. Lengyel, Oblique View Frustum Depth Projection and Clipping (2005).
import * as T from 'three';
import {springWater} from './fountain.js';
// Single virtual camera. In the photographic rain presets only, its depth also
// lets the lower plaza reuse the fountain view (sitework.py, surfaces.py).
const dampSkies=new Set(['frame-wet','frame-rain','frame-blue','frame-rose','frame-last','frame-embers','frame-azure','frame-gold']);
const court={id:'court',y:.063};
// Conservative north/south limits for six easting strips of the plaza mesh.
// A single box falsely intersects the lakeside view in the western corner.
const pavingBounds=[
  [-111.14,-64,30.45,34.01],[-64,-45,24.69,52.59],[-45,-24,14.10,72.76],
  [-24,0,-3.25,71.26],[0,23,-2.99,55.18],[23,44.39,13.13,55.44]
].map(([w,e,s,n])=>new T.Box3(new T.Vector3(w,.060,-n),new T.Vector3(e,.066,-s)));
const planes=[
  {id:'lake',y:.116,min:[-75.38,.109,-117.89],max:[-49.64,.123,-87.65]},
  {id:'spring',y:.3986,min:[-1.25,.337,-43.13],max:[13.75,.402,-28.13]},
  {id:'channel',y:.349,min:[-5.59,.34,-55.9],max:[20.79,.36,-49.45]}
];
for(const p of planes)p.bound=new T.Box3(new T.Vector3(...p.min),new T.Vector3(...p.max));
const u={reflectionView:{value:new T.Matrix4()},mirrorPlane:{value:-250.},mirrorSpectrum:{value:null},frost:{value:0.}};
const input=`
uniform sampler2D mirrorSpectrum;
uniform float mirrorPlane,frost;
uniform mat4 reflectionView;
`;
const composite=`
  ${springWater.before}
  if(abs(mirrorPlane-vSite.y)<.018){
    vec4 at=reflectionView*vec4(vSite,1.);
    if(at.w>0.){
      vec2 q=at.xy/at.w*.5+.5;
      vec2 border=min(q,1.-q);
      float blend=smoothstep(.002,.036,min(border.x,border.y));
      float lake=1.-step(.2,vSite.y);
      vec2 v=vSite.xz;
      float d=distance(cameraPosition,vSite);
      vec2 g=vec2(sin(4.1*v.y+3.6*v.x)+cos(1.627*v.y+sin(11.41*v.x)),sin(8.06*v.x-2.63*v.y)+cos(v.y*16.47+.769*sin(v.x*3.61)));
      g+=vec2(cos(17.21*v.x+25.41*v.y+cos(13.18*v.x)),sin(48.4*v.y+3.11*sin(24.9*v.x)))*.46;
      if(lake<.5){
        vec2 radius=v-vec2(6.25,-35.63);
        g+=sin(44.2*length(radius))*radius/max(.01,length(radius))*.43;
      }
      q+=g*vec2(.00143,.0026)*(.82+lake*.73)*clamp(12./d,.44,1.7);
      ${springWater.shift}
      vec4 sampleColor=textureLod(mirrorSpectrum,clamp(q,vec2(.002),vec2(.998)),0.);
      ${springWater.blur}
      vec3 viewDir=normalize(cameraPosition-vSite);
      float grazing=pow(1.-clamp(viewDir.y,0.,1.),3.75);
      float alpha=blend*frost*(.29+.649*grazing);
      vec3 env=sampleColor.rgb+vec3(.39,.54,.71)*(1.-sampleColor.a)*max(.05,1.-.977*nightWeight);
      env*=mix(vec3(.908,.971,1.014),vec3(.801,.903,.862),lake);
      outgoingLight=mix(outgoingLight,env,alpha);
    }
  }
  ${springWater.after}
`;
export function waterMaterial(shader){
  Object.assign(shader.uniforms,u,springWater.uniforms);
  shader.fragmentShader=springWater.declarations+input+shader.fragmentShader.replace('#include <opaque_fragment>',composite+'\n#include <opaque_fragment>');
}
const rain={
  filmDepth:{value:null},filmStrength:{value:0.},
  reflectedEye:{value:new T.Vector3()},worldFromMirror:{value:new T.Matrix4()}
};
const coat=input+`
uniform highp sampler2D filmDepth;
uniform float filmStrength;
uniform vec3 reflectedEye;
uniform mat4 worldFromMirror;
float hzCell(vec2 p){
  vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
  q+=dot(q,q.yzx+33.33);
  return fract((q.x+q.y)*q.z);
}
float hzDamp(vec2 p){
  vec2 i=floor(p),f=fract(p);
  f=f*f*(3.-2.*f);
  return mix(mix(hzCell(i),hzCell(i+vec2(1,0)),f.x),
             mix(hzCell(i+vec2(0,1)),hzCell(i+vec2(1)),f.x),f.y);
}
// Oblique near plane: reconstruct with the complete inverse, not camera near/far.
// Cast from the eye reflected about this particular stone. Correct the source UV
// at the measured hit distance. Infinite sky needs no translation.
vec4 hzWetRay(vec3 P,float cosine,float saturation,vec2 tilt){
  float delta=2.*(P.y-mirrorPlane);
  vec3 A=reflectedEye+vec3(0.,delta,0.);
  float path=length(P-A);
  vec3 D=(P-A)/max(.001,path);
  vec4 infPoint=reflectionView*vec4(D,0.);
  if(infPoint.w<=.001)return vec4(0.);
  vec2 ndc=infPoint.xy/infPoint.w;
  vec2 uv=.5+.5*ndc;
  float reach=1.,trust=1.;
  for(int j=0;j<2;j++){
    if(j==1&&abs(delta)<.008)break;
    if(any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.))))return vec4(0.);
    float z=textureLod(filmDepth,uv,0.).r;
    if(z>=.999999){reach=1.;uv=.5+.5*ndc;break;}
    vec4 hit=worldFromMirror*vec4(2.*uv-1.,2.*z-1.,1.);
    if(hit.w<.000001)break;
    float t=dot(hit.xyz/hit.w-A,D);
    if(t<=path)return vec4(0.);
    reach=clamp(1.-path/t,0.,1.);
    vec4 where=reflectionView*vec4(A+t*D,1.);
    vec2 nextUV=.5+.5*where.xy/max(.001,where.w);
    if(j==1)trust=1.-.78*smoothstep(.006,.045,distance(nextUV,uv));
    uv=nextUV;
  }
  vec4 up=reflectionView[1];
  vec2 vertical=.5*(up.xy-ndc*up.w)/infPoint.w;
  vec2 texels=vec2(textureSize(mirrorSpectrum,0));
  // A water film blurs vertically at grazing angles. Keep the contact sharp
  // right under reflected objects and widen the lobe towards the skyline.
  vec2 sigma=vertical*reach*mix(.040,.016,saturation);
  vec2 axis=vec2(-vertical.y,vertical.x)*vec2(texels.y/texels.x,texels.x/texels.y);
  uv+=(vertical*tilt.x+axis*tilt.y*cosine)*.004*reach;
  vec2 edge=min(uv,1.-uv);
  trust*=smoothstep(.001,.019,min(edge.x,edge.y));
  if(trust<=0.)return vec4(0.);
  float footprint=length(sigma*texels);
  float lod=log2(max(1.,footprint*mix(.93,1.85,cosine)));
  vec4 light=textureLod(mirrorSpectrum,uv,lod)*.34;
  light+=.24*(textureLod(mirrorSpectrum,uv+.78*sigma,lod)+textureLod(mirrorSpectrum,uv-.78*sigma,lod));
  light+=.09*(textureLod(mirrorSpectrum,uv+1.65*sigma,lod)+textureLod(mirrorSpectrum,uv-1.65*sigma,lod));
  return vec4(light.rgb,trust*light.a);
}
`;
const wetStone=`
  if(filmStrength>0.){
    vec2 xy=vec2(vSite.x,-vSite.z);
    // Blender's metre UVs, clockwise 46.06 degrees. The gate uses square slabs.
    vec2 diagonal=mat2(.6939047,-.7200669,.7200669,.6939047)*xy/vec2(.60,.81);
    vec2 square=xy/.81;
    vec2 pixA=fwidth(diagonal),pixB=fwidth(square);
    if(abs(vSite.y-.063)<.0026&&vSiteNormal.y>.988&&xy.x>-111.14&&xy.x<44.39&&xy.y>-3.25&&xy.y<72.76){
      bool gate=xy.y<5.021;
      vec2 grid=gate?square:diagonal;
      vec2 fw=max(vec2(.0001),gate?pixB:pixA);
      vec2 joint=gate?vec2(.00648,.00432):vec2(.00558,.00372);
      vec2 margin=.5-abs(fract(grid)-.5);
      vec2 cover=clamp((margin+joint)/fw+.5,0.,1.)-clamp((margin-joint)/fw+.5,0.,1.);
      float farFade=1.-smoothstep(.24,.85,max(fw.x,fw.y));
      float seam=max(cover.x,cover.y)*farFade;
      vec2 stone=floor(grid);
      float slab=(hzCell(stone+vec2(12,5))-.5)*farFade;
      vec2 zone=xy*vec2(.3276,.5508);
      float ripple=hzDamp(zone*4.7+vec2(.91,3.13))-.5;
      float pool=.502+.42*(hzDamp(zone)-.5)+.19*ripple+.087*slab;
      float saturation=.16+.84*smoothstep(.417,.546,pool);
      float water=filmStrength*saturation;
      float cosine=clamp(normalize(cameraPosition-vSite).y,0.,1.);
      float fresnel=.02663+.97337*pow(1.-cosine,5.);
      vec2 tilt=vec2(slab+ripple,(hzCell(stone+vec2(23,17))-.5)*farFade-ripple);
      vec4 sheenOnStone=hzWetRay(vSite,cosine,saturation,tilt);
      vec3 stoneLight=hzFloorDiffuse*outgoingLight*(1.-.33*water)*(1.+filmStrength*(.22*slab-.77*seam+.108*ripple));
      outgoingLight=hzPavingCast*mix(stoneLight,sheenOnStone.rgb,.87*water*fresnel*(1.-.79*seam)*sheenOnStone.a);
    }
  }
`;
export function pavementMaterial(shader){
  Object.assign(shader.uniforms,u,rain);
  shader.fragmentShader=coat+shader.fragmentShader.replace('#include <opaque_fragment>',wetStone+'\n#include <opaque_fragment>');
}
export function makeReflector(renderer,scene,camera,root){
  const area=document.getElementById('world'),check=document.getElementById('reflect');
  const waters=[];root.traverse(q=>{if(q.isMesh&&q.material.name==='water')waters.push(q)});
  const m=new T.Matrix4(),fr=new T.Frustum(),cam=new T.PerspectiveCamera();
  const eye=new T.Vector3(),aim=new T.Vector3(),n=new T.Vector3(0,1,0);
  const plane=new T.Plane(),clip=new T.Vector4(),corner=new T.Vector4();
  const hdr=renderer.extensions.has('EXT_color_buffer_float');
  let buffer=null,last=-Infinity,was=null;
  const mobile=matchMedia('(max-width:795px)').matches;
  function disable(){
    u.mirrorPlane.value=-250.;u.frost.value=0.;was=null;
    rain.filmStrength.value=0.;rain.filmDepth.value=null;
    if(area.dataset.pavingReflection!=='off')area.dataset.pavingReflection='off';
    if(buffer?.depthTexture&&(!check.checked||!dampSkies.has(area.dataset.daylight))){
      u.mirrorSpectrum.value=null;buffer.dispose();buffer=null;
    }
    if(area.dataset.reflection!=='off')area.dataset.reflection='off';
  }
  return function draw({moving=false,image=false}={}){
    if(!check.checked||camera.position.y<.183)return disable();
    camera.updateMatrixWorld(true);
    fr.setFromProjectionMatrix(m.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
    let chosen=null,dist=115;
    for(const p of planes){
      if(camera.position.y<p.y+.052)continue;
      const d=p.bound.distanceToPoint(camera.position);
      if(d<dist&&fr.intersectsBox(p.bound)){chosen=p;dist=d}
    }
    let range=42;
    if(dampSkies.has(area.dataset.daylight)&&camera.position.y<26){
      for(const b of pavingBounds)if(fr.intersectsBox(b))range=Math.min(range,b.distanceToPoint(camera.position));
    }
    const coatAmount=.89*(1-T.MathUtils.smoothstep(camera.position.y,12,26))*(1-T.MathUtils.smoothstep(range,20,42));
    const wet=coatAmount>.002;
    if(!chosen&&wet)chosen=court;
    if(!chosen)return disable();
    // When moving, re-use the most recent *world-space* projection between updates.
    const now=performance.now();
    if(chosen===was&&wet===Boolean(buffer?.depthTexture)&&moving&&!image&&now-last<(mobile?146:72))return;
    const height=chosen.y;
    eye.copy(camera.position);eye.y=2*height-eye.y;
    camera.getWorldDirection(aim);aim.y*=-1;aim.add(eye);
    cam.position.copy(eye);
    cam.up.set(0,1,0).applyQuaternion(camera.quaternion).reflect(n);
    cam.near=camera.near;cam.far=camera.far;cam.lookAt(aim);cam.updateMatrixWorld(true);
    cam.projectionMatrix.copy(camera.projectionMatrix);
    // Clip the uppermost granite strip when the plaza itself is the only receiver.
    plane.set(n,chosen===court?-height-.0055:-height+.012).applyMatrix4(cam.matrixWorldInverse);
    clip.set(plane.normal.x,plane.normal.y,plane.normal.z,plane.constant);
    corner.set(Math.sign(clip.x),Math.sign(clip.y),1.,1.).applyMatrix4(camera.projectionMatrixInverse);
    const cut=clip.dot(corner);
    if(cut<=.00001)return disable();
    clip.multiplyScalar(2/cut);
    const e=cam.projectionMatrix.elements;
    e[2]=clip.x;e[6]=clip.y;e[10]=clip.z+1;e[14]=clip.w;
    cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const pixels=image?1736:mobile?640:1096;
    const width=Math.round(pixels*Math.min(1,camera.aspect));
    const h=Math.round(pixels*Math.min(1,1/camera.aspect));
    if(buffer&&wet!==!!buffer.depthTexture){buffer.dispose();buffer=null}
    if(!buffer)buffer=new T.WebGLRenderTarget(width,h,{
      type:hdr?T.HalfFloatType:T.UnsignedByteType,depthBuffer:true,
      minFilter:wet?T.LinearMipmapLinearFilter:T.LinearFilter,magFilter:T.LinearFilter,
      generateMipmaps:wet,depthTexture:wet?new T.DepthTexture(width,h,T.UnsignedIntType):null
    });
    else if(buffer.width!==width||buffer.height!==h)buffer.setSize(width,h);
    const previous=renderer.getRenderTarget();
    try{
      for(const t of waters)t.visible=false;
      // Granite is also used for steps and the fountain rim. Keep these meshes,
      // but unbind BOTH attachments while rendering into them (WebGL feedback).
      u.mirrorSpectrum.value=null;rain.filmDepth.value=null;rain.filmStrength.value=0.;
      renderer.setRenderTarget(buffer);
      renderer.render(scene,cam);
      u.reflectionView.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
      u.mirrorSpectrum.value=buffer.texture;
      u.mirrorPlane.value=height;
      u.frost.value=chosen===court?0.:1-T.MathUtils.smoothstep(dist,68,115);
      if(wet){
        rain.worldFromMirror.value.copy(u.reflectionView.value).invert();
        rain.reflectedEye.value.copy(eye);
        rain.filmDepth.value=buffer.depthTexture;
        rain.filmStrength.value=coatAmount;
      }
      last=now;was=chosen;
      const waterId=chosen===court?'off':chosen.id,pavingId=wet?chosen.id:'off';
      if(area.dataset.reflection!==waterId)area.dataset.reflection=waterId;
      if(area.dataset.pavingReflection!==pavingId)area.dataset.pavingReflection=pavingId;
    }finally{
      renderer.setRenderTarget(previous);
      for(const t of waters)t.visible=true;
    }
  };
}
