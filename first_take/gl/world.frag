in vec2 uv;
out vec4 pixel;
vec3 sky(vec3 d,vec2 q){
    vec3 sun=sunPos();
    float dist=length(d-sun);
    float h=max(0.,d.z);
    vec3 c=mix(vec3(.0065,.013,.022),vec3(.001,.002,.005),s(0.,.25,h));
    c+=vec3(.006,.033,.045)*gauss((q.x-.45)*2.)*gauss(q.y*3.);
    c+=vec3(.055,.026,.01)*gauss(dist*4.);
    vec3 blue=mix(vec3(.32,.415,.67),vec3(.14,.28,.43),s(.07,.38,h));
    vec3 dawn=mix(vec3(1.53,.69,.29),vec3(.94,.52,.47),s(0.,.09,h));
    dawn=mix(dawn,blue,s(.037,.19,h));
    float cloud=fb(vec2(d.x+d.y*.3,h*4.)*5.+vec2(.026*T,27.));
    float bands=fb(vec2(d.x-d.y*.37,h*6.)*11.-vec2(T*.043,7.1));
    float vapor=s(.34,.88,cloud*.72+bands*.28);
    dawn=mix(dawn,vec3(.76,.61,.65),vapor*.7);
    dawn+=vec3(.55,.28,.15)*s(.49,.82,vapor)*gauss((h-.08)*6.);
    dawn+=vec3(1.,.66,.34)*(.6*gauss(dist*3.6)+1.2*gauss(dist*12.)+2.9*gauss(dist*44.)+8.*(1.-s(.013,.0148,dist)));
    float az=dot(d,rightV);
    for(int k=0;k<4;k++){
        float a=float(k);
        float m=fb(vec2(az*9.2+a*3.9,11.+a*6.12));
        float height=(.017+.106*m+.016*noise(vec2(az*22.1,a+3.))-.021*a)*(.17+.90*s(.035,.41,abs(az+.074)));
        vec3 haze=mix(vec3(.85,.53,.45),vec3(.176,.19,.272),.26*a)+vec3(.37,.16,.04)*gauss(dist*4.);
        haze+=.22*vec3(1.,.66,.46)*gauss(h*63.);
        dawn=mix(dawn,haze,(1.-s(height-.002,height+.002,h))*.83);
    }
    dawn=mix(dawn,vec3(.99,.66,.53)+.21*warm*gauss(dist*6.),.42*gauss(h*113.));
    return mix(c,dawn,day);
}
float ripl(float r,float t){
    float b=r-.57*t;
    return (.43*sin(b*36.)+.19*sin(b*72.+2.)+.13*sin(13.*b+.5))*gauss(b*2.3)*s(-.5,1.1,t)/(1.+r*.3);
}
void main(){
    vec2 q=(uv-.5)*vec2(size.x/size.y,1.)-shift-jitter/size.y;
    if(T<22.15){
        vec3 shade=vec3(.0008,.0019,.0041);
        float fog=fb(q*3.+vec2(.17,.02)*T);
        float z=gauss(2.*length(q-vec2(.54,-.06)));
        float ca=gauss(4.*length(q-vec2(-.57+.157*T,-.19)));
        shade+=mix(honey*.029*ca+vec3(.004,.009,.011)*z,ice*.012*z+honey*.006*gauss(2.5*length(q+vec2(.63,.16))),s(8.,10.,T));
        shade*=.57+1.02*fog;
        pixel=vec4(shade,1.);
        return;
    }
    vec3 d=normalize(front+(q.x*rightV+q.y*upV)*(2.*F));
    float D=dot(d,front);
    vec3 c;
    float z=300.;
    if(d.z<-.0001 && eye.z>0.){
        z=-eye.z/d.z;
        vec3 p=eye+d*z;
        vec2 g=p.xy;
        float r=length(g)+.036*noise(g*2.8+T*.18)+.005*noise(g*9.-T*.5);
        vec2 axis=g/max(.0001,r);
        float rip=ripl(r,T-29.82)+ripl(r,T-32.7)+ripl(r,T-35.6)+ripl(r,T-39.9)+ripl(r,T-42.)+ripl(r,T-44.4)+ripl(r,T-47.3)+ripl(r,T-49.37)+ripl(r,T-53.6)+ripl(r,T-56.3);
        float dscale=1.-s(1.,26.,r);
        vec2 g2=g*mat2(.8,-.6,.6,.8);
        vec2 w=vec2(noise(g*vec2(4.9,8.)+T*.34),noise(g2*vec2(7.2,4.1)+T*.19))-.5;
        w+=.41*vec2(noise(g2*vec2(12.,24.)+T*.57),noise(g*vec2(29.,13.)-T*.65))-.205;
        w+=(vec2(noise(g*vec2(35.,67.)+T*.77),noise(g2*vec2(78.,26.)+T*.8))-.5)*.18;
        vec2 a=axis*(.061*rip+.004*sin(23.*r-3.*T)*exp(-r*.7))+w*(.011+.032*s(.45,4.,r));
        vec3 n=normalize(vec3(a*dscale,1.));
        vec3 v=reflect(d,n);
        vec3 sk=sky(v,q);
        float fres=pow(1.+min(0.,d.z),3.);
        vec3 pool=mix(vec3(.001,.002,.005),vec3(.008,.029,.054),day);
        pool+=mix(vec3(.023,.041,.062),vec3(.049,.077,.094),day)*(.34+.66*fb(g*.77+T*.06))*exp(-.4*r);
        float shad=exp(-sq(r/.77));
        c=mix(pool,sk,.023+fres*.63);
        c+=ice*(.09+.26*day)*abs(rip)*(.55+max(0.,dot(axis,vec2(.6,.8))));
        float glint=length(v-sunPos());
        c+=vec3(1.3,.77,.37)*day*(.28*gauss(glint*3.7)+.75*gauss(glint*11.)+5.1*gauss(glint*55.));
        c*=1.-.64*shad;
        c+=vec3(.068,.034,.016)*exp(-r*r*2.);
        if(shot==4 || shot==7 || shot==5){
            vec2 wobble=vec2(dot(n,rightV),dot(n-vec3(0,0,1),upV))*.5+vec2(w.x*.007,w.y*.012+.026*rip)*min(r*1.35,1.);
            vec2 at=uv+wobble*min(1.,r*1.4);
            vec4 refl=texture(src,at);
            c=mix(c,refl.rgb*.66,clamp(refl.a,0.,1.)*(.25+.64*fres)*(1.-s(1.5,3.5,r)));
        }
        c=mix(c,sky(vec3(d.xy,.001),q),s(10.,70.,r)*.86);
    }else{
        c=sky(d,q);
    }
    pixel=vec4(c,coc(z*D)*(shot==7?.18:1.));
}
