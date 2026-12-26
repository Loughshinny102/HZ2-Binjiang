"""Finish the individual surfaces exposed to the fountain spray in Cycles.
The stone/shiny steel joint is a shared ring. Water height is 0.3986 m.
The source materials in the garden and other areas are left untouched.
"""
def assign(mat,k,name):
    if '涌泉池' not in name or k not in ('water','rock','caprock','boulder','mirror'):return mat
    if k in ('boulder','mirror','rock'):
        mat=mat.copy()
        mat.name='HZ · '+dict(boulder='springbase',rock='springrock',mirror='springsteel')[k]
    tree=mat.node_tree;ns=tree.nodes;link=tree.links.new
    p=next(n for n in ns if n.type=='BSDF_PRINCIPLED')
    def node(t,x,y,tag):
        n=ns.new('ShaderNode'+t);n.location=(x,y);n.label=tag;return n
    def noise(pos,x,y,scale,detail,anisotropy,tag):
        a=node('VectorMath',x-218,y,'纹理比例');a.operation='MULTIPLY';a.inputs[1].default_value=anisotropy
        link(pos,a.inputs[0])
        n=node('TexNoise',x,y,tag)
        link(a.outputs[0],n.inputs['Vector'])
        n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.614
        return n.outputs[0]
    def into(sock,to):
        if sock.is_linked:link(sock.links[0].from_socket,to)
        else:to.default_value=sock.default_value
    def val(key,x):p.inputs[key].default_value=x
    if k=='water':
        # Two intersecting scales of short waves, aligned with the pool edge.
        original=next(n for n in ns if n.type=='BUMP')
        original.inputs['Strength'].default_value=.37
        original.inputs['Distance'].default_value=.052
        pos=node('NewGeometry',-1355,-521,'水面坐标').outputs['Position']
        wave=noise(pos,-816,-521,2.31,3.798,(1.73,.68,.81),'交叉波')
        n=node('Bump',-167,-508,'阵风')
        link(wave,n.inputs['Height']);link(original.outputs[0],n.inputs['Normal'])
        n.inputs['Strength'].default_value=.371;n.inputs['Distance'].default_value=.051
        link(n.outputs[0],p.inputs['Normal']);link(n.outputs[0],p.inputs['Coat Normal'])
        val('Base Color',(.021,.036,.014,1));val('Coat Weight',.71);val('Coat Roughness',.028)
        return mat
    if k=='mirror':
        n=next(n for n in ns if n.type=='BUMP')
        n.inputs['Strength'].default_value=.461;n.inputs['Distance'].default_value=.071
        first=next(n for n in ns if n.type=='TEX_NOISE')
        first.inputs['Scale'].default_value=3.61
        first.inputs['Detail'].default_value=3.94
        pos=node('NewGeometry',-1289,575,'金属坐标').outputs['Position']
        dents=noise(pos,-903,678,1.5,3.44,(1.,1.16,.91),'锻痕')
        d=node('Bump',292,-336,'浅凹和起伏')
        d.inputs['Strength'].default_value=.349;d.inputs['Distance'].default_value=.103
        link(dents,d.inputs['Height']);link(n.outputs[0],d.inputs['Normal'])
        link(d.outputs[0],p.inputs['Normal']);link(d.outputs[0],p.inputs['Coat Normal'])
        val('Roughness',.109);val('Metallic',.974);val('Coat Weight',.18);val('Coat Roughness',.081)
        return mat
    pos=node('NewGeometry',-1756,-702,'湿痕坐标').outputs['Position']
    z=node('SeparateXYZ',-1443,-718,'高度');link(pos,z.inputs[0])
    g=noise(pos,-1129,-954,4.19,5.4,(.89,1.13,1.064),'水渍')
    m=node('Math',-862,-761,'水缘起伏');m.operation='MULTIPLY_ADD'
    link(g,m.inputs[0]);m.inputs[1].default_value=.095;link(z.outputs['Z'],m.inputs[2])
    f=node('MapRange',-625,-763,'水面上方的深色带');f.interpolation_type='SMOOTHSTEP'
    link(m.outputs[0],f.inputs[0]);f.inputs[1].default_value=.463;f.inputs[2].default_value=.561 if k!='boulder' else .782
    f.inputs[3].default_value=1.;f.inputs[4].default_value=.097
    inp=p.inputs['Base Color']
    balance=node('VectorMath',-148,1188,'矿色')
    balance.operation='MULTIPLY'
    balance.inputs[1].default_value={'rock':(1.47,1.212,.887),'caprock':(.679,.684,.739),'boulder':(1.098,1.177,1.27)}[k]
    into(inp,balance.inputs[0])
    pigment=node('MixRGB',102,1117,'吸水');pigment.blend_type='MULTIPLY'
    pigment.inputs[2].default_value=(.274,.229,.192,1.)
    link(f.outputs[0],pigment.inputs[0]);link(balance.outputs[0],pigment.inputs[1])
    link(pigment.outputs[0],inp)
    m=node('Math',-203,-780,'湿润反射');m.operation='MULTIPLY_ADD'
    link(f.outputs[0],m.inputs[0]);m.inputs[1].default_value=.673;m.inputs[2].default_value=.113
    link(m.outputs[0],p.inputs['Coat Weight']);val('Coat Roughness',.127)
    if k=='boulder':
        for n in ns:
            if n.type=='BUMP':n.inputs['Strength'].default_value=.337
            if n.type=='VALTORGB':
                for stop in n.color_ramp.elements:
                    value=tuple(stop.color)
                    stop.color=tuple(.43+.57*j for j in value[:3])+(1.,)
            if n.type=='TEX_NOISE' and 5.8<n.inputs['Scale'].default_value<6.1:n.inputs['Scale'].default_value=4.08
        stone=balance.inputs[0].links[0].from_socket
        strata=noise(pos,-984,3576,3.28,6.4,(1.04,.94,1.46),'矿脉')
        stripes=node('ValToRGB',-660,3582,'铁质与石英')
        link(strata,stripes.inputs[0])
        R=stripes.color_ramp;R.interpolation='EASE'
        R.elements[0].position=.295;R.elements[0].color=(.35,.213,.116,1)
        R.elements[1].position=.67;R.elements[1].color=(1.32,1.37,1.38,1)
        for k,c in [(.396,(1.32,.712,.424)),(.427,(.167,.123,.1)),(.454,(1.11,1.16,1.08)),(.577,(.97,1.,1.022))]:
            stop=R.elements.new(k);stop.color=(*c,1.)
        rust=node('MixRGB',-327,3354,'石皮');rust.blend_type='MULTIPLY'
        rust.inputs[0].default_value=.789
        link(stone,rust.inputs[1]);link(stripes.outputs[0],rust.inputs[2])
        link(rust.outputs[0],balance.inputs[0])
        veins=node('Bump',127,-1394,'解理纹')
        veins.inputs['Strength'].default_value=.385;veins.inputs['Distance'].default_value=.017
        link(stripes.outputs[0],veins.inputs['Height']);link(p.inputs['Normal'].links[0].from_socket,veins.inputs['Normal'])
        link(veins.outputs[0],p.inputs['Normal'])
        balance.inputs[1].default_value=(.824,.859,.909)
    return mat
