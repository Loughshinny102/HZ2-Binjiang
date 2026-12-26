"""Earlier athletics-ground dressing for the seven fitted reference views only.
Call dress(scene, id) after season.early_courts hides the later structure.
All coordinates in metres. See the accompanying survey note for source limits.
"""
from math import cos, sin, tan, radians, pi, hypot, ceil

VIEWS=('flightfit','westfit','northa','northfield','northcourt','northline','swfront')
PREFIX='影像对照 · 旧操场 · '
GROUND=.079

class Part:
    """One batched mesh with metre-scale, face-aligned UVs for the original HZ materials."""
    def __init__(self,name,bevel=0.):
        self.name=PREFIX+name
        self.bevel=bevel
        self.v=[];self.f=[];self.slots=[];self.uv=[];self.keys=[]
    def face(self,indices,kind):
        if kind not in self.keys:self.keys.append(kind)
        self.f.append(tuple(indices))
        self.slots.append(self.keys.index(kind))
        p,q,r=(self.v[k] for k in indices[:3])
        a,b,c=(q[i]-p[i] for i in range(3))
        d,e,f=(r[i]-p[i] for i in range(3))
        nx,ny,nz=b*f-c*e,c*d-a*f,a*e-b*d
        run=hypot(nx,ny)
        u,v=(1.,0.) if run<1.e-10 else (-ny/run,nx/run)
        for k in indices:
            x,y,z=self.v[k]
            self.uv.extend((x*u+y*v, y if run<1.e-10 else z))
    def slab(self,xy,z0,z1,kind,top=None):
        if z1<=z0:raise ValueError('Invalid ground or building level')
        j=len(self.v);n=len(xy)
        self.v.extend((x,y,z) for z in (z0,z1) for x,y in xy)
        self.face(tuple(range(j+n-1,j-1,-1)),kind)
        self.face(tuple(range(j+n,j+2*n)),top or kind)
        for i in range(n):
            a,b=j+i,j+(i+1)%n
            self.face((a,b,b+n,a+n),kind)
    def box(self,x0,x1,y0,y1,z0,z1,kind,top=None):
        if x1<=x0 or y1<=y0:raise ValueError('Invalid footprint')
        self.slab(((x0,y0),(x1,y0),(x1,y1),(x0,y1)),z0,z1,kind,top)
    def post(self,x,y,r,z0,z1,kind,n=12):
        a=tuple((x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n)) for i in range(n))
        self.slab(a,z0,z1,kind)
    def attach(self,scene):
        import bpy
        import numpy as np
        mats=[bpy.data.materials['HZ · '+k] for k in self.keys]
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.v,[],self.f)
        for m in mats:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',np.asarray(self.slots,dtype=np.int32))
        uv=mesh.uv_layers.new(name='米制表面')
        uv.data.foreach_set('uv',np.asarray(self.uv,dtype=np.float32))
        mesh.update()
        obj=bpy.data.objects.new(self.name,mesh)
        scene.collection.objects.link(obj)
        if self.bevel:
            mod=obj.modifiers.new('收边','BEVEL')
            mod.width=self.bevel
            mod.segments=2
            mod.harden_normals=True
        return obj

def verge():
    p=Part('草地与场边')
    # Current paved apron is at .052. The runner's edge rotates .30 degrees
    # with sports.field(). Stay 3 cm west of the track and south of the drive.
    a=radians(.30)
    # The contractor's aerial shows a second grass island immediately west
    # of the jump lane. It has disappeared in the newer track-level reference.
    patch=[(-4.897,57.82),(-25.741,57.82),(-25.88,58.381),(-9.111,69.941),
           (-8.561,69.879),(-5.98,65.569),(-5.011,61.85)]
    patch.reverse()
    p.slab([(168.72+x*cos(a)-y*sin(a),102.48+x*sin(a)+y*cos(a)) for x,y in patch],.146,.157,'turf','field')
    def rim(y):
        return 168.72-(120./pi-.30+8*1.22+1.89)/cos(a)-(y-102.48)*tan(a)-.03
    y0,y1=87.78,156.61
    p.slab(((105.59,y0),(rim(y0),y0),(rim(y1),y1),(105.59,y1)),.052,GROUND,'soil','turf')
    # Green safety apron starts *outside* the original court at 104.81.
    p.box(104.827,105.394,66.04,155.48,.052,.132,'concrete','sportgreen')
    p.box(105.395,105.586,66.04,155.48,.052,.156,'concrete','steps')
    # Red upright and access plate visible on both contractor photographs.
    x,y=112.92,91.06
    p.box(x-.19,x+.37,y-.19,y+.22,GROUND,.094,'steps')
    p.post(x,y,.135,.094,.148,'iron')
    p.post(x,y,.106,.148,.645,'flagRed')
    p.post(x,y,.132,.637,.692,'umbrella')
    p.post(x,y,.104,.692,.761,'flagRed')
    p.box(x-.154,x+.154,y-.052,y+.052,.422,.532,'umbrella')
    return p

def podium(contractor):
    p=Part('矮台',.009)
    # Red finish on the contractor plate. The virtual tour has a pale deck and red sides.
    deck='flagRed' if contractor else 'offwhite'
    side='umbrella'
    p.box(110.51,116.81,97.93,112.96,GROUND,.739,side)
    p.box(110.494,116.826,97.912,112.978,.739,.789,side,deck)
    for j in range(2):
        edge=116.81+.32*j
        p.box(edge,edge+.32,104.91,107.49,GROUND,.55-.235*j,side,deck)
    return p

