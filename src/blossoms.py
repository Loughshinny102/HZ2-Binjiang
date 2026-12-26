"""Detailed flower study. Uses the actual twig and bud positions in the packed cherry trees."""
from math import sin,cos,pi,tau
import bpy
from mathutils import Vector
import random,math
import numpy as np
from snowfield import geometry,solid

def flower_surface(name,ton,glow=.18):
    m=solid(name,ton,glow)
    nt=m.node_tree;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    shader=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Roughness'].default_value=.427
    shader.inputs['Coat Weight'].default_value=.083
    shader.inputs['Sheen Weight'].default_value=.124
    tra=nt.nodes.new('ShaderNodeBsdfTranslucent');tra.inputs['Color'].default_value=(*ton,1.)
    mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.318
    link=nt.links.new
    link(shader.outputs[0],mix.inputs[1]);link(tra.outputs[0],mix.inputs[2]);link(mix.outputs[0],out.inputs[0])
    return m

def branch(scene):
    (a,b),target,sign,dist,lens,deg,ev=((-69.77,82.79),(-59.77,105.4,2.1),1,1.66,68.,23,.294)
    ob=min((o for o in scene.objects if o.name.split('.')[0]=='cherry'),key=lambda c:(c.location.x-a)**2+(c.location.y-b)**2)
    assert math.hypot(ob.location.x-a,ob.location.y-b)<.05
    mesh=ob.data=ob.data.copy()
    verts=np.empty(3*len(mesh.vertices),'f4');mesh.vertices.foreach_get('co',verts)
    loops=np.empty(len(mesh.loops),'i4');mesh.loops.foreach_get('vertex_index',loops)
    ind=np.empty(len(mesh.polygons),'i4');mesh.polygons.foreach_get('material_index',ind)
    petals=[i for i,m in enumerate(mesh.materials) if any(s in m.name for s in ('petal4','petal2'))]
    f=loops.reshape(-1,4)[np.isin(ind,petals)].reshape(-1,5,4)
    assert len(f)>5000
    bpy.context.view_layer.update()
    world=np.array(ob.matrix_basis);v=verts.reshape(-1,3)
    pts=v[f[:,0,0]]@world[:3,:3].T+world[:3,-1]
    assert np.linalg.norm(pts.mean(0)[:2]-[a,b])<1.2,(pts.mean(0),a,b)
    look=np.array(target,'f8')
    centre=np.array(ob.location);centre[2]+=2.73
    aim=look-centre;aim=aim/np.linalg.norm(aim)
    right=np.cross(aim,[0,0,1]);right=right/np.linalg.norm(right)
    flags=(pts-centre)@(sign*right+.297*aim+[0,0,-.14])
    ix=np.argmax(flags)
    near=pts[ix]
    # The camera is on the tangent of the existing canopy. Frame a cluster to
    # one side while keeping the architecture and pond behind it in sight.
    ray=(look-near)/np.linalg.norm(look-near);right=np.cross(ray,[0.,0.,1.]);right/=np.linalg.norm(right)
    up=np.cross(right,ray)
    size=dist*36/lens
    pos=near-dist*ray+right*(sign*size*.094)+up*size*.084
    p0=pos+dist*ray
    cam=scene.camera;cam.location=Vector(pos)
    cam.rotation_euler=Vector(ray).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;cam.data.shift_y=0.
    focus=cam.data.dof;focus.use_dof=True;focus.focus_distance=dist;focus.aperture_fstop=8.7;focus.aperture_blades=9
    focus.aperture_fstop={-32:5.46,-128:6.42,18:11.34}.get(deg,8.7)
    w=scene.world=scene.world.copy()
    rot=next(n for n in w.node_tree.nodes if n.bl_idname=='ShaderNodeVectorRotate')
    rot.inputs['Angle'].default_value=math.radians(-35.-deg);scene.view_settings.exposure=ev
    # Replace only florets near the plane of focus. Keep their original origins and scale.
    delta=pts-p0
    valid=(abs(delta@right)<size*.649)&(abs(delta@up)<size*.389)&(abs(delta@ray)<1.27)
    ids=np.where(valid)[0]
    if not len(ids):raise ValueError('Missing focal flowers')
    if len(ids)>620:ids=ids[np.argsort(np.sum(delta[ids]**2,axis=1))[:620]]
    ring=v[f[ids,:,2]]@world[:3,:3].T+world[:3,-1]-pts[ids,None,:]
    radii=np.mean(np.linalg.norm(ring,axis=-1),axis=1)
    # Derive petioles and the blossom junctions from the original ordered branch mesh.
    faces0=loops.reshape(-1,4)
    wood=np.flatnonzero(ind==0)
    blades=np.flatnonzero(~np.isin(ind,[0,*petals])).reshape(-1,8)
    start=blades[:,0];v0=faces0[start,0]
    xp=v.copy()@world[:3,:3].T+world[:3,-1]
    roots=xp[v0+1]
    K=roots-p0
    leaf_ids=np.flatnonzero((abs(K@right)<size*.831)&(abs(K@up)<size*.52)&(abs(K@ray)<1.277))
    connections=np.searchsorted(wood,start,'left')-1
    assert np.all((wood[connections]-wood[connections-3])==3)
    ends=faces0[wood[connections[:,None]-np.arange(4)],3]
    joins=xp[ends].mean(1)
    pet_ids=np.flatnonzero(np.isin(ind,petals))[::5]
    lastblade=np.searchsorted(start,pet_ids)-1
    assert np.all(lastblade>=0)
    leaf_ids=np.union1d(leaf_ids,lastblade[ids])
    for i in ids:v[f[i]]=v[f[i,0,0]]
    for i in leaf_ids:v[v0[i]:v0[i]+15]=v[v0[i]+1]
    mesh.vertices.foreach_set('co',verts);mesh.update()
    g=random.Random(801254)
    dots=[];faces=[];colors=[]
    def face(indices,shade):
        faces.append(indices);colors.append(shade)
    material=[flower_surface('春 · 花心',(.932,.221,.307),.067),flower_surface('春 · 内瓣',(.992,.579,.663)),
              flower_surface('春 · 透雪',(.99,.823,.772)),flower_surface('春 · 薄红',(.992,.704,.786)),
              solid('春 · 蕊丝',(1.,.736,.527),.204),solid('春 · 花药',(.982,.474,.05),.285)]
    material.extend([flower_surface('春 · 嫩叶',(.263,.363,.068),.02),
       flower_surface('春 · 叶尖',(.416,.449,.13),.027),
       flower_surface('春 · 叶背',(.194,.284,.067),.026),
       solid('春 · 新梢',(.153,.094,.026),.032),solid('春 · 叶脉',(.414,.489,.094),.051),
       solid('春 · 花萼',(.39,.092,.071),.085)])
    def stem(pa,pb,r,s,mi,seg=5):
        d=pb-pa
        if d.length<.00001:return
        d.normalize()
        u=d.orthogonal().normalized();v=d.cross(u)
        k=len(dots)
        for h in range(seg):
            off=u*cos(tau*h/seg)+v*sin(tau*h/seg)
            dots.extend([tuple(pa+r*off),tuple(pb+s*off)])
            a=k+2*h;b=k+2*((h+1)%seg)
            face((a,b,b+1,a+1),mi)
    def leaf(old,base):
        l=old.reshape(5,3,3)
        def smooth(t,c):
            q=min(3,int(4*t));f=4*t-q
            a,b,c0,d=l[max(0,q-1),c],l[q,c],l[q+1,c],l[min(q+2,4),c]
            return .5*((2*b)+(-a+c0)*f+(2*a-5*b+4*c0-d)*f*f+(-a+3*b-3*c0+d)*f*f*f)
        first=len(dots)
        # A tapered, shallowly folded, finely toothed leaf. Width and curvature
        # come from the five original cross sections, so it stays on the twig.
        n=26;count=5
        shade=g.choice([6,6,8,7,7])
        vein=[]
        for m in range(n+1):
            t=m/n
            center=smooth(t,1)
            # Keep some air between overlapping leaves at the tightest buds.
            for col in range(count):
                a=col*.5-1
                edge=smooth(t,2 if col>=2 else 0)
                q=center+(edge-center)*(abs(a)*(.897+(.071 if m%2 else .0)*a**2))
                q[2]+=.00062*sin(t*pi)*abs(a)**1.6
                dots.append(tuple(q))
                if col==2:vein.append(Vector(q))
            if m:
                for i in range(count-1):
                    j=first+(m-1)*count+i;face((j,j+count,j+count+1,j+1),shade)
        stem(Vector(base),vein[0],.00086,.00053,9)
        if len(leaf_ids)<370:
            for i in range(0,n-2,2):stem(vein[i],vein[i+2],.000369*(1-i/n),.000332*(1-i/n),10,4)
            for i in range(5,22,4):
                for side in (0,4):
                    last=Vector(dots[first+(i+3)*count+side])
                    stem(vein[i],vein[i].lerp(last,.836),.000119,.000032,10,3)
    def floret(pt,r,j):
        axis=Vector((g.uniform(-.52,.52),g.uniform(-.43,.43),.74))+Vector(-ray)*g.uniform(.16,1.06)
        axis.normalize()
        anchor=Vector(roots[lastblade[ids[j]]])
        stalk=pt-.23*r*axis
        stem(anchor,stalk,.00054,.000683,9)
        stem(stalk,pt+axis*r*.01,.000772,r*.134,11,7)
        e=axis.orthogonal().normalized();e2=axis.cross(e)
        phase=g.uniform(0,tau)
        typ=g.choice((2,2,2,2,2,3,3,1))
        for k in range(5):
            a=phase+tau*k/5+g.uniform(-.1,.1)
            along=e*cos(a)+e2*sin(a);across=axis.cross(along)
            length=r*g.uniform(.902,1.083)
            angle=g.uniform(.168,.543)
            base=len(dots)
            for m,(u,wd)in enumerate([(0,.013),(.177,.115),(.392,.256),(.608,.339),(.839,.286),(.97,.19),(.996,.075)]):
                for l in range(5):
                    t=(l-2)*.5
                    rate=u-(.089 if l==2 and m==6 else .049*t*t*u)
                    lift=length*(angle*u*u+.128*t*t*wd+.048*sin(5.73*u+a)*u+.084*t**2*u)
                    dots.append(tuple(pt+along*length*rate+across*r*(wd*t)+axis*lift))
                if m:
                    for l in range(4):
                        idx=base+5*(m-1)+l
                        face((idx,idx+5,idx+6,idx+1),0 if m==1 else 1 if m==2 else typ)
        for m in range(16):
            a=2.4*m+phase
            along=e*cos(a)+e2*sin(a)
            head=pt+along*g.uniform(.054,.303)*r+axis*g.uniform(.189,.381)*r
            across=axis.cross(along);idx=len(dots)
            for z,wa in ((pt,.012),(head,.009),(head+axis*.0143*r,.031),(head+axis*.046*r,.019)):
                for t in [0.,2.0944,4.18879]:
                    dots.append(tuple(z+(along*cos(t)+across*sin(t))*wa*r))
            for ring in (0,1,2):
                for l in range(3):
                    i=idx+ring*3+l;k=idx+ring*3+(l+1)%3;face((i,k,k+3,i+3),4 if ring==0 else 5)
            face((idx+9,idx+10,idx+11),5)
    for i,j in enumerate(ids):floret(Vector(pts[j]),min(.0262,max(.0139,float(radii[i])*1.094)),i)
    for i in leaf_ids:leaf(xp[v0[i]:v0[i]+15],joins[i])
    tree=geometry(scene.collection,'春枝 · 五瓣与花药',dots,faces,material[0])
    for m in material[1:]:tree.data.materials.append(m)
    tree.data.polygons.foreach_set('material_index',np.array(colors,dtype='i4'))
    tree.data.update()
    print('STUDIO branch',len(ids),'detailed blooms',len(leaf_ids),'leaves',pos.tolist(),p0.tolist(),flush=True)
