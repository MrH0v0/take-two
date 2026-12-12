uniform int beads;
out vec3 color;
out vec2 loc;
out vec3 attr;
const int SEG=448;
float pulse(float u,float t,float k){return gauss((u-t)*k);}
const float golden=2.399963;
vec3 rosette(float i,float f,vec3 seed){
    float j=mod(i,11.);
    float k=(floor(i/11.)+.5)/26.;
    float a=TAU*j/11.+T*.45;
    float t=s(16.4,24.,T);
    float p=mix(.10,1.,s(16.,23.,T));
    float b=sin(PI*f);
    float ang=a+(1.-f)*(.61+(1.-t)*3.8)+(k-.5)*(.08+1.58*b)+.05*sin(f*5.+T*1.2+a);
    float rad=.004+(.277+.054*sin(8.*j)-.091*sq(2.*k-1.))*pow(max(0.,b),.73);
    rad*=1.+.28*sin(f*6.+a+T)*b;
    float x=rad*cos(ang);
    float y=(f-.5)*.71-.019+.12*sin(f*7.+a+T*.9)*b*(1.-t);
    float z=rad*sin(ang);
    vec3 pt=vec3(x,y,z);
    pt.yz=rot(.46-.36*t+.3*sin(t*3.14))*pt.yz;
    pt.xy=rot(-.44+.53*t)*pt.xy;
    pt*=.73+.27*p;
    pt.x+=.352;
    float turn=1.-s(.07*k,.91,(T-16.5)*.20+.35*f);
    vec3 start=vec3((f-.5)*2.44,.21*sin(5.*f+T+2.*k)+.19*cos(5.*f+.31*T+.3*j),.24*cos(f*8.+a));
    pt=mix(pt,start,turn);
    pt.x+=.195*pow(1.-f,4.)*(1.-t)*sin(T+j);
    if(T>19.65){
        vec3 G=petal(j,vec2(f,(k-.5)*1.96));
        vec3 proj=Vof(G);
        vec2 track=proj.xy/(proj.z*2.*F)+shift;
        float zz=proj.z-focus;
        pt=mix(pt,vec3(track*(1.+.31*zz),zz),s(19.65,22.95,T));
    }
    return pt;
}
vec3 thread(float i,float u,vec3 rnd){
    if(T>17.36)return rosette(i,u,rnd);
    float group=step(137.5,i);
    float j=i-group*138.;
    float k=j/137.;
    float x=(u-.5)*2.25;
    float a=(k-.5)*2.;
    float pace=T*.53;
    float z,y;
    vec3 solo=vec3(x,0.,0.);
    if(T<9.75){
        float join=-.57+.157*T;
        float away=x-join;
        float swell=.5+.5*sin(T*.78+3.*x);
        float width=1.-exp(-sq(3.1*away));
        float center=-.198+.094*cos(3.7*x+.47*T)-.093*sin(1.93*x-.36*T);
        z=width*(.17*sin(6.*x+pace+k*3.4)+.20*a+.019*(rnd.z-.5));
        y=center+width*((.082+.054*swell)*a+.043*sin(x*4.1+a*2.6-pace)+.0036*(rnd.y-.5));
        if(j<8.){z*=.06;y=center+width*.015*sin(4.*x+.67*T+j*.07);}
        if(group>0.){
            y=center+width*(.115*sin(x*3.4-pace+.8)+.015*a+.09);
            z=.32+.26*cos(5.*x+.9*T)+.025*a;
        }
        solo=vec3(x,y,z);
        if(T<8.1)return solo;
    }
    {
        float signG=group*2.-1.;
        float tau=T-9.;
        float join=.37-.08*sin(tau*.67);
        float offset=x-join;
        float wave=sin(3.74*offset+.39*sin(tau*.79));
        float shape=.095+.025*sin(tau+4.*x+signG);
        float squeeze=.18+.82*sqrt(.019+sq(sin(3.26*offset-.69*tau)));
        y=.015+signG*(.185*wave+.071*sin(6.4*offset-.39*tau))
          +shape*squeeze*(a+.34*sin(a*2.82+4.6*x+tau*.78+signG*3.))+.004*(rnd.y-.5);
        z=signG*(.18*cos(4.5*x+tau*.57)+a*.139)+.011*(rnd.x-.5);
        if(j<5.)z*=.21;
        if(j<5.)y+=.047+.001*j;
        y+=-.02-.12*x;
        vec2 yz=rot(.21*sin(tau*.67)-.075)*vec2(y,z);
        y=yz.x*.88-.127;z=yz.y;
    }
    vec3 duo=mix(solo,vec3(x,y,z),s(8.1,9.75,T));
    if(T>15.79)return mix(duo,rosette(i,u,rnd),s(15.79,17.36,T));
    return duo;
}
vec3 lens(vec3 p){p.xy/=1.+.31*p.z;return p;}
void main(){
    float num=float(gl_InstanceID);
    vec3 rnd=hash31(num+59.4);
    float u=float(gl_VertexID/2)/float(SEG);
    float i=num;
    float g=step(137.5,i);
    float j=mod(i,138.);
    float k=j/137.;
    float a=float(gl_VertexID%2)*2.-1.;
    float hot=0.;
    float bead=0.;
    if(beads==1){
        i=floor(hash11(num+5.33)*276.);
        j=mod(i,138.);k=j/137.;g=step(137.5,i);
        u=fract(.13*rnd.x+rnd.z+T*(.012+.022*rnd.y)*(1.-2.*g)+(.033+.105*rnd.y)*max(T-16.55,0.));
        if(num<1. && shot==0){u=(-.57+.157*T)/2.25+.5;i=0.;g=0.;bead=1.;}
        if(num<2. && shot==1){i=num*138.+2.;g=num;u=(.16+.104*(T-9.))*(1.-num)+num*(.83-.094*(T-9.));bead=.5;}

    }
    vec3 seed=hash31(i+59.4);
    vec3 p=lens(thread(i,u,seed));
    float co=abs(p.z)*mix(.036,.008,s(16.1,17.3,T));
    float lumin=.04+.96*pow(seed.x,5.);
    vec3 metal=mix(vec3(.94,.42,.121),vec3(1.,.83,.53),.28+.72*seed.y);
    if(g>.5) metal=mix(vec3(.15,.44,.85),vec3(.76,.95,1.),seed.y);
    float pulseU=0.;
    float core=1.-step(7.5,j);
    if(shot==0){
        float track=(-.57+.157*T)/2.25+.5;
        hot=pulse(u,track,13.);
        pulseU=pulse(u,fract(.23*T+.83-.085*k),26.);
        if(g>.5){lumin*=.14;core=0.;}
        else lumin*=.47+.4*s(1.,7.,T);
    }
    if(shot==1){
        float head=mix(.16+.104*(T-9.),.83-.094*(T-9.),g);
        hot=pulse(u,head+.064*k*(2.*g-1.),18.);
        pulseU=pulse(u,fract(.16*(T-9.)*(1.-2.*g)-.15*k),16.);
        if(g>.5) lumin*=.14+.86*s(8.89,10.4,T);
    }
    if(T>15.68){
        float progress=s(15.68,17.38,T);
        vec3 old=metal;
        core=1.-step(1.,mod(i,26.));
        hot=pulse(u,.26+.45*sin(3.*u+T*1.4+.571*mod(i,11.)),7.);
        pulseU=pulse(u,fract(T*.29+i*.091),18.);
        metal=mix(warm*vec3(1.,.79,.49),vec3(.39,.76,1.),s(.08,.8,u+.23*sin(.571*i+.44*T)));
        metal=mix(old,metal,progress);
        lumin*=.83;
    }
    float intensity=(.119+core*.74+1.11*hot+.47*pulseU)*lumin*1.43;
    intensity*=.46+.54*sq(sin(.63*T+8.22*u+7.*seed.x));
    float w=(.00031+.00032*seed.z+.00015*core);
    vec2 xy=p.xy;
    if(beads==0){
        float du=.0004;
        vec2 d=lens(thread(i,min(1.,u+du),seed)).xy-lens(thread(i,max(0.,u-du),seed)).xy;
        vec2 tang=normalize(d+vec2(.00000001,0.));
        float width=max(.83/size.y,w+co);
        xy+=vec2(-tang.y,tang.x)*a*width*2.5;
        color=metal*intensity*w/width;
        loc=vec2(a*2.5,0.);
        attr=vec3(0.);
    }else{
        float r=.00037+.00116*pow(rnd.y,5.)+.00052*hot;
        if(bead>0.)r=mix(.001,.009,bead);
        float width=max(.91/size.y,r+co*.74);
        vec2 local=vec2(a,gl_VertexID<2?-1.:1.);
        xy+=local*width*3.3;
        loc=local*3.3;
        float alpha=sq(r/width);
        color=metal*(.25+hot*2.+pow(.5+.5*cos(5.1*T+num*.6),9.)*4.)*alpha;
        color*=s(.0,.1,u)*(1.-s(.9,1.,u));
        if(bead>0.)color=metal*2.8*(1.-s(8.45,9.,T)+s(9.,9.7,T))*(1.-s(15.54,16.45,T));
        attr=vec3(bead,alpha,rnd.z);
    }
    if(T>15.35 && T<18.)color*=.84+.16*sq(cos((T-15.35)*1.185));
    if(num>=2150. && beads==1)color*=s(16.5,17.5,T);
    if(num>=276. && beads==0)color*=s(16.5,17.5,T);
    if(shot>=2){color*=mix(s(.0,.15,u)*(1.-s(.87,.9999,u)),1.,s(20.,22.,T))*(1.-s(22.92,25.55,T));}
    gl_Position=vec4((xy+jitter/size.y)*vec2(2.*size.y/size.x,2.),0.,1.);
}
