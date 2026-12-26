// Residual colour of the granite, metal, windows and low shrubs in the
// photograph modes. Applied to linear radiance before ACES, independent of
// the background. Standard orbit, solar simulation and all other skies are neutral.
import * as T from 'three';
export const tone={
    hzPavingCast:{value:new T.Vector3(1,1,1)},
    hzProbeGain:{value:new T.Vector3(1,1,1)},
    hzFloorDiffuse:{value:1},
    hzShrubGain:{value:1},
    hzRoomGain:{value:1}
};
const styles={
    wet:  [[1.00,1.00,1.00],[.32,.32,.32],.50,.32,.70],
    gold: [[1.40,1.06,1.40],[.49,.49,.53],1.,.40,.76],
    azure:[[1.30,1.43,1.93],[.30,.43,.50],1.,.50,.95]
};
export function balance(name){
    const c=styles[name];
    if(c){
        tone.hzPavingCast.value.fromArray(c[0]);
        tone.hzProbeGain.value.fromArray(c[1]);
    }else{
        tone.hzPavingCast.value.setScalar(1);
        tone.hzProbeGain.value.setScalar(1);
    }
    tone.hzFloorDiffuse.value=c?c[2]:1;
    tone.hzShrubGain.value=c?c[3]:1;
    tone.hzRoomGain.value=c?c[4]:1;
}
export function photographic(shader,k){
    Object.assign(shader.uniforms,tone);
    shader.fragmentShader='uniform vec3 hzPavingCast,hzProbeGain;\nuniform float hzFloorDiffuse,hzRoomGain,hzShrubGain;\n'+shader.fragmentShader;
    if(k==='paint'||k==='twigs'||k==='crown'){
        // A low planted bed receives little direct sky within its understorey.
        // Saturated flowers, paving, furniture and high crowns do not change.
        const layer=`
            float greenMask=smoothstep(.0,.19,(diffuseColor.g-max(diffuseColor.r,diffuseColor.b))/(.001+diffuseColor.g));
            float zone=smoothstep(.15,.36,vSite.y)*(1.-smoothstep(1.18,2.80,vSite.y));
            outgoingLight*=mix(1.,hzShrubGain,greenMask*zone);
        `;
        shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',layer+'\n#include <opaque_fragment>');
    }
}
