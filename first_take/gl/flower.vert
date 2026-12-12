layout(location=0) in vec2 param;
out vec3 P,N,tangent;
out vec2 position;
flat out float id;
uniform int kind;
vec3 stamen(float i,vec2 uv){
    vec3 r=hash31(i*.678+5.3);
    float k=pow((i+.34)/144.,.5);
    float ang=i*2.39996+.003*T;
    vec2 d=vec2(cos(ang),sin(ang));
    float grow=s(-.1,.96,opening+.12*r.y);
    float u=min(uv.x/.8,1.);
    float reach=k*(.155+.10*grow);
    float z=.095+(.518+.023*r.x-.186*k*k)*(.84+.28*grow)*u;
    vec2 xy=d*reach*(.28+.72*u*u)+vec2(.009*sin(T*1.2+z*6.+ang),.012*sin(T*.73+ang))*u;
    float thick=(.0013+.001*r.x)*(1.-.64*u);
    if(uv.x>=.8){
        float a=(uv.x-.8)*5.*PI;
        thick=(.007+.007*r.z)*sin(a);
        z+=.016*(1.-cos(a));
        xy+=.006*(1.-cos(a))*d;
    }
    return vec3(xy+thick*vec2(cos(TAU*uv.y),sin(TAU*uv.y)),z);
}
vec3 surface(float i,vec2 uv){return kind==0?petal(i,uv):stamen(i,uv);}
void main(){
    id=float(gl_InstanceID);
    position=param;
    P=surface(id,param);
    vec3 du=surface(id,param+vec2(.001,0.))-surface(id,param-vec2(.001,0.));
    vec3 dv=surface(id,param+vec2(0.,.002))-surface(id,param-vec2(0.,.002));
    tangent=normalize(du);
    N=normalize(cross(du,dv)+vec3(.000000000001));
    gl_Position=project(P*vec3(1.,1.,mirror==1?-1.:1.));
}
