in vec2 uv;
out vec4 pixel;
void main(){
    vec4 center=texture(src,uv);
    float fuse=s(22.15,23.97,T+.24*(uv.y-.95)+.1*sin(uv.x*28.));
    vec3 dark=vec3(.00072,.0013,.0028)+ice*.008*gauss(length(uv-vec2(.76,.55))*3.);
    float r=max(.65,abs(center.a)*size.y);
    if(r<.82){pixel=vec4(mix(dark,center.rgb,fuse),1.);return;}
    vec2 inv=1./size;
    vec2 v=vec2(.0,1.);
    float num=min(52.,max(8.,r*5.));
    vec3 sum=center.rgb;float w=1.;
    float phase=6.283185*hash12(floor(uv*size));v=rot(phase)*v;
    for(float i=.5;i<num;i+=1.){
        v=mat2(-.73737,.67549,-.67549,-.73737)*v;
        float radius=r*sqrt(i/num);
        vec2 st=uv+v*radius*inv;
        vec4 p=textureLod(src,st,max(0.,log2(r*.18)));
        float g=sat(abs(p.a)*size.y-radius+1.65);
        if(p.a>center.a&&center.a<0.)g=1.;
        sum+=p.rgb*g;w+=g;
    }
    pixel=vec4(mix(dark,sum/w,fuse),1.);
}
