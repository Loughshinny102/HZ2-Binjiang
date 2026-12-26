"""Small independent crown meshes for the viewport and interactive model."""
from geom import *
def make():
    data={};spec={}
    for t in ['cam0','cam1','cam2','cherry','willow','platanus','conifer','palm','bamboo','hedge','shrub','redtip','flowers','grove','orange','oak']:
        rand.seed(1158+len(spec))
        U=rand.uniform; C=rand.choice
        GROUPS.clear();part('tree',t)
        if t in ['cam0','cam1','cam2','cherry','willow','platanus','orange','oak']:
            white=t not in ['cherry','willow','oak']
            z0=.172 if t=='cherry' else .292
            rod((0,0,-.012),(-.01,.01,z0*.52),.028,'barkWhite' if white else 'bark',7,.024)
            rod((-.01,.01,z0*.52),(.018,-.01,z0+.137),.024,'bark',7,.013)
            colors={'cherry':['petal2','petal4','petal4','leaf3'],'willow':['leaf2','leaf','willow'],'orange':['leaf5','leaf6','leaf5','leaf3'],'cam2':['leaf4','leaf2','leaf','leaf'],'cam1':['leaf','leaf4','leaf','leaf3','leaf2'],'platanus':['leaf','leaf3','leaf2','leaf2']}.get(t,['leaf','leaf2','leaf4'])
            for j in range(10):
                v=j/10;a=2.399*j;r=(1-v**2)**.7*U(.243,.385)
                x,y,z=r*cos(a),r*sin(a),.492+.317*v+U(-.039,.036)
                mid=(x*.54,y*.54,z0+.063+v*.14)
                rod((0,0,z0),mid,.016,'bark',5,.011)
                rod(mid,(x,y,z),.011,'bark',5,.003)
                leaf=C(colors);w=U(.192,.26)
                long=t=='willow'
                rock(x,y,z-(.056 if long else 0),w,w*.94,w*1.51 if long else w,leaf,j*3+2,.38,6,4,True)
                xx,yy=x+.122*cos(a+.4),y+.122*sin(a+.4)
                if long:rock(xx,yy,z-.13,.11,.11,.31,C(colors),j*3,.35,5,3,True)
                else:rock(xx,yy,z+.096,w*.66,w*.65,w*.72,C(colors),j*3,.46,5,3,True)
            rock(0,0,.764,.326,.34,.317,C(colors),25,.38,7,4,True)
        elif t=='palm':
            rod((0,0,0),(.01,.03,.696),.028,'bark',7,.018)
            for j in range(22):
                a=j*2.399;ca=cos(a);sa=sin(a)
                def pp(v,s):
                    r=.423*v*(1-j/40)
                    z=.681+.527*v-.637*v*v+j*.013*v
                    w=s*.064*(.021+sin(pi*v))
                    return (r*ca-w*sa,r*sa+w*ca,z-.35*abs(w))
                for i in range(5):
                    Q(pp(i/5,-1),pp((i+1)/5,-1),pp((i+1)/5,1),pp(i/5,1),C(['leaf','leaf2','leaf4']))
        elif t=='conifer':
            rod((0,0,-.016),(0,0,.96),.023,'bark',5,.005)
            for s in range(6):
                rock(.02*sin(s*5),.03*cos(s*4),.28+s*.114,.36-s*.04,.37-s*.043,.221,C(['leaf4','leaf2','leaf','ever']),s*7,.32,7,3,True)
        elif t=='bamboo':
            for s in range(7):
                a=s*2.399
                x,y,z=.41*cos(a),.395*sin(a),U(.36,.83)
                rod((.31*x,.31*y,.0),(x,y,z),.009,'bamboo',5)
                rock(x,y,z,.224,.189,.274,C(['leaf2','bamboo','willow']),s*7,.42,6,3,True)
        elif t=='grove':
            for i in range(12):
                a=i*2.399;r=U(.0,.61)
                rock(r*cos(a),r*sin(a),.36,.232,.237,U(.24,.47),C(['ever','leaf4','leaf2','leaf']),i*2,.36,5,3,True)
        else:
            for j in range(4 if t!='flowers' else 3):
                a=2.91*j;h=U(.29,.48)
                if t=='flowers':m=C(['petal','petal2','petal3','petal','leaf3'])
                elif t=='redtip':m=C(['leaf4','leaf6','leaf5','leaf'])
                else:m=C(['leaf4','leaf2','leaf','leaf2'])
                rock(.254*cos(a),.215*sin(a),h,.36,.36,h,m,j*8,.33,5,3,True)
        v,f,m,sm=next(iter(GROUPS.values()))
        v=np.array(v,'f4');v[:,2]-=v[:,2].min()
        ext=np.ptp(v,axis=0)
        v/=np.array([max(ext[:2]),max(ext[:2]),max(.01,ext[2])])
        mlist=list(dict.fromkeys(m))
        spec[t]=mlist
        data[t+'v']=v
        data[t+'f']=np.array([list(s)+[-1]*(4-len(s)) for s in f],dtype='i4')
        data[t+'m']=np.array([mlist.index(i) for i in m],dtype='i4')
        data[t+'s']=np.array(sm,dtype='?')
    np.savez_compressed(ROOT/'work/saplings.npz',**data)
    (ROOT/'work/saplings.json').write_text(json.dumps(spec,ensure_ascii=False),'utf8')
if __name__=='__main__':make()

