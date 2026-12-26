// Exterior glazing. The room shader uses the same local offsets and 7.97 x
// 6.96 x 3.448 m projection box as windows.py. Interior images are examples.
import * as T from 'three';
const $=id=>document.getElementById(id);
const sceneUniforms={
  apertureMap:{value:null},flatCapture:{value:null},
  planeTransform:{value:new T.Matrix4()},frontPlane:{value:new T.Vector4()},
  reflectedStrength:{value:0.},windowDetail:{value:1.}
};
const support=`
uniform sampler2D apertureMap,flatCapture;
uniform mat4 planeTransform;
uniform vec4 frontPlane;
uniform float reflectedStrength,windowDetail;
varying vec4 vPane;
vec3 paneRadiance(vec3 point,vec3 normal,out float grazing){
  vec3 viewDir=normalize(cameraPosition-point);
  vec3 n=normalize(normal)*sign(dot(viewDir,normal));
  float code=vPane.z;
  float gain=vPane.w*.0001;
  vec3 axis=cross(vec3(0.,1.,0.),n);
  vec3 ray=vec3(max(.00001,dot(viewDir,n)),dot(viewDir,axis),-viewDir.y);
  grazing=pow(1.-min(1.,ray.x),4.35);
  vec3 offset=vec3(.0,-vPane.x,vPane.y)*.0001;
  vec3 halfBox=vec3(7.97,3.48,1.724);
  vec3 invD=abs(ray)/max(vec3(.001),halfBox-sign(ray)*offset);
  vec3 hit=normalize(offset+ray/max(max(invD.x,invD.y),invD.z));
  float office=step(3.5,code)+step(1.5,code)*(1.-step(2.5,code));
  vec2 uv=vec2(.5-atan(hit.y,hit.x)*.318309886,.5+asin(clamp(hit.z,-1.,1.))*.318309886);
  uv=clamp(uv,vec2(.002),vec2(.998));
  uv.x=(uv.x+office)*.5;
  vec3 room=texture2D(apertureMap,uv).rgb;
  room=room*room*2.25;
  float lift=code<1.5?2.92:code<2.5?2.16:code<3.5?1.58:code<4.5?1.53:.926;
  vec3 dye=code<1.5?vec3(1.,.816,.568):code<2.5?vec3(1.,.725,.494):code<3.5?vec3(.769,.82,.946):code<4.5?vec3(.814,.872,1.):vec3(1.,.798,.652);
  float lit=lift*gain*nightWeight;
  vec3 warm=mix(dye,vec3(1.,.719,.422),.32*nightWeight);
  float daylight=(code>3.5&&code<4.5)?.022:.046;
  // The surrounding scene in the browser uses a limited-range display.
  // Roll off the lit ceiling panels without losing the desks in shadow.
  vec3 reflected=warm*room*(daylight+.717*lit);
  return reflected/(1.+.254*reflected)*(1.-.87*grazing);
}
`;
const surface=`
  float graze;
  vec3 paneResponse=paneRadiance(vSite,normalize(vSiteNormal),graze);
  float activeGlass=windowDetail*step(.5,vPane.z);
  float d=distance(vSite,cameraPosition);
  float localDistance=1.-smoothstep(103.,245.,d);
  float transmissive=activeGlass*(.47+.53*localDistance);
  outgoingLight+=hzRoomGain*paneResponse*transmissive;
  if(reflectedStrength>.002){
    float sep=abs(dot(frontPlane,vec4(vSite,1.)));
    float aligned=abs(dot(normalize(vSiteNormal),frontPlane.xyz));
    float keep=(1.-smoothstep(.052,.138,sep))*smoothstep(.996,.9995,aligned);
    if(keep>.0001){
      vec4 pos=planeTransform*vec4(vSite,1.);
      vec2 uv=pos.xy/max(.001,pos.w)*.5+.5;
      vec2 gap=min(uv,1.-uv);
      keep*=smoothstep(.001,.034,min(gap.x,gap.y))*step(.0,pos.w);
      // Small changes in flatness by pane keep one long facade from
      // becoming a single optically perfect mirror.
      float wave=.00038*sin(vPane.x*.00019+vPane.y*.000074);
      vec4 r=texture2D(flatCapture,clamp(uv+vec2(wave,-wave),vec2(.002),vec2(.998)));
      vec3 sky=vec3(.475,.694,.912)*(1.-.972*nightWeight);
      vec3 L=r.rgb+sky*(1.-r.a);
      float F=.113+.671*graze;
      float f=keep*reflectedStrength*(.94-.19*nightWeight);
      outgoingLight=mix(outgoingLight,outgoingLight*(.87-.43*graze)+L*vec3(.90,.98,1.)*F,f);
    }
  }
`;
export function windowShader(shader){
  Object.assign(shader.uniforms,sceneUniforms);
  shader.vertexShader='attribute vec4 paneData;\nvarying vec4 vPane;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvPane=paneData;');
  // Insert after vSite/nightWeight declarations, before the shader body.
  shader.fragmentShader=shader.fragmentShader.replace('void main() {',support+'\nvoid main() {')
      .replace('#include <opaque_fragment>',surface+'\n#include <opaque_fragment>');
}
export async function bindWindows(root,source){
  const raw=atob($('apertureBinary').textContent.trim());
  const compressed=Uint8Array.from(raw,t=>t.charCodeAt(0));
  const z=new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'));
  const payload=await new Response(z).arrayBuffer();
  const n=new DataView(payload).getUint32(0,true);
  const {groups,planes}=JSON.parse(new TextDecoder().decode(new Uint8Array(payload,4,n)));
  const data=new Int16Array(payload,4+n);
  let nKeys=0,nVertices=0;
  for(const zone of root.children)if(zone.userData.kind==='architecture'){
    zone.traverse(ob=>{
      if(!ob.isMesh||!['glass','blueglass'].includes(ob.material.name))return;
      const [at,count]=groups[zone.userData.zone+'/'+ob.material.name];
      const geometry=ob.geometry.toNonIndexed();
      if(geometry.getAttribute('position').count!==count)throw Error('窗面几何版本不一致');
      const floats=new Float32Array(data.subarray(at,at+count*4));
      geometry.setAttribute('paneData',new T.BufferAttribute(floats,4));
      ob.geometry=geometry;
      nKeys++;nVertices+=count;
    });
  }
  if(nKeys!==Object.keys(groups).length||nVertices*4!==data.length)throw Error('窗面映射不完整');
  const image=await new T.TextureLoader().loadAsync(source);
  image.colorSpace=T.NoColorSpace;
  sceneUniforms.apertureMap.value=image;
  $('world').dataset.apertures=String(nVertices/3);
  return planes.map(([zone,a,d,area,x,y,z,X,Y,Z,panes],id)=>{
    const normal=new T.Vector3(Math.cos(a),0,-Math.sin(a));
    const bound=new T.Box3(new T.Vector3(x,y,z),new T.Vector3(X,Y,Z)).expandByScalar(.03);
    const center=bound.getCenter(new T.Vector3());
    return {id,zone,normal,d,area,bound,center,panes};
  });
}

