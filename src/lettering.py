"""Stone panels and true recessed calligraphy. The source for the outlines is
Huandy618's CC0 photograph, 2025-02-24. The rendering does not use a photo texture."""
from geom import *
H=2.84;W=4.34;RAKE=.116;COURSE=.778
def recover():
    import cv2
    # Frozen calibration for this CC0 photo, on its 1280 x 960 review plane.
    # These are the two top corners of the stone and the two ends of its
    # second horizontal joint, clockwise from the upper left. The reference
    # quadrilateral was recovered from the original panel registration.
    # Keep it independent of subsequent multi-view camera refinements.
    src=[[327.821777,509.982422],[1027.820923,523.396057],
         [1039.260010,647.344910],[318.823303,646.469177]]
    M=cv2.getPerspectiveTransform(np.float32(src),np.float32([[-W,H],[W,H],[W,H-2*COURSE],[-W,H-2*COURSE]]))
    im=cv2.imdecode(np.fromfile(ROOT/'references/gate2025.jpg',dtype=np.uint8),1)
    s=im.shape[1]/1280.
    Y,X=int(528*s),int(328*s)
    b0,g,r=im[Y:int(700*s),X:int(1015*s)].astype('float32').transpose(2,0,1)
    x,y=np.meshgrid((np.arange(g.shape[1])+X)/s,(np.arange(g.shape[0])+Y)/s)
    body=(g-r>4)&((b0-r>0)|(x>940)|((x>812)&(y>648)))&(g<185)&(r<164)&(y>549)&(x>348)&(x<1009)&((y<641)|((y>648)&(y<678)&(x>816)&(x<917)))
    mask=cv2.morphologyEx(body.astype('uint8'),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
    def trace(a,offset,pixel_scale,press):
        contours,hier=cv2.findContours(a,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
        def ring(idx):
            c=cv2.approxPolyDP(contours[idx],.68 if press else 1.06,True).reshape(-1,2)
            return cv2.perspectiveTransform(np.float32(((c/pixel_scale+offset)/s).reshape(1,-1,2)),M)[0]
        polys=[]
        for i,c in enumerate(contours):
            if hier[0,i,3]!=-1 or cv2.contourArea(c)<(40 if not press else 72):continue
            outer=ring(i)
            if len(outer)<3:continue
            holes=[ring(k)for k in range(len(contours))if hier[0,k,3]==i and cv2.contourArea(contours[k])>23 and len(ring(k))>=3]
            p=Polygon(outer,holes).buffer(0).buffer(.0013 if press else .0016,quad_segs=3).simplify(.0008 if press else .00155)
            for poly in multi(p):
                if poly.area>(.000045 if press else .00043):polys.append(sh.geometry.mapping(poly))
        return polys
    relief=trace(mask,np.array([X,Y]),1.,False)
    srgb=im[2352:2432,3340:3418].astype('float32')
    bb,gg,rr=cv2.resize(srgb,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC).transpose(2,0,1)
    red=((rr-gg>23)&(gg<105)&(rr<163)).astype('uint8')
    red=cv2.morphologyEx(red,cv2.MORPH_CLOSE,np.ones((4,4),np.uint8))
    seal=trace(red,np.array([3340,2352]),4.,True)
    data={'script':relief,'seal':seal}
    (ROOT/'assets/gate_outlines.json').write_text(json.dumps(data,separators=(',',':')),'utf8')
    print('Calligraphic outlines and seal',len(relief),len(seal))
def panel_3d(x,z,d=0.):return x,RAKE*(z-H)+d,z
def front(geom,depth,mat,back=False):
    for p in multi(geom):
        if p.area<1.e-10:continue
        vs=[];fs=[];idx={}
        def vertex(a,b):
            if (a,b) not in idx:
                idx[a,b]=len(vs);vs.append(panel_3d(a,b,depth))
            return idx[a,b]
        for t in sh.constrained_delaunay_triangles(p).geoms:
            pts=list(t.exterior.coords)[:-1]
            if bool(t.exterior.is_ccw)==back:pts=pts[::-1]
            fs.append(tuple(vertex(*v)for v in pts))
        if fs:mesh(vs,fs,mat)
def cut_walls(geom,d,mat):
    for p in multi(geom):
        p=orient(p)
        for loop in (p.exterior,*p.interiors):
            for a,b in pairwise(loop.coords):
                if a!=b:Q(panel_3d(*a),panel_3d(*b),panel_3d(*b,d),panel_3d(*a,d),mat)
def inscription(group):
    data=json.loads((ROOT/'assets/gate_outlines.json').read_text('utf8'))
    strokes=unary_union([sh.geometry.shape(d)for d in data['script']])
    mark=unary_union([sh.geometry.shape(d)for d in data['seal']])
    shape=strokes.union(mark)
    part(group,'校名石 · 错缝花岗石面板')
    # The top course starts with a half-width stone and the next with a full one.
    rects=[];step=W/3
    for row in range(4):
        zi=max(.064,H-(row+1)*COURSE);za=H-row*COURSE
        for i in range(7):
            xa=-W+step*i-(step*.5 if row%2==0 else 0.)
            x1,x2=max(-W,xa),min(W,xa+step)
            if x1+.018>x2:continue
            panel=rect(x1+.0035,zi+.0035,x2-.0035,za-.0035)
            rects.append(panel)
            front(panel.difference(shape),0,'granite')
    glass=rect(-W,.064,W,H)
    joints=glass.difference(unary_union(rects)).difference(shape)
    front(joints,0.,'grout')
    for a,b in pairwise(orient(glass).exterior.coords):
        Q(panel_3d(*b),panel_3d(*a),(a[0],1.08,a[1]),(b[0],1.08,b[1]),'granite')
    part(group,'苏步青题字 · 阴刻笔画与名章')
    for geom,mat,drop in ((strokes,'scriptPaint',.019),(mark,'seal',.003)):
        cut_walls(geom,drop,mat)
        front(geom,drop,mat)
if __name__=='__main__':recover()
