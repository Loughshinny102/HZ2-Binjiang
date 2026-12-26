// Spring Court. Coordinates in this file are pool-local metres, east / north / up.
// Repack from entry.pool(), riverstones.design and the authored archive with pack_fountain.py --write.
// 17 active jets in the master scene. The as-built plumbing is unknown.
import * as T from 'three';
const source={"jets":[[-1.46,-3.843],[-0.186,-3.982],[1.064,-3.883],[2.232,-3.587],[3.226,-2.984],[4.136,-2.453],[4.833,-1.543],[4.005,1.615],[3.607,2.668],[2.536,3.585],[1.651,4.025],[0.571,4.247],[-0.66,4.352],[-3.564,2.831],[-4.089,1.932],[-4.464,0.769],[-4.412,-0.335]],"stones":[[-6.286,1.719,0.421,0.869,0.558,0.386,-6.04],[3.685,3.884,0.789,0.604,0.671,0.267,25.69],[-2.451,-3.54,0.904,0.88,0.415,0.328,40.59]],"pack":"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"};
const pool=[6.25,35.63,.52],radians=Math.PI/180,surface=.3986;
const radii=[.114,.192,.318,.533,.873,1.26];
const steps=[0,.1,.24,.39,.54,.69,.82,.93,1];
const tau=Math.PI*2;
const colors=[0xc3c7c5,0x535957,0xcfe9ef,0x9db9c1].map(hex=>new T.Color(hex).toArray());

function unpack(){
  const data=new DataView(Uint8Array.from(atob(source.pack),ch=>ch.charCodeAt(0)).buffer);
  let offset=0;
  function i16(){const x=data.getInt16(offset,true);offset+=2;return x}
  function u16(){const x=data.getUint16(offset,true);offset+=2;return x}
  function u8(){return data.getUint8(offset++)}
  const jets=source.jets.map(([x,y],id)=>{
    const h=u16()/1e5,tubes=[],beads=[],arcs=[];
    for(let k=0;k<12;k++){
      tubes.push([u16()/1e5,i16()/2e5,i16()/2e5,u8()]);
      for(let i=0;i<13;i++){
        const role=i>=7?2:(i%3===0?0:1);
        beads.push([x+i16()/5e4,y+i16()/5e4,.4+i16()/5e4,u8()/1e4,role]);
      }
    }
    for(const r of radii)arcs.push([r,i16()/100,u16()/100]);
    return {x,y,id,h,tubes,beads,arcs};
  });
  if(offset!==data.byteLength)throw Error('Unexpected fountain record size');
  return jets;
}

