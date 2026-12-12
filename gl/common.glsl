#version 430 core
const float PI=3.14159265359, TAU=6.28318530718;
uniform float T, day, opening, focus, aperture, F, exposure;
uniform int shot, mirror, layer;
uniform vec3 eye, rightV, upV, front;
uniform vec2 size, shift, jitter;
uniform sampler2D prevZ, src, src2, src3, src4, src5, src6, src7;
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float gauss(float x){return exp(-x*x);}
float s(float lo,float hi,float v){return smoothstep(lo,hi,v);}
float hash11(float p){
    p = fract(p*.1031); p *= p + 33.33; p *= p + p; return fract(p);
}
float hash12(vec2 p){
    vec3 p3  = fract(vec3(p.xyx) * .1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x+p3.y)*p3.z);
}
vec3 hash31(float p){
    vec3 a=fract(vec3(p)*vec3(.1031,.1030,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.xxy+a.yzz)*a.zyx);
}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),f.x),f.y);
}
float fb(vec2 p){
    float u=0.,a=.53;
    for(int i=0;i<5;i++){u+=a*noise(p); p=mat2(1.67,1.24,-1.24,1.67)*p+2.65; a*=.49;}
    return u;
}
mat2 rot(float a){float c=cos(a),sn=sin(a);return mat2(c,sn,-sn,c);}
vec3 Vof(vec3 p){
    vec3 off=p-eye;
    return vec3(dot(off,rightV),dot(off,upV),dot(off,front));
}
vec4 project(vec3 p){
    vec3 d=Vof(p);
    vec2 ndc=(d.xy/F+(shift+jitter/size.y)*(2.*d.z))*vec2(size.y/size.x,1.);
    return vec4(ndc,1.0002*d.z-.040004,d.z);
}
float coc(float v){return clamp(aperture*(1.-focus/max(v,.01)),-.04,.025);}
vec3 spectral(float a){
    return .59+.41*cos(vec3(0.,2.094,4.189)+a);
}
vec3 honey=vec3(1.,.48,.137),ice=vec3(.44,.76,1.);
vec3 warm=vec3(1.,.78,.53);
vec3 sunPos(){return normalize(vec3(front.xy,0.)+rightV*(-.074)+vec3(0.,0.,mix(-.153,.09,day)));}
