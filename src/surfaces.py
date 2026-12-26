"""Cycles shading: UV scale in metres, local surface relief and controllable wetness."""
from palette import *
from windows import behind,urban
import bpy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MATS={}
TEXMEAN={'asphalt_track':(34,29,28),'bark_platanus':(86,71,59),'brick_wall_09':(160,131,112),'brick_wall_11':(106,89,69),'brick_wall_12':(144,104,63),'clean_asphalt':(68,70,70),'concrete_floor_02':(119,110,90),'concrete_pavement_02':(134,123,110),'concrete_wall_004':(117,114,99),'granite_tile_03':(99,90,81),'granular_concrete':(109,102,89),'grey_roof_01':(87,85,82),'leafy_grass':(151,131,89)}
def material(k):
    if k in MATS:return MATS[k]
    col,rough,met,img,size,norm=P[k]
    c=color(k)
    mat=MATS[k]=bpy.data.materials.new('HZ · '+k)
    mat.diffuse_color=(*c,1);mat.roughness=rough;mat.metallic=met
    mat.use_nodes=True
    nt=mat.node_tree;nodes=nt.nodes;links=nt.links;nodes.clear()
    def node(id,x,y,name=''):
        n=nodes.new('ShaderNode'+id);n.location=(x,y)
        if name:n.name=n.label=name
        return n
    def link(a,b):links.new(a,b)
    def mathn(op,A,B,x,y):
        p=node('Math',x,y);p.operation=op
        for j,t in enumerate([A,B]):
            if isinstance(t,(int,float)):p.inputs[j].default_value=t
            else:link(t,p.inputs[j])
        return p.outputs[0]
    def noise(x,y,scale,detail=3.0,aniso=None):
        a=node('NewGeometry',x-550,y)
        co=a.outputs['Position']
        if aniso:
            n=node('VectorMath',x-300,y);n.operation='MULTIPLY';link(co,n.inputs[0]);n.inputs[1].default_value=aniso
            co=n.outputs[0]
        ns=node('TexNoise',x,y);link(co,ns.inputs['Vector'])
        ns.inputs['Scale'].default_value=scale;ns.inputs['Detail'].default_value=detail;ns.inputs['Roughness'].default_value=.615
        return ns.outputs[0]
    def ramp(sock,p1,p2,x,y):
        n=node('ValToRGB',x,y);link(sock,n.inputs[0]);n.color_ramp.interpolation='EASE'
        for f,(pos,val) in zip(n.color_ramp.elements,[p1,p2]):
            f.position=pos
            f.color=(val,val,val,1) if isinstance(val,(float,int)) else (*val,1)
        return n.outputs[0]
    def mul(a,b,x,y,f=1.):
        n=node('MixRGB',x,y)
        n.blend_type='MULTIPLY';n.inputs[0].default_value=f
        for i,s in enumerate([a,b]):
            if isinstance(s,tuple):n.inputs[i+1].default_value=(*s,1)
            else:link(s,n.inputs[i+1])
        return n.outputs[0]
    p=node('BsdfPrincipled',550,520)
    out=node('OutputMaterial',950,520)
    link(p.outputs[0],out.inputs['Surface'])
    def val(name,v):
        if name in p.inputs:p.inputs[name].default_value=v
    val('Base Color',(*c,1));val('Metallic',met);val('Roughness',rough)
    val('Specular IOR Level',.37)
    albedo=None;normal=None;roughness=None
    if img:
        texcoord=node('TexCoord',-1940,750)
        mapping=node('VectorMath',-1720,750,'UV · 米');mapping.operation='SCALE'
        mapping.inputs['Scale'].default_value=1/size;link(texcoord.outputs['UV'],mapping.inputs[0])
        if k in ['piazza','paving','apron','darkPave']:
            # Match the observed stone rhythm: square slabs at the gate,
            # longitudinal courses on the diagonal flight and the plaza.
            mapping.operation='MULTIPLY'
            sx,sy={'paving':(.81,.81),'piazza':(.60,.81),'darkPave':(.60,.81),'apron':(.75,.75)}[k]
            mapping.inputs[1].default_value=(1/(3*sx),1/(2*sy),1)
            field=texcoord.outputs['UV']
            if k!='paving':
                spin=node('VectorRotate',-2041,306,'铺地 · 斜向分区')
                spin.rotation_type='Z_AXIS';spin.inputs['Angle'].default_value=radians(-46.06)
                link(field,spin.inputs['Vector']);field=spin.outputs[0]
            link(field,mapping.inputs[0])
        def maptex(prop,y,noncolor=False):
            n=node('TexImage',-1510,y);path=ROOT/'assets/pbr'/(img+'_'+prop+'.jpg')
            n.image=bpy.data.images.load(str(path),check_existing=True)
            if noncolor:n.image.colorspace_settings.name='Non-Color'
            link(mapping.outputs[0],n.inputs[0]);n.interpolation='Linear'
            return n.outputs[0]
        base=maptex('Diffuse',830)
        if k in ['grass','field','field2','turf','run']:
            # Break the repetition of the small PBR scan in oblique views.
            # Use slow world-space drift and a second oblique reading of the
            # same diffuse surface. Preserve the original normal scale.
            xy=node('NewGeometry',-2934,1409,'米制坐标')
            warp=node('TexNoise',-2700,1430,'自然边界')
            link(xy.outputs['Position'],warp.inputs['Vector'])
            warp.inputs['Scale'].default_value=.14 if k!='run' else .224
            warp.inputs['Detail'].default_value=2.03
            warp.inputs['Roughness'].default_value=.406
            adv=node('VectorMath',-2460,1460,'纹理相位');adv.operation='SCALE'
            link(warp.outputs['Color'],adv.inputs[0])
            adv.inputs['Scale'].default_value=2.71 if k!='run' else 1.23
            slope=node('VectorMath',-2110,1344,'草地扰动');slope.operation='ADD'
            link(texcoord.outputs['UV'],slope.inputs[0]);link(adv.outputs[0],slope.inputs[1])
            link(slope.outputs[0],mapping.inputs[0])
            r=node('VectorRotate',-1815,-285,'次向纹理')
            r.rotation_type='Z_AXIS';r.inputs['Angle'].default_value=1.179
            link(mapping.outputs[0],r.inputs['Vector'])
            sq=node('VectorMath',-1583,-316);sq.operation='SCALE';sq.inputs['Scale'].default_value=1.2962
            link(r.outputs[0],sq.inputs[0])
            other=node('TexImage',-1373,-339,'错位采样')
            other.image=bpy.data.images.load(str(ROOT/'assets/pbr'/(img+'_Diffuse.jpg')),check_existing=True)
            link(sq.outputs[0],other.inputs[0])
            mottling=node('MixRGB',-981,-378,'纹理混合')
            fac=ramp(warp.outputs['Fac'],(.238,.127),(.72,.859),-2245,-325)
            link(fac,mottling.inputs[0]);link(base,mottling.inputs[1]);link(other.outputs[0],mottling.inputs[2])
            base=mottling.outputs[0]
        ref=linear(tuple(a/255 for a in TEXMEAN[img]))
        op=node('VectorMath',-1190,800,'色板 · 反照率');op.operation='MULTIPLY'
        link(base,op.inputs[0]);op.inputs[1].default_value=tuple(cc/max(.001,rr) for cc,rr in zip(c,ref))
        albedo=op.outputs[0]
        nm=node('NormalMap',-1080,110)
        nm.inputs['Strength'].default_value=norm;link(maptex('nor_gl',190,True),nm.inputs['Color'])
        normal=nm.outputs[0]
        roughness=mathn('ADD',mathn('MULTIPLY',maptex('Rough',515,True),.22,-1000,406),rough-.132,-800,375)
        if k in ['grass','field','turf','field2','brick','brickD','brickP','brickL','run','piazza','redstone','road','paving','concrete','granite','facade','boulder','rock','stonePath']:
            soil=k in ['grass','field','turf','field2','rock']
            nn=noise(-1390,1343,.198 if soil else .61,5.1,(1.2,1.25,.32) if 'brick' in k else None)
            if k in ['field','field2']:gr=ramp(nn,(.25,(.68,.73,.64)),(.72,(1.18,1.11,1.13)),-900,1360)
            elif soil:gr=ramp(nn,(.25,(.48,.56,.37)),(.7,(1.42,1.25,1.17)),-900,1360)
            elif k=='run':gr=ramp(nn,(.235,.83),(.736,1.062),-900,1360)
            else:gr=ramp(nn,(.26,.72),(.68,1.14),-900,1360)
            albedo=mul(albedo,gr,-561,914)
        if k in ['field','field2']:
            # Patchy grass and lighter wear near the goals. The broad
            # variations were matched visually, not sampled from a photo.
            large=noise(-1390,1814,.038,4.32,(1.21,.846,1.06))
            patches=ramp(large,(.293,(.565,.73,.657)),(.688,(1.18,1.01,.841)),-972,1786)
            albedo=mul(albedo,patches,-360,1568)
            mid=noise(-1337,2396,.445,5.2,(.84,1.21,1.1))
            dry=mathn('ADD',mid,mathn('MULTIPLY',large,-.715,-1006,2299),-753,2246)
            wear=ramp(dry,(.001,(1.89,1.239,1.442)),(.074,(1.,1.,1.)),-527,2251)
            albedo=mul(albedo,wear,-173,1988,.703)
        if k=='run':
            albedo=mul(albedo,(1.043,.901,.734),-227,1418)
        if k in ('piazza','paving','apron','darkPave'):
            joints=node('TexBrick',-909,2201,'花岗岩 · 细缝和色差')
            joints.offset=0.;joints.offset_frequency=2;joints.squash=1.
            link(mapping.outputs[0],joints.inputs['Vector'])
            joints.inputs['Scale'].default_value=1.
            joints.inputs['Brick Width'].default_value=1/3
            joints.inputs['Row Height'].default_value=.5
            joints.inputs['Mortar Size'].default_value=.00216 if k=='paving' else .00186
            joints.inputs['Mortar Smooth'].default_value=.131
            joints.inputs['Color1'].default_value=(.748,.767,.797,1.)
            joints.inputs['Color2'].default_value=(1.17,1.143,1.123,1.)
            joints.inputs['Mortar'].default_value=(.102,.106,.117,1.)
            albedo=mul(albedo,joints.outputs['Color'],-285,1593,.952)
            flecks=ramp(noise(-1396,2755,8.37,6.8,(1.,1.7,.37)),(.223,.49),(.51,1.071),-1031,2689)
            albedo=mul(albedo,flecks,-66,1573,.427)
        if k=='granite':
            streak=ramp(noise(-1319,1952,6.39,5.7,(1.47,.96,.139)),(.346,(.482,.401,.311)),(.538,(1.08,1.023,1.019)),-895,1952)
            albedo=mul(albedo,streak,-362,1772,.348)
            fleck=ramp(noise(-1233,2600,65.,4.13,(1,1,.87)),(.363,(.57,.52,.49)),(.628,(1.29,1.253,1.213)),-877,2550)
            albedo=mul(albedo,fleck,-84,1625,.731)
        if k in ['bridgeRock','bridgeGranite','bridgePale','shoreRock']:
            fleck=noise(-1160,1570,32.1,4.33,(2.26,1.4,1.339))
            g=ramp(fleck,(.309,(.24,.21,.225)),(.584,(1.284,1.29,1.32)),-711,1690)
            base_wash=mul(albedo,g,-394,1581,.766)
            pos=node('NewGeometry',-1670,2165,'临水面的泛潮')
            z=node('SeparateXYZ',-1451,2143);link(pos.outputs['Position'],z.inputs[0])
            streak=noise(-1130,2600,6.9,5.7,(1.,1.13,.146))
            dot=noise(-1126,3018,2.11,6.89,(1.11,1.,.74))
            mix=mathn('ADD',mathn('MULTIPLY',streak,.663,-832,2659),mathn('MULTIPLY',dot,.337,-819,2874),-555,2855)
            h=mathn('ADD',z.outputs[2],mathn('MULTIPLY',dot,.529,-916,2021),-626,2170)
            moss=ramp(h,(.446,(.195,.221,.139)),(.774,(1.,1.,1.)),-351,2396)
            patina=ramp(mix,(.339,(.213,.23,.156)),(.554,(1.09,1.078,1.059)),-322,2883)
            albedo=mul(mul(base_wash,moss,-96,1911),patina,121,1583,.59 if k=='bridgePale' else .867)
            micro=node('Bump',59,135)
            micro.inputs['Strength'].default_value=.295;micro.inputs['Distance'].default_value=.0067
            link(fleck,micro.inputs['Height']);link(normal,micro.inputs['Normal']);normal=micro.outputs[0]
        if k=='boulder':
            grain=noise(-1510,2240,5.94,6.9,(1.6,1.1,1.35))
            albedo=mul(albedo,ramp(grain,(.338,(.32,.258,.224)),(.68,(1.688,1.548,1.36)),-801,2214),-574,1955)
            crease=ramp(noise(-1289,2674,17.8,6.),(.369,(.409,.39,.46)),(.602,(1.41,1.61,1.58)),-711,2586)
            albedo=mul(albedo,crease,-107,2220,.86)
            chisel=node('Bump',-195,135);link(grain,chisel.inputs['Height']);chisel.inputs['Strength'].default_value=.49;chisel.inputs['Distance'].default_value=.063
            link(normal,chisel.inputs['Normal']);normal=chisel.outputs[0]
            val('Coat Weight',.24);val('Coat Roughness',.19)
        if k.startswith('brick'):
            albedo=mul(albedo,ramp(noise(-1160,1721,1.4,3.2,(2.7,2.7,.22)),(.2,.75),(.58,1.),-700,1740),-300,1175,.40)
        if k in ['apron','piazza','walk','paving','darkPave','cityroad','road','steps','stonePath','brickwalk','path']:
            f=node('Value',-848,-433,'雨后湿度');f.outputs[0].default_value=0.
            shp=ramp(noise(-1140,-684,.36,5.3,(.91,1.53,1)),(.417,.16),(.546,1.0),-890,-757)
            wet=mathn('MULTIPLY',shp,f.outputs[0],-518,-502)
            coat=mathn('MULTIPLY',wet,.87,-165,-629);link(coat,p.inputs['Coat Weight'])
            val('Coat Roughness',.112);val('Coat IOR',1.39)
            roughness=mathn('MULTIPLY',roughness,mathn('SUBTRACT',1.,mathn('MULTIPLY',wet,.74,-350,-405),-169,-298),120,-114)
            fmul=mathn('SUBTRACT',1.,mathn('MULTIPLY',wet,.33,-321,811),-110,854)
            albedo=mul(albedo,fmul,209,838)
            link(mathn('MULTIPLY',normal if False else norm,mathn('SUBTRACT',1.,mathn('MULTIPLY',wet,.73,-423,-1234),-232,-1041),43,-932),nm.inputs['Strength'])
    if k in ['glass','glass2','glass3','glassTint','glaze','glassSky','citywin','citylite','cityglass']:
        val('IOR',1.49);val('Specular IOR Level',.53);val('Coat Weight',.38);val('Coat Roughness',.055)
        bump=node('Bump',50,92)
        bump.inputs['Strength'].default_value=.145;bump.inputs['Distance'].default_value=.042
        link(noise(-538,135,.74,1.61),bump.inputs['Height']);normal=bump.outputs[0]
    elif k=='stream':
        val('Transmission Weight',.58);val('IOR',1.334);val('Coat Weight',.52)
        val('Coat Roughness',.038)
    elif k.startswith('led'):
        val('Emission Color',(*c,1));val('Emission Strength',1.32)
    elif k in ('azureCase','shellIvory'):
        # Diffuse light from the door reveals, on the folded metal surround.
        val('Emission Color',(*c,1.));val('Emission Strength',.18 if k=='azureCase' else .093)
        val('Coat Weight',.122)
    elif k in ('pageLamp','redLamp','screen'):
        val('Emission Color',(*c,1.));val('Emission Strength',{'pageLamp':1.93,'redLamp':1.394,'screen':.73}[k])
        val('Coat Weight',.28)
    elif k in ('walnut','cedar'):
        grain=noise(-531,98,5.21,4.2,(6.21,.76,1.62))
        albedo=mul(c,ramp(grain,(.23,.59),(.761,1.29),-645,617),-232,681)
        val('Coat Weight',.16)
    elif k in ('binBlack','bone'):
        val('Coat Weight',.22);val('Coat Roughness',.26)
    elif k in ('clearblue','clearCase'):
        val('Transmission Weight',.64);val('IOR',1.37);val('Coat Weight',.38)
        val('Coat Roughness',.04)
        trans=node('BsdfTransparent',590,-299);mx=node('MixShader',820,-120)
        link(trans.outputs[0],mx.inputs[1]);link(p.outputs[0],mx.inputs[2]);mx.inputs[0].default_value=.238 if k=='clearCase' else .41
        link(mx.outputs[0],out.inputs[0])
    elif k in ['lake','water','river']:
        val('Specular IOR Level',.58);val('IOR',1.34);val('Coat Weight',.62);val('Coat Roughness',.036)
        nm=node('Bump',28,11)
        nm.inputs['Strength'].default_value=.223 if k=='lake' else .168;nm.inputs['Distance'].default_value=.046
        link(noise(-487,184,5.6 if k=='lake' else (.146 if k=='river' else 7.3),4.4,(1,1.9,1.0)),nm.inputs['Height'])
        normal=nm.outputs[0];link(normal,p.inputs['Coat Normal'])
    elif k.startswith('flag'):
        val('Sheen Weight',.249)
        trans=node('BsdfTranslucent',565,-227,'风中织物')
        trans.inputs[0].default_value=(*c,1)
        mx=node('MixShader',842,-118);link(trans.outputs[0],mx.inputs[1]);link(p.outputs[0],mx.inputs[2]);mx.inputs[0].default_value=.69
        link(mx.outputs[0],out.inputs[0])
    elif k in ['jet','foam','light','petal','petal2','petal3','petal4','petal5']:
        val('Emission Color',(*c,1));val('Emission Strength',2.65 if k=='light' else (.453 if k=='jet' else .24))
        if k=='jet':
            val('Subsurface Weight',.13)
            val('Transmission Weight',.17);val('IOR',1.334)
            val('Subsurface Scale',.046)
            n=node('Bump',-68,242,'气泡');n.inputs['Strength'].default_value=.291;n.inputs['Distance'].default_value=.009
            link(noise(-582,195,62.4,3.4),n.inputs['Height']);normal=n.outputs[0]
    elif k in ['lilypad','lilyolive','lilygreen','lilypale','lilyvein']:
        val('Specular IOR Level',.38);val('Coat Weight',.19);val('Coat Roughness',.17)
        albedo=mul(c,ramp(noise(-891,873,38.16,3.17),(.24,(.61,.784,.73)),(.65,(1.37,1.345,1.12)),-568,891),-300,887)
    elif k in ['lilyrose','lilypink','lilycoral','lilycream']:
        val('Sheen Weight',.128);val('Specular IOR Level',.31)
        tu=node('TexCoord',-2022,851,'花瓣经纬')
        sep=node('SeparateXYZ',-1757,760)
        link(tu.outputs['UV'],sep.inputs[0])
        veins=node('VectorMath',-1747,338);veins.operation='MULTIPLY'
        veins.inputs[1].default_value=(31.8,1.661,.0);link(tu.outputs['UV'],veins.inputs[0])
        n=node('TexNoise',-1501,312,'瓣脉')
        n.inputs['Scale'].default_value=1.374;n.inputs['Detail'].default_value=2.668
        link(veins.outputs[0],n.inputs[0])
        q=mathn('ADD',sep.outputs['Y'],mathn('MULTIPLY',n.outputs[0],.123,-1204,524),-945,778)
        tone=ramp(q,(.071,(.881,.573,.113)),(.989,c),-633,881)
        colorr=tone.node.color_ramp
        v=colorr.elements.new(.399 if k!='lilycream' else .624)
        v.color=(1.,.641,.648,1.) if k!='lilycream' else (.977,.885,.728,1.)
        if k=='lilycream':colorr.elements[-1].color=(1.,.553,.658,1.)
        albedo=mul(tone,ramp(n.outputs[0],(.23,(.787,.659,.711)),(.759,(1.03,1.076,1.042)),-772,404),-245,813)
        bump=node('Bump',68,44);bump.inputs['Strength'].default_value=.162;bump.inputs['Distance'].default_value=.000261
        link(n.outputs[0],bump.inputs['Height']);normal=bump.outputs[0]
        trans=node('BsdfTranslucent',610,-306);link(albedo,trans.inputs['Color'])
        mx=node('MixShader',905,-107);link(trans.outputs[0],mx.inputs[1]);link(p.outputs[0],mx.inputs[2]);mx.inputs[0].default_value=.643
        link(mx.outputs[0],out.inputs[0])
    elif k=='pollen':
        val('Sheen Weight',.132);val('Emission Color',(*c,1));val('Emission Strength',.127)
    elif k=='dew':
        val('IOR',1.337);val('Transmission Weight',.834);val('Coat Weight',.51)
    elif k.startswith('leaf') or k in ['bamboo','willow']:
        val('Specular IOR Level',.261);val('Sheen Weight',.071)
        albedo=mul(c,ramp(noise(-891,873,4.11,3.57),(.262,(.69,.674,.63)),(.693,(1.31,1.26,1.21)),-568,891),-300,887)
        bump=node('Bump',90,107);bump.inputs['Strength'].default_value=.091
        bump.inputs['Distance'].default_value=.0085
        link(noise(-483,74,99.21,2.71),bump.inputs['Height']);normal=bump.outputs[0]
        val('Emission Color',(*c,1));val('Emission Strength',.058)
        trans=node('BsdfTranslucent',545,-318);trans.inputs[0].default_value=(*c,1)
        mx=node('MixShader',840,-131);link(trans.outputs[0],mx.inputs[1]);link(p.outputs[0],mx.inputs[2]);mx.inputs[0].default_value=.72
        link(mx.outputs[0],out.inputs[0])
    elif k in ['city','city2','city3','cityDark','hill','urban','plains','blueLite','blueWall','roofblue','tower','fern','ever']:
        extent=.021 if k in ['hill','plains'] else .084 if k=='urban' else .26
        tint=noise(-1143,693,extent,6,(1.,1.15,.24))
        albedo=mul(c,ramp(tint,(.21,.41 if k in ['hill','plains'] else .53),(.74,1.21),-680,696),-197,740)
        if k in ['city','city2','city3']:
            # Shift the tone of neighbouring buildings together by block,
            # and tone down flat roofs in the middle distance.
            info=node('ObjectInfo',-1370,1248,'楼幢色差')
            spec=ramp(info.outputs['Random'],(.048,(.446,.367,.326)),(.892,(1.121,1.176,1.174)),-848,1268)
            albedo=mul(albedo,spec,-282,1268,.935)
            axes=node('NewGeometry',-1564,1856,'屋面方位')
            fac=node('SeparateXYZ',-1279,1840)
            link(axes.outputs['True Normal'],fac.inputs[0])
            top=ramp(fac.outputs['Z'],(.306,1.),(.861,(.556,.59,.603)),-875,1863)
            albedo=mul(albedo,top,-252,1785)
            strata=noise(-1222,2347,.078,3.18,(.69,.71,.28))
            cast=ramp(strata,(.287,(.72,.736,.773)),(.692,(1.047,1.017,.956)),-791,2382)
            albedo=mul(albedo,cast,-312,2347,.78)
        if k in ['hill','plains','urban','fern','ever']:
            nm=node('Bump',28,32)
            nm.inputs['Strength'].default_value=.44;nm.inputs['Distance'].default_value=2.67 if k=='hill' else .53
            link(noise(-561,164,extent*4.14,5.7),nm.inputs['Height']);normal=nm.outputs[0]
    elif k=='canopy':
        trans=node('BsdfTranslucent',570,-310);trans.inputs['Color'].default_value=(.83,.76,.66,1)
        mx=node('MixShader',845,-150);link(trans.outputs[0],mx.inputs[1]);link(p.outputs[0],mx.inputs[2]);mx.inputs[0].default_value=.402
        link(mx.outputs[0],out.inputs[0])
    elif k in ('punched','frieze'):
        geom=node('NewGeometry',-2120,500,'穿孔铝板')
        sep=node('SeparateXYZ',-1880,500);link(geom.outputs['Position'],sep.inputs[0])
        # Horizontal distance continues round the narrow side returns. Using
        # global Y alone collapses the holes into stripes on the end panels.
        along=mathn('ADD',sep.outputs[0],sep.outputs[1],-1760,740)
        def sqr(axis,y):
            i=mathn('MULTIPLY',along if axis==1 else sep.outputs[2],24.3,-1510,y)
            x=mathn('SUBTRACT',mathn('FRACT',i,0,-1452,y),.5,-1244,y)
            return mathn('MULTIPLY',x,x,-1036,y)
        r2=mathn('ADD',sqr(1,790),sqr(2,495),-832,640)
        dots=ramp(r2,(.082,.075),(.123,1.142),-550,609) if k=='punched' else ramp(r2,(.068,.218),(.099,1.068),-550,609)
        albedo=mul(c,dots,-195,643)
        bump=node('Bump',80,22);bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.0027
        link(dots,bump.inputs['Height']);normal=bump.outputs[0]
    elif k=='nickel':
        bump=node('Bump',110,16,'不锈钢板的微小起伏')
        bump.inputs['Strength'].default_value=.134;bump.inputs['Distance'].default_value=.011
        link(noise(-514,0,5.21,3.72,(1.,1.,.564)),bump.inputs['Height']);normal=bump.outputs[0]
        val('Coat Weight',.286);val('Coat Roughness',.056)
        link(normal,p.inputs['Coat Normal'])
    elif k in ['mirror','copper','gold','aged','bronze','patina','silver','iron','roofblue','zinc','teal','frameCu']:
        bump=node('Bump',137,36);bump.inputs['Strength'].default_value=.16 if k!='mirror' else .326
        bump.inputs['Distance'].default_value=.012 if k!='mirror' else .047
        link(noise(-512,0,45 if k!='mirror' else 6.92,4.4),bump.inputs['Height']);normal=bump.outputs[0]
        if k in ['aged','bronze','patina','copper','roofblue','iron','frameCu']:
            albedo=mul(c,ramp(noise(-718,750,2.36,5),(.25,.45),(.71,1.33),-270,753),15,708)
    if albedo is not None:link(albedo,p.inputs['Base Color'])
    if normal is not None:link(normal,p.inputs['Normal'])
    if roughness is not None:link(roughness,p.inputs['Roughness'])
    behind(k,node,link,mathn,mul,p)
    urban(k,node,link,mathn,p)
    return mat
