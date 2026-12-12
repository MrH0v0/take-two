in vec2 uv;
out vec4 pixel;
vec3 stockPaper(vec2 p){
    float weft=fabric(p);
    float grain=hash12(floor(p*1617.))-.5;
    vec3 paperWhite=mix(vec3(.899,.776,.585),vec3(.95,.873,.722),.16+.73*fb(.9*p));
    return paperWhite*(1.+.085*weft+.061*grain);
}
void main(){
    vec2 q=(uv-.5)*vec2(size.x/size.y,1.)-shift-jitter/size.y;
    vec3 d=normalize(front+(q.x*rightV+q.y*upV)*(2.*F));
    float z=(groundZ-eye.z)/min(-.00000001,d.z);
    vec3 p=eye+d*z;
    float sun=dot(d,-beam);
    vec2 l=uv-.5;
    vec3 night=vec3(.004,.003,.002)+vec3(.002,.009,.013)*s(.03,.86,uv.y);
    float amber=gauss(length(l-vec2(-.37,.16))*3.1);
    float cyan=gauss(length(l-vec2(.44,.21))*4.2);
    float dust=fb(q*2.4+vec2(T*.042,T*.011));
    night+=(vec3(.19,.044,.005)*amber+vec3(.025,.098,.14)*cyan)*(.18+.83*dust);
    night+=vec3(1.,.57,.24)*pow(sat(sun),37.)*.26;
    if(shot==3||shot==4||shot==5)night*=.47;
    if(shot==4){
        float heat=gauss((T-20.)*2.28);
        float core=gauss(3.2*length(uv-vec2(.5,.481)));
        night+=vec3(1.7,.031,.002)*heat+.45*vec3(.063,.24,.48)*core*gauss((T-22.76)*1.85);
    }
    if(paper<.00001 || d.z>=-.0001){pixel=vec4(night,0.);return;}
    float r=length(p.xy);
    vec2 g=p.xy;
    float shadow=vis(p,shot==0?.0012:mix(.006,.0028,s(47.5,50.5,T)),.0006);
    float shadowWide=vis(p,shot==0?.005:.022,.0004);
    float sunlit=.13+.87*(.22*shadowWide+.78*shadow);
    if(T>46.){
        float below=0.;
        for(float i=.5;i<12.;i++){
            float Z=i/12.*.54;
            vec2 com=lamp(p+vec3(0,0,Z)).xy*.5+.5;
            vec2 o=vec2(cos(2.4*i),sin(2.4*i))*.0057*sqrt(i/12.);
            float under=texture(prevZ,com+o).r;
            below+=1.-s(.0003,.0058,abs(under-(lamp(p+vec3(0,0,Z)).z*.5+.5)));
        }
        sunlit*=1.-.314*sat(below*.31)*s(49.,50.53,T);
    }
    float ambient=1.;
    vec3 c=stockPaper(g);
    if(shot==0){
        vec2 at=(g/vec2(1.94,1.08))+.5;
        float gr=stampAt(guide,at);
        float contact=gauss((g.y-.03*g.x)*2.9);
        ambient*=1.-.136*contact;
        c*=.71+.44*gauss(length(g-.2)*1.8);
        c=mix(c,vec3(.042,.027,.012),gr*.84);
        vec2 cm=g*vec2(24.,1.);
        float measure=step(.464,abs(g.y))*step(abs(g.y),.487)*s(.91,.97,cos(cm.x*PI));
        c*=1.-.41*measure;
    }else if(shot==2){
        c=mix(vec3(.84,.69,.45),vec3(1.55,1.18,.79),.5+.4*gauss(length(l)*2.));
    }else{
        vec2 mapped=(rot(-.056)*(g-vec2(4.37,.07)))/vec2(4.19,3.28)+.5;
        vec2 pad=rot(-.056)*(g-vec2(1.77,0.));
        float xdist=box(pad,vec2(5.15,2.36),.044);
        float fibers=.003*fabric(g*.2);
        float margin=1.-s(-.007,.007,xdist+fibers);
        vec3 wood=mix(vec3(.098,.044,.021),vec3(.289,.13,.059),.53+.42*sin(fb(g*vec2(.27,13.))*10.+4.*g.y)+.04*noise(g*117.));
        vec3 table=wood*(1.-.67*gauss((xdist-.031)*8.));
        float beamline=g.y-.57*g.x+1.64+.21*sin(T*.46);
        float shade=s(-1.34,.77,beamline);
        c*=.83+.38*shade;
        c+=vec3(.37,.16,.055)*gauss(beamline*.81);
        c*=1.-.081*gauss((pad.x-.41)*73.);
        c+=.051*gauss((pad.x-.439)*67.);
        c*=1.-.086*gauss((xdist+.038)*110.);
        float ink=stampAt(letter,mapped);
        float stroke=stampAt(pencil,mapped);
        float post=stampAt(stamp,mapped);
        float xx=mapped.x;
        float yy=mapped.y;
        float write=1.-s(T-.17,T+.03,36.03+xx*1.28);
        if(yy<.684)write=1.-s(T-.16,T+.04,37.12+xx*1.32);
        if(yy<.516)write=1.-s(T-.16,T+.04,38.32+xx*1.40);
        if(yy<.328)write=1.-s(T-.17,T+.05,39.61+xx*1.41);
        float pen=1.-s(T-.13,T+.07,40.88+xx*.77);
        float rag=.988+.012*noise(g*199.);
        vec3 red=vec3(.67,.02,.004);
        c=mix(c,yy>.32?vec3(.002,.006,.019):red*.81,ink*write*rag);
        c=mix(c,red,stroke*pen*rag);
        c=mix(c,vec3(.445,.018,.004),post*s(41.93,42.,T)*min(1.,.74+.43*noise(g*126.)));
        if(T>=38.79){
            vec2 note=(mapped-vec2(.785,.431))/vec2(.31,.216)+.5;
            float n=min(38.,floor((T-38.79)*12.));
            float flower=drawAt(n,note);
            c=mix(c,vec3(.79,.012,.009),s(.08,.58,flower));
        }
        c=mix(table,c,margin);
        vec2 wnd=rot(-.63)*(g-vec2(.07*T-2.4,.075*(T-38.)));
        float sill=.4*gauss((wnd.y+4.67)*1.91)+.43*gauss((wnd.y-2.91)*2.31);
        float tree=s(.26,.73,fb(wnd*.79+.049*sin(.59*T+wnd.yx)))*s(2.78,5.4,length(g-vec2(1.6,-.03)));
        c*=mix(vec3(1.),vec3(.51,.546,.654),sat(sill+.63*tree));
        ambient*=1.-(.49-.318*s(44.,47.,T))*gauss(r*.54);
        float leak=gauss(length(vec2(g.x+.79,.57*g.y-1.2))*.93);
        c+=vec3(.245,.132,.054)*leak*(1.-.72*s(43.,47.,T));
    }
    c*=mix(vec3(.21,.235,.34),vec3(1.,.984,.948),sunlit)*ambient;
    c*=1.-.18*dot(l,l);
    pixel=vec4(mix(night,c,paper),mix(.0,coc(z*dot(d,front)),paper));
}