// When several facades are visible, choose one glazing plane by its angular
// area and distance from the sightline. Keep the previous one at close scores.
// A reflected oblique view clips everything behind the glass. Other panes
// continue to use the probes and their independent interior parallax.
export function facadeMirror(renderer,scene,camera,planes){
  const node=$('world'),control=$('reflect'),light=$('windowDetail');
  const cam=new T.PerspectiveCamera(),vp=new T.Matrix4(),frustum=new T.Frustum();
  const plane=new T.Plane(),corner=new T.Vector4(),clip=new T.Vector4();
  const n=new T.Vector3(),eye=new T.Vector3(),axis=new T.Vector3(),point=new T.Vector3(),to=new T.Vector3();
  const look=new T.Vector3(),memory=new T.Vector3(),prevLook=new T.Vector3();
  const mobile=matchMedia('(max-width:795px)').matches;
  const hdr=renderer.extensions.has('EXT_color_buffer_float');
  const u=sceneUniforms;
  let target=null,previous=null,last=-Infinity;
  function idle(){
    previous=null;
    u.reflectedStrength.value=0.;
    if(node.dataset.facade!=='off')node.dataset.facade='off';
  }
  return function reflect({moving=false,image=false}={}){
    u.windowDetail.value=light.checked?1:0;
    if(!light.checked||!control.checked||camera.position.y>59)return idle();
    camera.updateMatrixWorld(true);
    frustum.setFromProjectionMatrix(vp.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
    camera.getWorldDirection(look);
    const west=$('west').checked;
    const now=performance.now();
    if(moving&&!image&&previous&&now-last<(mobile?206:132)&&
          memory.distanceToSquared(camera.position)<3.9&&look.dot(prevLook)>.956)return;
    let best=null,value=.00142,meters=0,side=0;
    for(const candidate of planes){
      if(candidate.zone===14&&!west)continue;
      const box=candidate.bound;
      const gap=box.distanceToPoint(camera.position);
      if(gap>=94.||!frustum.intersectsBox(box))continue;
      const N=candidate.normal;
      const cd=camera.position.dot(N)-candidate.d;
      if(Math.abs(cd)<.135)continue;
      to.subVectors(candidate.center,camera.position);
      const face=Math.abs(cd)/Math.max(.16,gap);
      const t=look.dot(N);
      let miss=1;
      if(t*cd<-.0001){
        point.copy(camera.position).addScaledVector(look,-cd/t);
        miss=box.distanceToPoint(point)/Math.max(1.,gap);
      }
      const size=candidate.area/(17.+gap*gap+.164*to.lengthSq());
      const heading=Math.max(0.,look.dot(to.normalize()));
      const screen=1/(.67+1.4*miss);
      const score=size*Math.sqrt(Math.min(1.,face))*(.215+heading*heading)*screen*(candidate===previous?1.18:1.);
      if(score>value){best=candidate;value=score;meters=gap;side=cd<0?-1:1}
    }
    if(!best)return idle();
    n.copy(best.normal).multiplyScalar(side);
    const h=best.d*side;
    eye.copy(camera.position).addScaledVector(n,-2*(n.dot(camera.position)-h));
    axis.copy(look).reflect(n).add(eye);
    cam.position.copy(eye);cam.up.set(0,1,0).applyQuaternion(camera.quaternion).reflect(n);
    cam.near=camera.near;cam.far=camera.far;
    cam.lookAt(axis);cam.updateMatrixWorld(true);cam.projectionMatrix.copy(camera.projectionMatrix);
    plane.set(n,-h-.11).applyMatrix4(cam.matrixWorldInverse);
    clip.set(plane.normal.x,plane.normal.y,plane.normal.z,plane.constant);
    corner.set(Math.sign(clip.x),Math.sign(clip.y),1.,1.).applyMatrix4(camera.projectionMatrixInverse);
    const cut=clip.dot(corner);if(cut<=.000001)return idle();
    clip.multiplyScalar(2/cut);
    const e=cam.projectionMatrix.elements;
    e[2]=clip.x;e[6]=clip.y;e[10]=clip.z+1;e[14]=clip.w;
    cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const pixels=image?1580:mobile?584:968;
    const width=Math.round(pixels*Math.min(1,camera.aspect)),height=Math.round(pixels*Math.min(1,1/camera.aspect));
    if(!target)target=new T.WebGLRenderTarget(width,height,{
      type:hdr?T.HalfFloatType:T.UnsignedByteType,
      minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:true
    });
    else if(target.width!==width||target.height!==height)target.setSize(width,height);
    const original=renderer.getRenderTarget();
    u.flatCapture.value=null;u.reflectedStrength.value=0.;
    try{
      renderer.setRenderTarget(target);
      renderer.render(scene,cam);
      u.frontPlane.value.set(n.x,n.y,n.z,-h);
      u.planeTransform.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
      u.reflectedStrength.value=(1-T.MathUtils.smoothstep(meters,61.,94.))*T.MathUtils.smoothstep(value,.00142,.006);
      u.flatCapture.value=target.texture;
      previous=best;last=now;
      prevLook.copy(look);memory.copy(camera.position);
      const stamp=best.zone+'/'+best.id;
      if(node.dataset.facade!==stamp)node.dataset.facade=stamp;
    }finally{renderer.setRenderTarget(original)}
  };
}

