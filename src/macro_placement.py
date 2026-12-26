"""Sparse, checked transforms for two neighbours of the main lily pad."""
import numpy as np

def _macro_leaf_moves(p,vein,materials,vein_materials):
    # World-space centres, measured XY extents, XY translation, scale and pad material.
    # Match geometry before touching it. A missing or changed plant must never edit a neighbour.
    edits=[]
    for xyz,extent,vein_extent,offset,scale,kind in (
        ((-66.25492,91.91750,.125313),(.39616,.38811),(.32874,.32178),(-.072,0.),1.,'lilypale'),
        ((-66.00112,92.09556,.122579),(.26428,.26203),(.21923,.21568),(-.070,.022),.90,'lilyolive')):
        centres=np.flatnonzero(np.linalg.norm(p-xyz,axis=1)<.0005)
        if len(centres)!=1:raise ValueError('Expected a unique macro pad centre: '+kind)
        i=int(centres[0]);centre=p[i]
        # lilies.py::pad emits a radial fan of 72 sectors and two rings.
        pad=slice(i,i+147)
        if (p[pad].shape!=(147,3) or not np.all(materials[pad]==kind)
                or not np.allclose(np.ptp(p[pad,:2],axis=0),extent,atol=.00024)):
            raise ValueError('Unexpected macro pad shape or material: '+kind)
        # Eight 4-sided rods radiate from the centre, each followed by two offshoots.
        # The final 19*3 finer rods use the same 8-vertex construction.
        roots=np.flatnonzero(np.linalg.norm(vein-(centre+[0.,0.,.001]),axis=1)<.002)
        pattern=(np.arange(8)[:,None]*24+np.arange(4)*2).ravel()
        if len(roots)!=32 or not np.array_equal(roots-roots[0],pattern):
            raise ValueError('Unexpected macro vein roots: '+kind)
        j=int(roots[0]);rib=slice(j,j+648)
        if (vein[rib].shape!=(648,3) or not np.all(vein_materials[rib]=='lilyvein')
                or not np.allclose(np.ptp(vein[rib,:2],axis=0),vein_extent,atol=.00024)):
            raise ValueError('Unexpected macro vein shape or material: '+kind)
        for obj,xyzs,block in ((0,p,pad),(1,vein,rib)):
            delta=np.zeros_like(xyzs[block])
            delta[:,:2]=(xyzs[block,:2]-centre[:2])*(scale-1.)+offset
            edits.append((obj,block,delta))
    return edits

