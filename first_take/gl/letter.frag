in vec2 uv;
out vec4 pixel;
uniform int card;
uniform vec2 windowT;
void main(){
    vec3 c=texture(src,uv).rgb;
    float x=uv.x;
    if(card>=0){
        vec3 delay=vec3(0.,.56,1.34);
        if(card==1)delay.y=.82;
        if(card==2)delay.z=1.05;
        if(card==4)delay=vec3(0.,.52,3.27);
        float pos=card<2?x-.21:x-.098;
        vec3 z=windowT.x-delay-.77*pos;
        vec3 a=smoothstep(vec3(.005),vec3(.86),z)*s(.05,.92,windowT.y);
        vec3 blur=3.55*(1.-a);
        vec3 m=vec3(textureLod(src2,uv,blur.r).r,textureLod(src2,uv,blur.g).g,textureLod(src2,uv,blur.b).b);
        vec3 paper=vec3(.989,.965,.911);
        vec3 accent=vec3(.884,.82,.719);
        if(card==4){
            paper=vec3(.097,.071,.064);
            accent=paper;
            c=mix(c,vec3(1.,.892,.795),.61*s(52.1,54.6,T)*(1.-s(.02,.52,x))*gauss((uv.y-.52)*2.9));
        }
        c=mix(c,paper,m.r*a.r);
        c=mix(c,card==1?accent:paper,m.g*a.g);
        c=mix(c,accent,m.b*a.b);
    }
    float grain=(hash12(gl_FragCoord.xy+fract(T*.741)*37.5)+hash12(gl_FragCoord.yx+fract(T*1.76)*49.1)-1.);
    c+=grain*(.005+.010*s(.0,.32,c.g))*(1.-.52*s(.77,1.,c.g));
    pixel=vec4(c,1.);
}
