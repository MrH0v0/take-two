vec3 petal(float i,vec2 uv){
    float u=clamp(uv.x,.00001,.99999),v=clamp(uv.y,-1.,1.);
    float inner=step(5.5,i);
    vec3 r=hash31(i+125.1);
    float a0=(2.*(i-inner*6.)+inner)*TAU/11.+.12+.058*(r.z-.5);
    float n=mod(i*7.,11.);
    float o=s(.036*n,.66+.034*n,opening);
    float bend=s(.08,.94,opening+.085*(r.x-.5)-.13*inner);
    float drift=.5+.5*sin(T*.69+i*5.48);
    float sizeV=(1.-.135*inner)*(.94+.095*r.y);
    float curve=sin(PI*u);
    float theta=a0+.16*(1.-o)*(1.-u)+(.14+.052*r.y)*u+.022*sin(T*.37+i*2.4+3.*u)*u;
    vec2 ex=vec2(cos(theta),sin(theta)),ey=vec2(-ex.y,ex.x);
    float f=pow(max(.0001,sin(PI*pow(u,1.25))),.675);
    float width=mix(.235-.045*inner,.328-.027*inner,bend)*(.95+.1*r.z)*f;
    float folded=.018+(.345-.077*inner)*pow(curve,.84)+.032*u;
    float spread=.009+(1.24*u-.06*sin(3.6*u))*sizeV;
    float radial=mix(folded,spread,o);
    float az=.008+u*(1.18-.10*inner)*(.955+.09*r.x);
    float rise=.020+.137*pow(u,.54)+(.18+.15*r.x+.228*inner)*u*u
                +(.083+.038*inner)*sin(5.7*u-.26)+.045*sin(9.*u+i)*u
                +.065*drift*u*u+.025*sin(T*.54+i)*curve;
    float z=mix(az,rise,o);
    // A keel, the rolled lip and a small undulation at the edges.
    float crease=.09*sq(v)+.023*pow(abs(v),6.)-.029*gauss(4.*v)
        +(.042+.025*r.z)*v*sin(u*6.2+i+T*.42)+.020*sq(v)*sin(17.*u+v*4.+i+T*.52)
        +.014*sin(10.5*v+.69*sin(4.*u)+i*.6)*f;
    crease*=f;
    radial-=crease*(1.-.83*o)+.045*v*v*f*o;
    z+=crease*(.26+.74*o)+.005*sin(2.*T+i+6.*u)*f;
    vec2 xy=ex*radial+ey*(width*v+.048*f*sin(4.4*u+i+T*.26));
    return vec3(xy,z);
}
