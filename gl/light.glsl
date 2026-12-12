uniform sampler2D sketch;
uniform vec3 beam,lightX,lightY,aim;
uniform float span,paper,groundZ;
uniform int depthPass;
uniform sampler2D stamp,words,pencil,editor,letter,guide,frameA,frameB,frameC,leader;
vec3 lamp(vec3 p){
    vec3 q=p-aim;
    return vec3(dot(q,lightX)/span,dot(q,lightY)/span,-dot(q,beam)/span*.49);
}
float vis(vec3 pos,float radius,float bias){
    vec3 lp=lamp(pos)*.5+.5;
    if(min(lp.x,lp.y)<.001||max(lp.x,lp.y)>.999)return 1.;
    float val=0.;vec2 off=vec2(0.,1.);
    off=rot(6.283*hash12(pos.xy*2647.))*off;
    for(float i=.5;i<14.;i++){
        off=mat2(-.73737,.67549,-.67549,-.73737)*off;
        float value=texture(prevZ,lp.xy+off*sqrt(i/14.)*radius).r-lp.z;
        val+=s(-bias*1.4,-bias*.62,value);
    }
    return val/14.;
}
float fabric(vec2 pt){
    vec2 b=pt*212.;
    return (noise(b)+.69*noise(b*2.3)+.4*noise(b*5.)+.43*noise(b*vec2(.5,4.))+.32*noise(b*vec2(4.,.7))-1.42);
}
float stampAt(sampler2D a,vec2 p){
    vec2 d=abs(p-.5);
    if(max(d.x,d.y)>.5)return 0.;
    return texture(a,p).r;
}
float box(vec2 p,vec2 b,float r){
    vec2 q=abs(p)-b+r;
    return length(max(q,0.))+min(max(q.x,q.y),0.)-r;
}
float num(float value,vec2 coord){
    if(max(abs(coord.x-.5),abs(coord.y-.5))>.5)return 0.;
    return texture(src3,vec2((coord.x+mod(floor(value),10.))*.1,coord.y)).r;
}
float hole(vec2 p){
    return box(vec2(fract(p.x*6.)-.5,(abs(p.y)-.407)*4.56),vec2(.242,.197),.049);
}
vec3 signature(){return vec3(.99,.038,.009);}
float drawAt(float f,vec2 uv){
    if(max(abs(uv.x-.5),abs(uv.y-.5))>.498)return 0.;
    vec2 cell=vec2(mod(f,8.),5.-floor(f/8.));
    return texture(sketch,(cell+uv)/vec2(8.,6.)).r;
}
float flecks(vec2 p){
    float f=noise(p*349.7);
    return .75+.25*s(.17,.64,f);
}
