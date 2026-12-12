in vec2 uv;
uniform float weight;
out vec4 pixel;
vec3 glow(vec2 u,float level){
    vec2 off=vec2(.58*exp2(level))/size;
    vec3 c=textureLod(src,u+off,level).rgb+textureLod(src,u-off,level).rgb;
    off.y*=-1.;
    c+=textureLod(src,u+off,level).rgb+textureLod(src,u-off,level).rgb;
    return c*.25;
}
vec3 film(vec3 v){
    v=max(vec3(0.),v);
    vec3 c=v*(2.29*v+.057)/(v*(2.34*v+.84)+.26);
    return pow(clamp(c,0.,1.),vec3(.4545));
}
void main(){
    vec2 p=uv-.5;
    float vign=1.-.43*dot(p,p);
    vec2 d=p*.0019*dot(p,p);
    vec3 a=vec3(textureLod(src,uv+d,0.).r,textureLod(src,uv,0.).g,textureLod(src,uv-d,0.).b);
    vec3 light=glow(uv,2.)*.3+glow(uv,3.)*.26+glow(uv,4.)*.20+glow(uv,5.)*.16+glow(uv,6.)*.08;
    light+=glow(uv,7.)*.066;
    vec3 b=(a*.88+light*.18)*vign*exposure;
    vec3 c=film(b);
    c=mix(c,vec3(dot(c,vec3(.236,.66,.104))),.051);
    c+=vec3(.009,.007,.009);
    pixel=vec4(c*weight,weight);
}
