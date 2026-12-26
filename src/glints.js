// One specular bounce between the polished drops. For secondary rays only,
// approximate drops.py by r² / w² = (256/27) z (1-z)³ in normalized height.
// This preserves the bottom, tip, maximum radius and its vertical position.
// All positions are metres, east / up / south in the Three.js scene.
export const dropSupport=`
vec3 toDropFrame(vec3 q){
    return vec3(-.02443218*q.x-.9997015*q.z,-.9997015*q.x+.02443218*q.z,q.y);
}
vec3 fromDropFrame(vec3 q){
    return vec3(-.02443218*q.x-.9997015*q.y,q.z,-.9997015*q.x+.02443218*q.y);
}
float hzDropField(vec3 v){
    float a=1.-v.z;
    return dot(v.xy,v.xy)-9.48148148*v.z*a*a*a;
}
void hzDropHit(vec3 p,vec3 d,vec3 base,float w,float h,vec2 tilt,inout float best,inout vec3 normalHit){
    vec3 s=p-base;
    vec3 u=vec3((s.xy-tilt*s.z/h)/w,s.z/h);
    vec3 v=vec3((d.xy-tilt*d.z/h)/w,d.z/h);
    // Ignore the drop from which the ray was fired. The actual meshes
    // have slightly asymmetric sides, so the proxy needs a small margin.
    if(u.z>-.01 && u.z<1.01 && abs(hzDropField(u))<.154)return;
    float aa=max(1e-8,dot(v.xy,v.xy)),b=dot(u.xy,v.xy);
    float delta=b*b-aa*(dot(u.xy,u.xy)-1.);
    if(delta<=0.)return;
    float r=sqrt(delta);
    float nearD=max(.022,(-b-r)/aa),farD=min(best,(-b+r)/aa);
    float dz=abs(v.z)>1e-7 ? v.z : 1e-7;
    float z0=-u.z/dz,z1=(1.-u.z)/dz;
    nearD=max(nearD,min(z0,z1));farD=min(farD,max(z0,z1));
    if(farD<=nearD)return;
    float stride=(farD-nearD)/12.;
    float a=nearD,t=nearD;
    for(int j=0;j<12;j++){
        t+=stride;
        if(hzDropField(u+t*v)<0.){
            for(int k=0;k<5;k++){
                float m=.5*(a+t);
                if(hzDropField(u+m*v)<0.)t=m;else a=m;
            }
            vec3 q=u+t*v;
            float f=9.48148148*(1.-q.z)*(1.-q.z)*(1.-4.*q.z);
            vec2 g=2.*q.xy/w;
            normalHit=normalize(vec3(g,(-f-dot(tilt,g))/h));
            best=t;
            return;
        }
        a=t;
    }
}
vec3 hzDropReflection(vec3 surface,vec3 ray,inout float loss){
    vec3 p=toDropFrame(surface-vec3(-62.13,0.,-77.05));
    vec3 d=toDropFrame(ray);
    float best=10.;
    vec3 hN=vec3(0.,0.,1.);
    hzDropHit(p,d,vec3(0.,-.027,.113),.701,3.426,vec2(.009,-.036),best,hN);
    hzDropHit(p,d,vec3(-.821,.162,2.253),.474,2.354,vec2(.043,-.030),best,hN);
    hzDropHit(p,d,vec3(.949,.201,1.286),.368,1.786,vec2(.019,.012),best,hN);
    if(best<9.99){
        p+=best*d;
        d=reflect(d,hN);
        loss*=.78;
    }
    if(d.z<-.012 && p.z>.19){
        vec2 land=p.xy+d.xy*((.15-p.z)/d.z);
        float a=atan(land.y,land.x);
        float radius=1.165+.051*sin(3.*a)+.077*cos(6.*a+.107);
        float r=length(land*vec2(1.,1.081));
        if(r<radius){
            float w=.047*sin(11.*r+1.7*sin(5.*a));
            d=reflect(d,normalize(vec3(w*land,1.)));
            p=vec3(land,.15);loss*=.81;
        }else{
            // Reproject the reflected point on the grass to the capture height.
            vec2 g=p.xy+d.xy*((.025-p.z)/d.z);
            vec3 ground=normalize(vec3(g,-1.855));
            float w=smoothstep(.03,.32,-d.z);
            d=normalize(mix(d,ground,w));
            loss*=.89+.11*smoothstep(1.24,2.55,r);
        }
    }
    return fromDropFrame(d);
}
`;