// One indexed opaque mesh, ordered so that distant views can omit fine arcs.
function solids(jets,nightWeight){
  const p=[],rgb=[],kind=[],indices=[];
  function vertex(x,y,z,k){
    p.push(x,z,-y);rgb.push(...colors[k]);return kind.push(k)-1;
  }
  function quad(a,b,c,d){indices.push(a,b,c,a,c,d)}
  // Only the top and sides of the collars are exposed above the water.
  function collar(x,y,z,Z,r,k){
    const start=kind.length,N=12;
    for(const h of [z,Z,Z]){
      for(let i=0;i<N;i++)vertex(x+r*Math.cos(tau*i/N),y+r*Math.sin(tau*i/N),h,k);
    }
    for(let i=0;i<N;i++){
      const a=start+i,b=start+(i+1)%N;
      quad(a,b,b+N,a+N);
    }
    for(let i=1;i<N-1;i++)indices.push(start+2*N,start+2*N+i,start+2*N+i+1);
  }
  function plume({x,y,h,id}){
    const N=13,H=10,start=kind.length;
    for(let row=0;row<=H;row++){
      const t=Math.PI*(row/H-.5),w=Math.sin(t);
      for(let i=0;i<(row===0||row===H?1:N);i++){
        const u=Math.cos(t)*Math.cos(tau*i/N),v=Math.cos(t)*Math.sin(tau*i/N);
        const phase=id*1.327+u*5.126;
        const a=(1.-.32*w)*(1.+.15*Math.sin(5*v+7*u+phase)+.086*Math.sin(13*w+v+phase));
        const dx=.19*Math.sin(w*3.34+phase)*(.5+.5*w)+a*u;
        const z=w+.073*Math.cos(6.8*u+phase)*Math.cos(7*v);
        vertex(x+.058*dx,y+.059*a*v,.4+h*(.42+.55*z),2);
      }
    }
    for(let row=0;row<H;row++)for(let i=0;i<N;i++){
      const j=(i+1)%N,s=start+1+(row-1)*N;
      if(!row)indices.push(start,start+1+j,start+1+i);
      else if(row===H-1)indices.push(s+i,s+j,kind.length-1);
      else quad(s+i,s+j,s+j+N,s+i+N);
    }
  }
  function segment(a,b,r,k){
    const x=b[0]-a[0],y=b[1]-a[1],z=b[2]-a[2];
    const h=Math.hypot(x,y),L=Math.hypot(h,z);
    if(L<1e-5)return;
    const u=h<1e-7?1:-y/h,v=h<1e-7?0:x/h,start=kind.length;
    for(let i=0;i<5;i++){
      const c=r*Math.cos(tau*i/5),s=r*Math.sin(tau*i/5);
      const dx=u*c-v*z*s/L,dy=v*c+u*z*s/L,dz=h*s/L;
      vertex(a[0]+dx,a[1]+dy,a[2]+dz,k);
      vertex(b[0]+dx,b[1]+dy,b[2]+dz,k);
      const j=start+2*i,n=start+2*((i+1)%5);
      quad(j,n,n+1,j+1);
    }
  }
  for(const j of jets)plume(j);
  const cores=indices.length;
  for(const {x,y} of jets){
    collar(x,y,.333,.411,.099,0);
    collar(x,y,.372,.423,.074,1);
  }
  const bases=indices.length;
  for(const {x,y,id,tubes} of jets)for(const [peak,dx,dy,mask] of tubes){
    const path=steps.map(f=>[x+f*dx+.011*Math.sin(6*f+id),y+f*dy,.405+4*peak*f*(1-f)]);
    for(let i=0;i<8;i++)if(mask&(1<<i))segment(path[i],path[i+1],.0126-i*.00099,i%3===0?3:2);
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(p,3));
  geo.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
  geo.setAttribute('jetPart',new T.Uint8BufferAttribute(kind,1));
  geo.setIndex(indices);
  geo.computeVertexNormals();geo.computeBoundingSphere();
  const mat=new T.MeshStandardMaterial({
    vertexColors:true,side:T.DoubleSide,roughness:.23,metalness:.19,envMapIntensity:.64
  });
  mat.name='spring:nozzles';
  mat.customProgramCacheKey=()=>mat.name;
  mat.onBeforeCompile=shader=>{
    shader.uniforms.nightWeight=nightWeight;
    const vary='varying float vPart;varying vec3 vPool;\n';
    shader.vertexShader='attribute float jetPart;\n'+vary+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nvPart=jetPart;vPool=position;\n');
    shader.fragmentShader='uniform float nightWeight;\n'+vary+shader.fragmentShader
      .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
        float core=step(1.5,vPart)*(1.-step(2.5,vPart));
        float strand=step(2.5,vPart);
        roughnessFactor=.31-.161*core-.222*strand;
      `)
      .replace('#include <metalnessmap_fragment>',`#include <metalnessmap_fragment>
        metalnessFactor=.56-.50*core-.39*strand;
      `)
      .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
        vec3 t=vPool*vec3(301.,192.,288.);
        vec3 air=sin(t.yzx+.88*cos(t.zxy+t.xyz));
        float attenuation=1.-smoothstep(.019,.074,max(length(dFdx(vPool)),length(dFdy(vPool))));
        normal=normalize(normal+(core*.19+strand*.103)*attenuation*mat3(viewMatrix)*air);
      `)
      .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
        float glint=clamp(1.-abs(dot(normal,normalize(vViewPosition))),0.,1.);
        float bubbles=1.+.122*attenuation*dot(air,vec3(.82,-.51,.68));
        float shine=core*mix(.33,.468,nightWeight)+strand*mix(.065,.139,nightWeight);
        totalEmissiveRadiance+=diffuseColor.rgb*shine*bubbles;
        totalEmissiveRadiance+=vec3(.126,.194,.219)*pow(glint,2.8)*(core+strand);
        diffuseColor.rgb*=1.-.49*strand-.24*core;
      `);
  };
  const full=indices.length,obj=new T.Mesh(geo,mat);
  obj.name='泉眼 · 气泡水柱与弧线';obj.receiveShadow=true;
  obj.onBeforeRender=(renderer,scene,camera)=>{
    const scale=texelScale(renderer,camera);
    geo.setDrawRange(0,scale<1.6?0:scale<4?cores:scale<10?bases:full);
  };
  return obj;
}

// Use the current render target's pixel scale, including oblique mirror passes,
// portrait canvases and high resolution exports. No clock or animation loop.
const viewport=new T.Vector4(),eye=new T.Vector3();
function focalPixels(renderer,camera){
  return .5*renderer.getCurrentViewport(viewport).w*Math.abs(camera.projectionMatrix.elements[5]);
}
function texelScale(renderer,camera){
  eye.set(pool[0],.5,-pool[1]).applyMatrix4(camera.matrixWorldInverse);
  const depth=camera.isOrthographicCamera?1:Math.max(.45,-eye.z-2.);
  return focalPixels(renderer,camera)/depth;
}

// Original 1,428 suspended droplets and 1,224 bubbles. Replace the source's
// 10-vertex ellipsoids with projected ellipses, preserving their world radii.
// A soft, low-opacity veil immediately over each plume represents fine spray.
function bubbles(jets,nightWeight){
  const bead=[],role=[];
  for(const {x,y,h,beads} of jets)for(const [u,v,z,r,k] of beads){
    bead.push(u,z,-v,r);role.push(k);
  }
  for(const {x,y,h} of jets){
    bead.push(x,.415+.34*h,-y,.163+.21*h);role.push(3);
  }
  const geo=new T.InstancedBufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));
  geo.setIndex([0,1,2,0,2,3]);
  geo.setAttribute('bead',new T.InstancedBufferAttribute(new Float32Array(bead),4));
  geo.setAttribute('role',new T.InstancedBufferAttribute(new Uint8Array(role),1));
  const count=role.length;
  geo.instanceCount=count;
  geo.boundingSphere=new T.Sphere(new T.Vector3(0,.51,0),6.);
  const focal={value:800};
  const mat=new T.ShaderMaterial({
    name:'spring:beads',transparent:true,depthWrite:false,
    uniforms:{nightWeight,focal},
    vertexShader:`
      attribute vec4 bead;
      attribute float role;
      uniform float focal;
      varying vec2 vUV;
      varying vec4 vDrop;
      void main(){
        vec4 view=modelViewMatrix*vec4(bead.xyz,1.);
        vec2 up=modelViewMatrix[1].xy;
        float len=length(up);
        vec2 axis=len>.00001?up/len:vec2(0.,1.);
        float px=isOrthographic?focal:focal/max(.01,-view.z);
        float real=bead.w*px;
        float size=max(real,.83);
        float aspect=role>2.5?.71:role>1.5?1.26:1.67;
        float stretch=sqrt(max(.16,1.+(aspect*aspect-1.)*len*len));
        vec2 delta=(vec2(axis.y,-axis.x)*position.x+axis*position.y*stretch)*(size/max(.001,px));
        view.xy+=delta;
        vUV=position.xy;
        float seed=fract(dot(bead.xyz,vec3(37.22,109.74,-19.61)));
        vDrop=vec4(role,pow(real/size,1.52),seed,bead.y+dot(delta,up));
        gl_Position=projectionMatrix*view;
      }
    `,
    fragmentShader:`
      varying vec2 vUV;
      varying vec4 vDrop;
      uniform float nightWeight;
      void main(){
        float d=dot(vUV,vUV);
        if(d>1.||vDrop.w<.3986)discard;
        float dark=smoothstep(.18,.96,nightWeight);
        float alpha;
        vec3 color;
        if(vDrop.x>2.5){
          float air=.85+.15*sin(vUV.x*17.+vDrop.z*38.)*sin(vUV.y*26.-vUV.x*8.);
          alpha=(1.-d)*(1.-d)*air*mix(.089,.116,dark);
          color=mix(vec3(.45,.56,.59),vec3(.27,.37,.426),dark);
        }else{
          float froth=step(1.5,vDrop.x);
          float stream=step(.5,vDrop.x)*(1.-froth);
          vec3 normal=vec3(vUV,sqrt(max(0.,1.-d)));
          float shine=pow(max(0.,dot(normal,normalize(vec3(-.37,.49,.81)))),15.);
          float edge=smoothstep(.51,.98,d);
          alpha=(1.-smoothstep(.60,1.,d))*vDrop.y*(.91-.31*stream);
          color=mix(vec3(.54,.682,.733),vec3(.264,.373,.425),dark);
          color*=.70+.37*vDrop.z+.31*edge-.29*stream-.078*froth;
          color+=shine*mix(vec3(1.16,1.07,.98),vec3(.54,.68,.76),dark);
        }
        gl_FragColor=vec4(color,alpha);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `
  });
  const obj=new T.Mesh(geo,mat);
  obj.name='泉眼 · 飞沫与气雾';
  obj.onBeforeRender=(renderer,scene,camera)=>{
    focal.value=focalPixels(renderer,camera);
    geo.instanceCount=texelScale(renderer,camera)<6?0:count;
  };
  return obj;
}

// A small linear map of the actual arc sectors, not a separate water sheet.
// RG holds wave slope, B holds light scattered by aerated water, A the crests.
// The stone ribbons already included in the GLB remain in place. Their contours
// here drive the adjacent surface normal without introducing duplicate geometry.
function field(jets){
  const N=384,unit=15.24/N;
  const values=new Float32Array(N*N*4);
  function stamp(x,y,r,fn){
    const i0=Math.max(0,Math.floor((x-r)/unit+N*.5));
    const j0=Math.max(0,Math.floor((y-r)/unit+N*.5));
    const i1=Math.min(N-1,Math.ceil((x+r)/unit+N*.5));
    const j1=Math.min(N-1,Math.ceil((y+r)/unit+N*.5));
    for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++)
      fn(4*(j*N+i),(i+.5-N*.5)*unit-x,(j+.5-N*.5)*unit-y);
  }
  function arc(x,y,rx,ry,a,t,angle,strength){
    const c=Math.cos(angle*radians),s=Math.sin(angle*radians);
    const start=a*radians,end=t*radians;
    const sigma=.63*unit;
    stamp(x,y,Math.max(rx,ry)+3*sigma,(i,X,Y)=>{
      const dx=(X*c+Y*s)/rx,dy=(Y*c-X*s)/ry;
      const len=Math.sqrt(dx*dx+dy*dy);
      if(len<.001)return;
      const gx=dx/rx,gy=dy/ry;
      const root=Math.sqrt(gx*gx+gy*gy);
      const e=(len-1)*len/(root*sigma);
      if(Math.abs(e)>3.)return;
      let w=strength*Math.exp(-.5*e*e);
      if(t-a<359.99){
        let phase=Math.atan2(dy,dx);
        if(phase<start)phase+=tau;
        if(phase>end)return;
        w*=Math.min(1.,(phase-start)*8.,(end-phase)*8.);
      }
      values[i]+=(gx*c-gy*s)/root*e*w;
      values[i+1]+=(gy*c+gx*s)/root*e*w;
      values[i+3]+=w;
    });
  }
  for(const {x,y,arcs} of jets){
    for(const [r,a,t] of arcs)arc(x,y,r,.961*r,a,t,0,.97/(1.+1.23*r));
    stamp(x,y,.63,(i,X,Y)=>{
      const d=X*X+Y*Y;
      values[i+2]+=.76*Math.exp(-d/.019)+.31*Math.exp(-d/.078);
    });
  }
  for(const [x,y,rx,ry,,,theta] of source.stones){
    for(const q of [1.057,1.21,1.367])arc(x,y,q*rx,q*ry,0,360,theta,.426);
  }
  const bytes=new Uint8ClampedArray(values.length);
  for(let i=0;i<values.length;i+=4){
    bytes[i]=128+values[i]*126;bytes[i+1]=128+values[i+1]*126;
    bytes[i+2]=255*values[i+2];bytes[i+3]=255*values[i+3];
  }
  const tex=new T.DataTexture(new Uint8Array(bytes.buffer),N,N);
  tex.name='泉眼与石畔 · 局部波面';
  tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;
  tex.generateMipmaps=true;tex.needsUpdate=true;
  return tex;
}

// Attached explicitly to the existing water material only. The capture hides
// that receiver as before. The two new meshes never sample the reflection.
export const springWater={
  uniforms:{hzSpringMap:{value:null},hzSpringOn:{value:0}},
  declarations:`
    uniform sampler2D hzSpringMap;
    uniform float hzSpringOn;
  `,
  before:`
    bool hzPool=hzSpringOn>.5&&abs(vSite.y-.3986)<.00035&&vSiteNormal.y>.99;
    vec4 hzWake=vec4(0.);
    if(hzPool){
      vec2 d=vec2(vSite.x-6.25,-vSite.z-35.63);
      vec2 uvSpring=.5+mat2(.99995882,-.00907559,.00907559,.99995882)*d/15.24;
      hzWake=texture2D(hzSpringMap,uvSpring);
      hzWake.rg=(hzWake.rg*255.-128.)/126.;
    }
  `,
  shift:`
    if(hzPool){
      vec3 slope=mat3(viewMatrix)*vec3(hzWake.x,0.,-hzWake.y);
      q+=vec2(slope.x*.0011,(slope.z+.58*slope.y)*.0015);
    }
  `,
  blur:`
    if(hzPool){
      // Slightly soften vertical streaks on the water. The virtual camera
      // already contains the illuminated sprays and their ballistic droplets.
      vec2 dv=vec2(0.,.00096+.00121*hzWake.a+.00073*hzWake.b);
      vec4 neighbors=textureLod(mirrorSpectrum,q+dv,0.)+textureLod(mirrorSpectrum,q-dv,0.);
      sampleColor=mix(sampleColor,neighbors*.5,.33+.14*hzWake.b);
    }
  `,
  after:`
    if(hzPool){
      outgoingLight+=vec3(.061,.112,.141)*hzWake.b*mix(.51,1.,nightWeight);
      outgoingLight+=vec3(.048,.069,.077)*hzWake.a*mix(1.,.56,nightWeight);
    }
  `
};

function hasSourceJets(zone){
  let existing=false;
  // The exporter currently omits the whole spray group. Check the actual
  // authored central plume before adding it in case a later GLB includes it.
  const [x,y]=source.jets[2],theta=pool[2]*radians;
  const X=pool[0]+x*Math.cos(theta)-y*Math.sin(theta);
  const Z=-pool[1]-y*Math.cos(theta)-x*Math.sin(theta);
  zone.traverse(ob=>{
    if(existing||!ob.isMesh||ob.isInstancedMesh)return;
    if(['jet','foam'].includes(ob.material?.name)){existing=true;return}
    const pos=ob.geometry?.getAttribute('position');
    if(!pos||ob.material?.name!=='paint')return;
    let hits=0;
    for(let i=0;i<pos.count;i++){
      const h=pos.getY(i);
      if(h<.439||h>.718||Math.abs(pos.getX(i)-X)>.10||Math.abs(pos.getZ(i)-Z)>.10)continue;
      if(++hits>=35){existing=true;return}
    }
  });
  return existing;
}

export function installFountain(root,nightWeight){
  const zone=root.children.find(ob=>ob.userData.zone===1&&ob.userData.kind==='architecture');
  if(!zone)return null;
  const installed=zone.children.find(ob=>ob.userData.springCourt);
  if(installed)return installed;
  if(hasSourceJets(zone))return null;
  const jets=unpack();
  const group=new T.Group();
  group.name='涌泉池 · 泉眼与细沫';group.userData.springCourt=jets.length;
  group.position.set(pool[0],0,-pool[1]);group.rotation.y=pool[2]*radians;
  group.add(solids(jets,nightWeight),bubbles(jets,nightWeight));
  springWater.uniforms.hzSpringMap.value??=field(jets);
  springWater.uniforms.hzSpringOn.value=1;
  zone.add(group);
  return group;
}
