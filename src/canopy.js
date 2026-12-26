// Blade, flower and crown geometry for the sites closest to the camera.
// Keep the full GLTF instance batches for the regional view and restore
// original transforms on exit. Meshes are unpacked once, as needed.
import * as T from 'three';
import {gunzip} from './context.js';
import {prepare} from './daylight.js';

function library(buffer){
  const bytes=new Uint8Array(buffer),head=new DataView(buffer).getUint32(0,true);
  const [table,keys,counts]=JSON.parse(new TextDecoder().decode(bytes.subarray(4,4+head)));
  let offset=4+head;
  const defs=new Map();
  for(const [key,n,f,parts] of table){
    defs.set(key,{n,f,parts,offset,key,geom:null,items:[],last:'',mesh:null});
    offset+=9*(n+f);
  }
  const rows=new Map();
  for(const [name,count] of Object.entries(counts)){
    rows.set(name,bytes.subarray(offset,offset+4*count));offset+=4*count;
  }
  if(offset!==bytes.length)throw Error('Truncated canopy file');
  function geometry(d){
    if(d.geom)return d.geom;
    let loc=d.offset;
    // Differential 16-bit positions, RGB intensities, triangle indices.
    let N=d.n*3;
    const p=new Float32Array(N),tint=new Uint8Array(N);
    for(let k=0;k<3;k++){
      let sum=0;
      for(let i=0;i<d.n;i++,loc++){
        sum=(sum+(bytes[loc]|(bytes[loc+N]<<8)))<<16>>16;
        p[i*3+k]=sum/28000;
      }
    }
    loc+=N;
    for(let k=0;k<3;k++){
      let sum=0;
      for(let i=0;i<d.n;i++,loc++){
        sum=(sum+bytes[loc])&255;
        tint[i*3+k]=Math.min(255,Math.round(sum*sum*255/(127*127)));
      }
    }
    const m=d.f*3,face=d.n>65534?new Uint32Array(m):new Uint16Array(m);
    for(let k=0;k<3;k++){
      let sum=0;
      for(let i=0;i<d.f;i++,loc++){
        sum=(sum+(bytes[loc]|(bytes[loc+m]<<8)|(bytes[loc+2*m]<<16)))<<8>>8;
        face[3*i+k]=sum;
      }
    }
    const g=d.geom=new T.BufferGeometry();
    g.setAttribute('position',new T.BufferAttribute(p,3));
    g.setAttribute('color',new T.BufferAttribute(tint,3,true));
    const aux=new Uint8Array(N);
    const kites=[128,0,255,0,141,255,128,255,255,255,141,255];
    const folded=[128,0,255,29,101,255,36,188,255,128,255,255,219,188,255,226,101,255,128,143,255];
    for(const [start,size,sides] of d.parts){
      const uv=sides===7?folded:kites;
      for(let j=0;j<size;j+=sides)aux.set(uv,3*(start+j));
    }
    g.setAttribute('venation',new T.BufferAttribute(aux,3,true));
    g.setIndex(new T.BufferAttribute(face,1));
    g.computeVertexNormals();g.computeBoundingSphere();
    return g;
  }
  return {keys,rows,defs,geometry};
}
function species(k){
  if(k==='cherry')return [8.4,44,1.82];
  if(k==='willow')return [14,44,1.62];
  if(/^(cam|platanus|orange|conifer)/.test(k))return [15.3,66,1.34];
  if(/^(palm|bamboo)/.test(k))return [15,26,1.04];
  if(/^(grass|fern)/.test(k))return [8,15,.62];
  if(/^(flowers|bellflowers|tulip)/.test(k))return [6,15,.84];
  return [7.1,22,1.];
}
export async function prepareCanopy(scene,stock,sun){
  const {keys,rows,defs,geometry}=library(await gunzip('plantBinary'));
  const batches=[],plants=[],at=new T.Vector3();
  const el=document.getElementById('world');
  const material=new T.MeshStandardMaterial({name:'foliage',side:T.DoubleSide,vertexColors:true,roughness:.791,metalness:0});
  prepare(material);
  // Mild simulated translucency on broad and backlit leaves.
  const up=new T.Vector3(0,1,0);
  const previous=material.onBeforeCompile;
  material.onBeforeCompile=(shader,r)=>{
    previous(shader,r);shader.uniforms.foliageSun={value:up};
    shader.vertexShader='attribute vec3 venation;varying vec3 vBlade;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>','#include <begin_vertex>\nvBlade=venation;');
    const ink=`
      vec2 leafCoord=vec2(vBlade.x*2.-1.,vBlade.y);
      float leafX=abs(leafCoord.x),leafY=leafCoord.y;
      float cover=max(fwidth(leafCoord.x)*.52,fwidth(leafCoord.y));
      if(vBlade.z>.49&&cover<.28){
        // Leaf midrib, branching lateral veins and a small change in tint.
        float vis=1.-smoothstep(.04,.29,cover);
        float rib=1.-smoothstep(.006,.026+cover*.57,leafX);
        float b=leafY*8.93-1.217*leafX+.26*sin(leafX*3.82-leafY*1.74);
        float net=1.-smoothstep(.007,.062+cover*.74,abs(fract(b)-.5));
        net*=1.-smoothstep(.018,.112,cover);
        float wedge=.047*cos(leafX*6.48+leafY*1.67);
        diffuseColor.rgb*=(1.+vis*(wedge+.117*net+.199*rib));
        diffuseColor.rgb+=vis*(rib*.018+net*.005)*vec3(1.17,1.,.24);
      }
    `;
    shader.fragmentShader='varying vec3 vBlade;uniform vec3 foliageSun;\n'+shader.fragmentShader.replace(
      '#include <color_fragment>','#include <color_fragment>\n'+ink);
    const insert='#include <lights_fragment_end>';
    shader.fragmentShader=shader.fragmentShader.replace(insert,insert+
      '\nfloat reverseLight=max(-dot(normal,mat3(viewMatrix)*foliageSun),0.);'+
      '\nreflectedLight.indirectDiffuse+=diffuseColor.rgb*(1.-nightWeight)*(.055+reverseLight*.225);');
  };
  const pool=new T.Group();pool.name='近景枝叶';scene.add(pool);
  const mat=new T.Matrix4(),rotation=new T.Quaternion(),size=new T.Vector3(),pos=new T.Vector3();
  const rq=new T.Quaternion(),eul=new T.Euler();
  for(const zone of stock){
    const type=(zone.userData.name||zone.name).match(/([a-z]+[012]?)$/)?.[1];
    const line=rows.get(zone.userData.zone+'_'+type);
    if(!line)throw Error('Missing species '+zone.name);
    const list=[];
    zone.traverse(o=>{if(o.isInstancedMesh)list.push(o)});
    const base=list[0],n=line.length/4;
    if(!base||list.some(m=>m.count!==n))throw Error('Different tree counts: '+type);
    const data=base.instanceMatrix.array.slice();
    const b={zone,list,data,n,picks:[],old:'',lost:new Uint8Array(n)};
    batches.push(b);
    for(let i=0;i<n;i++){
      const ix=4*i;
      const k=keys[line[ix]],h=defs.get(k),m=defs.get(k+'-mid')||h;
      const wide=line[ix+1]/720+.8,rx=(line[ix+2]-122)/3000,ry=(line[ix+3]-122)/3000;
      mat.fromArray(data,i*16).decompose(pos,rotation,size);
      // G(Y-up) = changeBasis * B(Z-up) * changeBasis^-1.
      // Blender Rz * Ry * Rx. Basis vectors X -> X, Y -> -Z, Z -> Y.
      size.z=size.x*wide;pos.y-=.015*size.y;
      rotation.multiply(rq.setFromEuler(eul.set(rx,0,-ry,'ZYX')));
      const M=new T.Matrix4().compose(pos,rotation,size);
      const [near,far,w]=species(k),r=.514*Math.max(size.x,size.y);
      plants.push({batch:b,i,h,m,key:k,M,r,near,far,w,id:plants.length,
        x:pos.x,y:pos.y+size.y*.537,z:pos.z,metric:0,level:0,score:0,detail:0});
    }
  }
  el.dataset.foliageStock=String(plants.length);
  if(plants.length!==4219)throw Error('Unexpected plant count');
  let dirty=true,lastOn=false,lastWest=false,lastSize=false;
  const lastP=new T.Vector3(),lastD=new T.Vector3(),dir=new T.Vector3();
  function animate(cam,enabled,west,force=false){
    up.copy(sun.position).sub(sun.target.position).normalize();
    const narrow=innerWidth<781||(navigator.deviceMemory&&navigator.deviceMemory<=4);
    at.copy(cam.position);cam.getWorldDirection(dir);
    const on=enabled&&at.y<58;
    if(!dirty&&!force&&on===lastOn&&west===lastWest&&lastSize===narrow){
      if(!on||lastP.distanceToSquared(at)<1.56&&lastD.dot(dir)>.911)return false;
    }
    dirty=false;lastOn=on;lastWest=west;lastSize=narrow;lastP.copy(at);lastD.copy(dir);
    for(const b of batches)b.picks.length=0;
    for(const d of defs.values())d.items.length=0;
    const local=[];
    let count=0,budget=narrow?1740000:3970000,high=0;
    if(on)for(const p of plants){
      if(!p.batch.zone.visible)continue;
      const x=p.x-at.x,y=p.y-at.y,z=p.z-at.z,l=Math.sqrt(x*x+y*y+z*z);
      if(l>p.far+p.r+4)continue;
      const ahead=(x*dir.x+y*dir.y+z*dir.z)/Math.max(.2,l);
      const d=Math.max(.23,l-p.r*.83);
      const mult=(ahead>.19||d<2.9||l<p.r*1.31)?1:(ahead>-.39?.725:.435);
      const hold=p.level>0?1.105:1;
      const cutoff=p.far*mult*hold*(narrow?.88:1.);
      if(d>cutoff)continue;
      p.metric=d/Math.max(.7,p.near*mult);
      p.score=(d+1.7)/(p.w*(p.r*.294+1)*mult*hold);
      p.detail=p.metric<(p.level===1?1.064:.99)&&p.h!==p.m;
      local.push(p);
    }
    local.sort((a,b)=>a.score-b.score);
    for(const p of plants)p.level=0;
    let first=0;
    for(const p of local){
      // A first pass for the medium meshes avoids single large trees taking
      // the entire budget on a narrow phone.
      if(count+p.m.f>budget*.805)continue;
      p.level=2;
      count+=p.m.f;first++;
    }
    for(const p of local){
      if(!p.level)continue;
      if(p.detail&&count+(p.h.f-p.m.f)<=budget){
        p.level=1;count+=p.h.f-p.m.f;high++;
      }
      (p.level===1?p.h:p.m).items.push(p);
      p.batch.picks.push(p.i);
    }
    let changed=false;
    for(const b of batches){
      const ids=b.picks.sort((a,b)=>a-b);
      let signature=ids.join(',');
      if(signature===b.old)continue;
      b.old=signature;changed=true;b.lost.fill(0);
      for(const i of ids)b.lost[i]=1;
      for(const m of b.list){
        let j=0;
        for(let i=0;i<b.n;i++)if(!b.lost[i]){
          m.instanceMatrix.array.set(b.data.subarray(16*i,16*i+16),16*j++);
        }
        m.count=j;m.instanceMatrix.needsUpdate=true;
      }
    }
    for(const d of defs.values()){
      d.items.sort((a,b)=>a.id-b.id);
      const mark=d.items.map(p=>p.id).join(',');
      if(mark===d.last)continue;
      d.last=mark;changed=true;
      const n=d.items.length;
      if(!n){
        if(d.mesh)d.mesh.visible=false;
        continue;
      }
      if(!d.mesh){
        const g=geometry(d);
        // Single draw call per species and detail level. Reuse the existing
        // geometry, material and GPU buffer after a user teleports.
        const capacity=plants.reduce((q,p)=>q+(p.h===d||p.m===d?1:0),0);
        d.mesh=new T.InstancedMesh(g,material,capacity);
        d.mesh.name='植栽 / '+d.key;
        d.mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
        d.mesh.castShadow=d.mesh.receiveShadow=true;
        pool.add(d.mesh);
      }
      const ob=d.mesh;
      ob.visible=true;ob.count=n;
      for(let i=0;i<n;i++)ob.setMatrixAt(i,d.items[i].M);
      ob.instanceMatrix.needsUpdate=true;ob.computeBoundingSphere();
    }
    pool.visible=first>0;
    el.dataset.foliage=[first,high,count].join(' ');
    return changed;
  }
  return animate;
}
