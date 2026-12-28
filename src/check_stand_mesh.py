# SPDX-License-Identifier: GPL-3.0-or-later
"""Run with Blender in background after the native and GLB stages."""
from pathlib import Path
import bpy, json, math, sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from passage_clearance import verify_scene


def inspect():
    a=math.radians(89.55)
    c,s=math.cos(a),math.sin(a)
    # North along the local stand axis, -Y towards the field.
    local=np.array([[s,-c,0.,0.],[c,s,0.,0.],[0.,0.,1.,0.],[0.,0.,0.,1.]])
    local[:3,3]=-local[:3,:3]@np.array([118.65,106.42,.149])
    survey=[(-53.37,-11.99,-.112),(-51.10,-11.99,.034),
            (51.10,-11.99,.034),(52.85,-11.99,-.066)]
    return verify_scene(bpy.context.scene,survey,3.20,rotation=local)


if __name__=='__main__':
    model=HERE.parent/'model'
    bpy.ops.wm.open_mainfile(filepath=str(model/'HZ2_Binjiang.blend'),use_scripts=False)
    native=inspect()
    print('NATIVE',native,flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.gltf(filepath=str(model/'HZ2_Binjiang.glb'))=={'FINISHED'}
    bpy.context.view_layer.update()
    web=inspect()
    print('CLEAR',json.dumps(dict(native=native,glb=web),ensure_ascii=False),flush=True)