def mesh_fence():
    p=Part('球场东沿围网')
    # The retained short fence ends at y=65.81. Keep the gate interval open.
    x=105.49
    marks=[66.10]+[67.40+3.*i for i in range(30)]+[155.41]
    for y in marks:
        p.box(x-.035,x+.035,y-.034,y+.034,.156,2.656,'darkmetal')
        p.box(x-.043,x+.043,y-.041,y+.041,2.656,2.684,'gun')
    for z in (.251,2.618):
        p.box(x-.026,x+.026,marks[0],marks[-1],z-.024,z+.024,'darkmetal')
    # Very fine open diamond mesh, clipped at both rails. Two-sided strips
    # interweave on distinct planes and preserve visibility through the fence.
    z0,z1=.268,2.599
    y0,y1=marks[0],marks[-1]
    pitch=.137
    for sign in (-1,1):
        xp=x+.003*sign
        for i in range(ceil((y1-y0+z1-z0)/pitch)):
            base=y0-(z1-z0 if sign>0 else 0)+i*pitch
            u,w=sorted(((y0-base)*sign,(y1-base)*sign))
            b,e=max(0.,u),min(z1-z0,w)
            if e-b<.02:continue
            s=len(p.v)
            for h,delta in ((b,-.0045),(b,.0045),(e,.0045),(e,-.0045)):
                p.v.append((xp,base+sign*h+delta,z0+h))
            p.face((s,s+1,s+2,s+3),'sportgreen' if sign>0 else 'teal')
    return p

def service_room():
    p=Part('场边小房')
    # Two connected cream-coloured volumes. Window count and high louvres
    # are checked on the basketball-court panorama, not inferred from a roof.
    a,b=110.93,114.39
    south,joint,north=129.68,134.58,139.40
    low,high=3.055,4.375
    # One continuous base keeps the shared wall internal.
    p.box(a,b,south,north,GROUND,.228,'stone')
    p.box(a,b,south,north,.228,low-.17,'limestone')
    p.box(a,b,joint,north,low-.17,high-.052,'limestone')
    # Recessed south roof and a shallow parapet.
    p.box(a+.105,b-.105,south+.106,joint,low-.17,low-.141,'flat')
    p.box(a,b,south,south+.106,low-.17,low,'stoneCap')
    for x in (a,b-.105):
        p.box(x,x+.105,south+.106,joint,low-.17,low,'stoneCap')
    p.box(a,b,joint,north,high-.052,high,'roofedge','flat')
    # Stone-cladding joints on exterior faces only.
    for z in (.87,1.53,2.19,2.85,3.51,4.17):
        start=south if z<low-.17 else joint
        for x in (a-.003,b+.003):
            p.box(x-.004,x+.004,start,north,z-.009,z+.009,'grout')
        for y in ((south-.004,north+.004) if start==south else (north+.004,)):
            p.box(a,b,y-.004,y+.004,z-.009,z+.009,'grout')
    for i in range(1,8):
        y=south+(joint-south)*i/4 if i<5 else joint+(north-joint)*(i-4)/4
        h=low-.17 if i<4 else high-.055
        for x in (a-.004,b+.004):
            p.box(x-.004,x+.004,y-.009,y+.009,.228,h,'grout')
    for x in (a+(b-a)/3,a+2*(b-a)/3):
        for y,h in ((south-.004,low-.17),(north+.004,high-.055)):
            p.box(x-.009,x+.009,y-.004,y+.004,.228,h,'grout')
    # The western view shows three low slots, then a pair of high grilles.
    for y in (135.39,136.61,137.83):
        p.box(a-.02,a-.009,y-.244,y+.244,1.016,2.257,'iron')
        p.box(a-.024,a-.02,y-.212,y+.212,1.058,2.215,'glassTint')
    for y in (135.825,138.117):
        p.box(a-.024,a-.009,y-.925,y+.925,3.133,4.079,'inside')
        for i in range(10):
            z=3.179+i*.092
            p.box(a-.044,a-.024,y-.906,y+.906,z,z+.034,'louver')
    p.box(a+.226,b-.226,joint-.023,joint-.002,3.13,4.063,'inside')
    for i in range(10):
        z=3.156+i*.09
        p.box(a+.244,b-.244,joint-.039,joint-.023,z,z+.033,'louver')
    # Dark rainwater leaders on the eastern facade and two small roof outlets.
    for y,h in ((south+.23,low),(joint-.14,low),(north-.15,high)):
        p.post(b+.053,y,.041,GROUND,h-.025,'gun',8)
        p.box(b-.009,b+.087,y-.046,y+.046,h-.116,h-.037,'gun')
    for y,h in ((south+.40,low-.141),(north-.39,high)):
        p.post(b-.352,y,.147,h,h+.137,'darkmetal')
        p.post(b-.352,y,.181,h+.137,h+.168,'gun')
    return p

def layout(id):
    if id not in VIEWS:
        raise ValueError('This structure belongs only to the historical comparison plates')
    return [verge(),podium(id=='northline'),mesh_fence(),service_room()]

def dress(scene,id):
    """Transient additions only. Do not edit or relabel the source structure."""
    if id not in VIEWS:return []
    parts=layout(id)
    if any(obj.name.startswith(PREFIX) for obj in scene.objects):
        raise ValueError('The earlier athletics structures are already present')
    result=[p.attach(scene) for p in parts]
    print('STUDIO earlier courts',id,len(result),'meshes',sum(len(p.f) for p in parts),'faces',flush=True)
    from early_baskets import dress as place_baskets
    from field_daylight import apply
    result+=place_baskets(scene,id)
    apply(scene,id)
    return result

