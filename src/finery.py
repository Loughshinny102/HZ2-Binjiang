"""Close-focus leaf surfaces for the high-resolution plates.
The master already stores a folded 5 by 3 control net for every blade.
Preserve the net's endpoints and stem attachment and refine in memory.
"""
import math,random
import numpy as np
import bpy

def venation():
    # A curved main vein, alternating arched side veins and much finer reticulation.
    # The UV coordinates measure position along the leaf, not distance in world space.
    w=384;h=896
    y,x=np.mgrid[:h,:w].astype('f4');x=(x+.5)/w*2-1;y=(y+.5)/h
    x+=.008*np.sin(18.35*y)+.006*np.sin(22.84*y)
    r=abs(x)
    vein=np.exp(-np.square(x/(.034-.027*y)))
    q=(y-.215*r**1.5-.057*r-.031*np.sin(1.76*r)-.028*(x<0)+.0047*np.sin(13.5*x+y*24))*(8.45+.394*y)
    delta=abs(q-q.round())
    vein+=np.exp(-np.square(delta/(.017+.018*(1-r))))*(.59-.27*r)
    a=28.*q+x*40.31+.872*np.sin(5.77*x+99.41*y)
    b=18.13*q-x*38.115-.571*np.sin(455.44*y)
    fil=np.maximum(0,np.cos(a)*np.cos(b))**3
    fine=np.random.default_rng(700).normal(.0,.063,r.shape).astype('f4')
    cell=.14*np.sin(18.6*y+17.9*x)*np.cos(10*x-52.5*y)+.11*np.sin(68*x+32*y)*np.cos(33*x+114*y)
    ivory=np.clip(.66*vein+.12*fil+.57*cell+.47*fine,.0,1.)
    rgb=np.stack([ivory,np.clip(.421+cell+fine+.176*fil+.22*vein,0,1),np.clip(vein*.57+.13*fil+.055*cell+.31*fine+.31,.0,1.),np.ones_like(vein)],-1).astype('f4')
    im=bpy.data.images.new('叶脉 · 长轴展开',width=w,height=h,alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(rgb.ravel());im.update()
    return im
def blade_shader(original,image):
    m=original.copy();m.name='近景 · '+m.name
    nt=m.node_tree;link=nt.links.new
    def create(t,x,y):
        n=nt.nodes.new('ShaderNode'+t);n.location=x,y
        return n
    p=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED')
    b=p.inputs['Base Color'].links[0].from_socket
    uv=create('TexCoord',-1300,-1351)
    im=create('TexImage',-1100,-1351);im.image=image;link(uv.outputs['UV'],im.inputs[0]);im.extension='EXTEND'
    sep=create('SeparateColor',-788,-1351);link(im.outputs[0],sep.inputs[0])
    random0=create('NewGeometry',-1300,-1795)
    tone=create('ValToRGB',-800,-1730)
    tone.color_ramp.elements[0].color=(.36,.404,.29,1.)
    tone.color_ramp.elements[1].color=(1.216,1.038,1.027,1.)
    tone.color_ramp.elements[0].position=.034;tone.color_ramp.elements[1].position=.952
    link(random0.outputs['Random Per Island'],tone.inputs[0])
    mult=create('MixRGB',-447,-1157);mult.blend_type='MULTIPLY';mult.inputs[0].default_value=.86
    link(b,mult.inputs[1]);link(tone.outputs[0],mult.inputs[2])
    varnish=create('MixRGB',-287,-1387);varnish.blend_type='SCREEN'
    varnish.inputs[2].default_value=(.267,.197,.066,1.)
    link(sep.outputs[0],varnish.inputs[0]);link(mult.outputs[0],varnish.inputs[1])
    link(varnish.outputs[0],p.inputs['Base Color']);link(varnish.outputs[0],p.inputs['Emission Color'])
    for q in nt.nodes:
        if q.type=='BSDF_TRANSLUCENT':link(varnish.outputs[0],q.inputs['Color'])
    p.inputs['Emission Strength'].default_value=.022
    p.inputs['Specular IOR Level'].default_value=.337
    p.inputs['Coat Weight'].default_value=.116;p.inputs['Coat Roughness'].default_value=.253
    b0=p.inputs['Normal'].links[0].from_socket
    b0.node.inputs['Distance'].default_value=.00153
    bump=create('Bump',81,-1377);bump.inputs['Strength'].default_value=.37;bump.inputs['Distance'].default_value=.000391
    link(b0,bump.inputs['Normal']);link(sep.outputs[2],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
    gloss=create('MapRange',71,-1547);gloss.inputs[3].default_value=.246;gloss.inputs[4].default_value=.521
    link(sep.outputs[1],gloss.inputs[0]);link(gloss.outputs[0],p.inputs['Roughness'])
    return m

def blade_geometry(mesh,image):
    def read(seq,name,typ,n=1):
        a=np.empty(len(seq)*n,typ);seq.foreach_get(name,a)
        return a.reshape(-1,n) if n>1 else a
    v=read(mesh.vertices,'co','f4',3)
    f=read(mesh.loops,'vertex_index','i4').reshape(-1,4)
    mi=read(mesh.polygons,'material_index','i4')
    leaf=np.array(['leaf'in mat.name for mat in mesh.materials])[mi]
    lf=f[leaf].reshape(-1,8,4)
    assert np.all(lf[:,7,2]-lf[:,0,0]==14)
    count=len(lf)
    base=v[lf[:,0,0,None]+np.arange(15)[None]].reshape(count,5,3,3)
    nv,nu=12,4
    lengths=np.linspace(0.,4.,nv+1,dtype='f4')
    m=np.linspace(-1.,1.,nu+1,dtype='f4')
    rng=np.random.default_rng(58802)
    phase=rng.uniform(0,math.tau,count).astype('f4')[:,None]
    pos=np.empty((count,nv+1,nu+1,3),dtype='f4')
    for iy,y in enumerate(lengths):
        i=min(int(y),3);t=y-i
        a,b,c,d=base[:,max(0,i-1)],base[:,i],base[:,i+1],base[:,min(i+2,4)]
        ring=.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-3*c+d-a)*t*t*t)
        centre=ring[:,1]
        hw=np.linalg.norm(ring[:,2]-ring[:,0],axis=-1,keepdims=True)*.5
        lateral=(ring[:,2]-ring[:,0])*.5
        cv=(ring[:,0]+ring[:,2])*.5-centre
        tangent=c[:,1]-b[:,1]
        normal=np.cross(tangent,lateral);normal/=np.maximum(1e-9,np.linalg.norm(normal,axis=-1,keepdims=True))
        for j,x in enumerate(m):
            scroll=np.sin(phase*1.342+x*3.581+17.11*iy/nv)
            serrate=1.+.029*np.cos(phase+16.447*iy/nv)*abs(x)+(.017 if iy%2 else -.009)
            pt=centre+lateral*serrate*x+cv*(.4*abs(x)+.6*x*x)
            curl=hw*(.116*scroll*abs(x)**1.5+.165*x*x-.017*(1-abs(x)))*math.sin(math.pi*iy/nv)
            pos[:,iy,j]=pt+normal*curl
    # Preserve stems, bark and their original UV-independent material indices.
    keep,rev=np.unique(f[~leaf].reshape(-1),return_inverse=True)
    verts=np.concatenate([v[keep],pos.reshape(-1,3)],axis=0)
    ids=np.arange(nv*(nu+1),dtype='i4')
    grid=ids[ids%(nu+1)!=nu]
    idx=grid[:,None]+np.array([0,nu+1,nu+2,1],'i4')
    n=(nv+1)*(nu+1)
    faces=np.concatenate([rev.reshape(-1,4),((np.arange(count,dtype='i4')[:,None,None]*n+len(keep))+idx[None]).reshape(-1,4)]).astype('i4')
    indices=np.concatenate([mi[~leaf],np.repeat(mi[leaf][::8],len(idx))])
    out=bpy.data.meshes.new(mesh.name+' · 叶纹')
    for mat in mesh.materials:out.materials.append(blade_shader(mat,image) if 'leaf' in mat.name else mat)
    out.vertices.add(len(verts));out.vertices.foreach_set('co',verts.ravel())
    out.loops.add(faces.size);out.loops.foreach_set('vertex_index',faces.ravel())
    out.polygons.add(len(faces));out.polygons.foreach_set('loop_start',np.arange(len(faces),dtype='i4')*4)
    out.polygons.foreach_set('material_index',indices);out.polygons.foreach_set('use_smooth',np.ones(len(faces),'?'))
    out.update(calc_edges=True)
    uv=out.uv_layers.new(name='叶形')
    tmp=np.zeros((len(faces),4,2),'f4')
    uvpat=np.stack([(idx%(nu+1))/nu,(idx//(nu+1))/nv],axis=-1)
    tmp[len(rev)//4:]=np.tile(uvpat,(count,1,1))
    uv.data.foreach_set('uv',tmp.ravel());out.update()
    return out

def finish_greenery(scene,shot):
    # Only the very nearest instances get the denser surfaces. A single refined
    # mesh is shared by all stems of one species. No change to population or size.
    if shot not in ('lakepath','reflect','hero','gilt'):return
    typ='redtip' if shot in ('lakepath','reflect') else 'privet'
    all_trees=[o for o in scene.objects if o.name.split('.')[0]==typ and o.type=='MESH' and o.data.name.startswith('四季 · ')]
    close=[o for o in all_trees if (scene.camera.location-o.location).xy.length<6.43]
    if not close:raise ValueError(typ)
    base=close[0].data
    product=blade_geometry(base,venation())
    for o in close:o.data=product
    print('STUDIO greenery',typ,len(close),'placements',len(product.polygons),'faces',flush=True)

