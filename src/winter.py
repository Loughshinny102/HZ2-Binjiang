"""Seasonal set dressing for the registered photographs only.

These independent details are created in memory, after loading a fresh master.
They do not appear in the spring stills or the 360s. The yellow temporary rails
are present on 24 February only, estimated from the open CC0 gate photograph.
"""
from math import pi, cos, sin, tau
import random
def setting(scene,index):
    if index==8:
        # Keep the map tree. In the 2021 winter view its crown is smaller and
        # the spring tulips have not emerged.
        for ob in scene.objects:
            if ob.type!='MESH':continue
            x,y,z=ob.location
            if ob.name.split('.')[0]=='tulip':ob.hide_render=True
            if abs(x-33.864)<.04 and abs(y-132.572)<.04 and ob.name.startswith('cam0'):
                ob.scale.x*=.31;ob.scale.y*=.36;ob.scale.z*=.63
        return
    if index not in (0,1,2,3,4,5):return
    import bpy
    from mathutils import Vector
    cache={}
    stem=['281A18','41292A','52232C','78523E','5B3236','462329']
    dormant=['67453F','925F39','544440','51403B','795D42','453824']
    dusk=['5A433B','784941','553D31','412F2D','8D6741','472637']
    winter=['4D5428','697135','998744','383F22','B88737','9C512B']
    gold=['8C752C','B89A36','BC8D24','565523','976919','9C512B']
    autumn=['76682C','888738','AE8B36','524425','BC8E25','A0572A']
    laurel=['344F19','587529','737F23','293C1B','809D2B','A06A2A']
    palm=['645D28','727332','918843','424625','AA8039','A15C31']
    def linear(code):
        return tuple((k/255.)**2.2 for k in bytes.fromhex(code))+(1.,)
    def ink(name,code,rough=.52,metal=0.):
        if name in cache:return cache[name]
        m=cache[name]=bpy.data.materials.new(name)
        m.use_nodes=True
        p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value=linear(code)
        p.inputs['Roughness'].default_value=rough
        p.inputs['Metallic'].default_value=metal
        return m
    def leaf(base,code):
        tag=base.name+' · '+code
        if tag in cache:return cache[tag]
        mat=cache[tag]=base.copy()
        mat.name=tag
        c=linear(code)
        for node in mat.node_tree.nodes:
            if node.type=='BSDF_PRINCIPLED':
                inp=node.inputs['Base Color']
                if inp.is_linked:
                    n=inp.links[0].from_node
                    if n.type=='MIX_RGB' and not n.inputs[1].is_linked:n.inputs[1].default_value=c
                    else:
                        mat.node_tree.links.remove(inp.links[0])
                        inp.default_value=c
                else:inp.default_value=c
                node.inputs['Emission Color'].default_value=c
                node.inputs['Emission Strength'].default_value=.089 if code in dormant else .047
            if node.type=='BSDF_TRANSLUCENT':node.inputs[0].default_value=c
        return mat
    variants={}
    for ob in list(scene.objects):
        if ob.type!='MESH' or ob.name.split('.')[0] not in ('cam0','cam1','cam2','cam3','tree','oak','platanus','redtip','privet','flowers'):continue
        x,y,z=ob.location
        if not (-86<x<62 and -.4<y<112):continue
        typ=ob.name.split('.')[0];clr=None
        if -2.1<x<10 and 2.9<y<6.16 and typ in ('privet','flowers') and index in (0,1,2):
            clr=dormant if index!=1 else winter
            if typ=='flowers':
                clr=dusk if index==0 else laurel if index==2 else dormant
                ob.scale.z*=.563 if index==2 else .743 if index==1 else .772
        elif typ.startswith('cam') or typ in ['platanus','tree','oak','redtip']:
            if index in (0,1,2):
                clr=(gold if index==0 and x>15 and y<22 else autumn if index==2 else winter)
                if x>16.2 and y<19:
                    ob.scale.z*=.744 if index==0 else .819
                    ob.scale.x*=.881;ob.scale.y*=.879
                elif 48<y<62:ob.scale.z*=.936
            elif index in (4,5):clr=laurel if y<61.3 else winter
            if index in (4,5) and abs(x-24.21)<.1 and abs(y-15.93)<.1:
                # The low limb above SC35 also casts a shadow to the north.
                ob.scale.x*=1.261;ob.scale.y*=1.30;ob.scale.z*=.80
        if clr is None:continue
        tag=(ob.data.name,tuple(clr))
        if tag not in variants:
            mesh=variants[tag]=ob.data.copy()
            for slot,mat in enumerate(mesh.materials):
                if not mat:continue
                name=mat.name.split(' · ')[-1]
                if name.startswith('leaf'):
                    i=int(name[4:] or 1)-1
                    new=leaf(mat,clr[i%len(clr)])
                elif name.startswith('petal'):
                    new=leaf(mat,(['9E2646','D91939','A01C32','FF7A21','CD184C'] if index==1 else ['713034','592C39','AF6641','94573B','863E32'])[int(name[5:] or 1)-1])
                else:continue
                mesh.materials[slot]=new
        ob.data=variants[tag]
    if index not in (0,2):return
    # Thin dormant vines cling to the granite in the two winter photographs.
    col=bpy.data.collections.new('南门 · 冬季对照')
    scene.collection.children.link(col)
    rng=random.Random(66)
    V=[];F=[];S=[];M=[]
    def obj(name,mats):
        d=bpy.data.meshes.new(name);d.from_pydata(V,[],F)
        for mat in mats:d.materials.append(mat)
        d.polygons.foreach_set('material_index',M)
        for f,s in zip(d.polygons,S):f.use_smooth=s
        d.update();ob=bpy.data.objects.new(name,d)
        col.objects.link(ob)
        for a in [V,F,S,M]:a.clear()
        return ob
    def face(ids,j,s=False):
        F.append(ids);M.append(j);S.append(s)
    def rod(A,B,r,m,n=5):
        a,b=Vector(A),Vector(B);token=b-a
        if token.length<.000001:return
        w=token.normalized()
        v=w.orthogonal().normalized();u=v.cross(w)
        base=len(V)
        for k in range(n):
            p=(u*cos(k*tau/n)+v*sin(k*tau/n))*r
            V.extend((a+p,b+p))
            i=base+k*2;j=base+((k+1)%n)*2
            face((i,j,j+1,i+1),m,True)
        if n>8:
            face(list(range(base+2*n-2,base-1,-2)),m)
            face(list(range(base+1,base+2*n,2)),m)
    def grow(x,y,z,angle,h,power):
        p=Vector((x,y,z));inc=h/14
        for j in range(14):
            theta=angle+rng.gauss(0,.34)
            u=inc*sin(theta);v=inc*cos(theta)
            y0=min(-.064,(z+v-2.84)*.116-rng.uniform(.028,.089))
            q=Vector((p.x+u,p.y*.66+y0*.34,p.z+v))
            if q.z>1.239 and -4.2<q.x<-3.13 and x< -3.661:q.x=max(-4.584,min(-4.078,q.x-.112))
            rod(p,q,(.0072 if power else .0033)*(1-.53*j/14),0)
            if power and j>1 and rng.random()<.54:
                grow(*tuple(q),theta+rng.choice([-1.,1.])*.89,rng.uniform(.112,.369),0)
            count=rng.choice([0,1,1,1,2]) if not power else 3
            for k in range(count):
                if q.z<.702:continue
                r=rng.uniform(.012,.047)
                o=p.lerp(q,rng.uniform(.19,.86))
                a=theta+rng.uniform(.44,1.78)*(-1 if (j+k)%2==0 else 1)
                e=Vector((r*sin(a),rng.uniform(-.027,.011),r*cos(a)))
                b=Vector((e.z,-.003,-e.x))*rng.uniform(.276,.58)
                ii=len(V)
                V.extend((o,o+.73*e+b,o+1.62*e,o+.74*e-b,o+e+Vector((0.,-.005,0.))))
                m=rng.randrange(1,6)
                for l in range(4):face((ii+4,ii+l,ii+(l+1)%4),m)
            p=q;z=p.z
    for x0,z0,n in [(-4.434,2.41,12),(-3.772,1.197,7),(-3.011,1.558,6),(-2.346,1.31,5),(-1.98,1.41,7),(-1.65,1.063,5),(-.408,1.16,4),(.084,1.29,6),(1.33,.954,4),(2.02,.827,2),(3.64,1.286,5),(4.316,2.31,15)]:
        for j in range(n):
            grow(x0+rng.uniform(-.16,.165),-.374,.41,rng.uniform(-.322,.331),rng.uniform(.46,1.07)*(z0-.356),1)
    ivy=obj('校名石 · 宿藤',[ink('枝蔓 '+str(i),k)for i,k in enumerate(stem)])
    ivy.location=(4.05,6.08,0.);ivy.rotation_euler.z=.85*pi/180
    if index!=0:return
    yellow=ink('反光漆 · 黄','FFAF0A',.23,.06);black=ink('反光漆 · 墨','282D30',.47,.13)
    lamp=next(n for n in yellow.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    lamp.inputs['Emission Color'].default_value=linear('FF8800')
    lamp.inputs['Emission Strength'].default_value=.293
    for x,y,s in [(.497,-.687,-1),(4.989,-.722,1)]:
        off=.021*s
        for i in range(5):
            p=x+s*(-.121+i*.411)
            rod((p,y,1.021),(p+.411*s,y,1.021),.073,0 if i%2==0 else 1,32)
        rod((x-.151,y,1.021),(x+.149,y,1.021),.078,0,32)
        for sy in (-1,1):
            a=Vector((x,y+.033*sy,.998));b=Vector((x,y+.446*sy,.059))
            rod(a,a.lerp(b,.357),.052,0,22)
            rod(a.lerp(b,.357),a.lerp(b,.64),.052,1,22)
            rod(a.lerp(b,.64),b,.052,0,22)
    obj('二月 · 临时栏架',[yellow,black])
