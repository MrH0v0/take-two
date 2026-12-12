in vec2 uv;
out vec4 pixel;
vec3 disp(sampler2D tex,vec2 u,vec2 bend){
    vec3 a;
    a.r=texture(tex,u+bend*.92).r;
    a.g=texture(tex,u+bend).g;
    a.b=texture(tex,u+bend*1.11).b;
    return a;
}
void main(){
    vec4 c=texture(src,uv);
    vec3 m=texture(src2,uv).xyz;
    if(mirror==1){pixel=vec4(c.rgb,step(.01,m.z));return;}
    vec4 bg=texture(src5,uv);
    if(m.z<.001){pixel=bg;return;}
    vec3 r=disp(src3,uv,m.xy);
    vec3 back=texture(src4,uv+m.xy).xyz;
    r+=disp(src5,uv,m.xy+back.xy)*(1.-back.z);
    c.rgb+=mix(r,texture(src3,uv).rgb,.091)*(1.-m.z)*vec3(.73,.88,.93);
    pixel=c;
}
