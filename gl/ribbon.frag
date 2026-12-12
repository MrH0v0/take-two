in vec3 P,N;
in vec4 tex;
out vec4 pixel;
vec3 frame(float index,vec2 p){
    float i=mod(index,1440.);
    vec2 cell=vec2(mod(i,32.),44.-floor(i/32.));
    vec2 pad=vec2(.011,.02);
    vec2 uv=(cell+clamp(p,pad,1.-pad))/vec2(32.,45.);
    vec3 img=textureGrad(src,uv,dFdx(tex.xy)*vec2(1.05,1.42)/vec2(32.,45.),dFdy(tex.xy)*vec2(1.05,1.42)/vec2(32.,45.)).rgb;
    return img;
}
uniform int hasArchive;
uniform sampler2D history, gate, rush1, rush2, rush3;
vec3 plate(sampler2D sheet, vec2 wh, float card, vec2 p){
    vec2 cell=vec2(mod(card,wh.x),wh.y-1.-floor(card/wh.x));
    vec2 uv=(cell+clamp(p,vec2(.012,.020),vec2(.988,.98)))/wh;
    vec2 coef=vec2(1.04,1.42)/wh;
    return textureGrad(sheet,uv,dFdx(tex.xy)*coef,dFdy(tex.xy)*coef).rgb;
}
vec3 historical(float card,vec2 p){
    // Three bits of the emulsion are still in motion, each with its own film gate.
    float secs=T-(shot==3?13.5:(shot==4?20.:(shot==5?23.5:26.)));
    if(shot>=6)secs=(T-26.)*.90;
    float n=floor(24.*clamp(secs,0.,3.958));
    if(card==64.)return plate(rush1,vec2(12.,8.),n,vec2(.283+.365*p.y,1.-p.x));
    if(card<.5)return plate(rush1,vec2(12.,8.),n,p);
    if(card<1.5)return plate(rush2,vec2(12.,8.),n,p);
    if(card<2.5)return plate(rush3,vec2(12.,8.),n,p);
    return plate(history,vec2(10.),card,p);
}
float hubholes(vec2 u){
    float r=u.x;
    float f=mod(u.y+.1,TAU/6.)-PI/6.;
    return length(vec2(r*cos(f)-.207,r*sin(f)))-.061;
}
vec3 shine(vec3 v,vec3 n,vec3 r,float d){
    float a=dot(r,normalize(vec3(-.45,-.23,.87)));
    float b=dot(r,normalize(vec3(.69,.68,.25)));
    float h=dot(r,normalize(vec3(-.27,.95,.15)));
    float key=dot(r,beam);
    vec3 col=vec3(.95,.97,1.)*(gauss(6.*(a-.55))*.19+gauss(36.*(a-.6))*.65)*s(-.83,.2,r.x);
    col+=vec3(1.,.61,.26)*(.79*gauss((b-.19)*22.)+.17*gauss((b-.18)*7.))*s(-.14,.48,r.y);
    col+=vec3(.29,.69,1.)*(.22*gauss(12.*h)+.72*gauss(53.*(h-.002)))*s(.1,.85,r.z);
    col+=vec3(1.,.86,.67)*(2.2*gauss((1.-key)*88.)+.14*gauss((1.-key)*6.));
    col+=vec3(.69,.78,1.)*(.08+.24*gauss(2.*(r.x-.24)))*s(.1,.97,r.z);
    return col;
}
void main(){
    vec2 st=tex.xy;
    int kind=int(tex.z+.5);
    float hd=hole(st);
    float mark=(T-46.99)-1.18*tex.w;
    float sealing=s(-.18,.22,mark);
    if(kind!=3 && hd<0. && (kind!=4 || hd<-.202*sealing))discard;
    if(kind==3 && hubholes(st)<0.&&tex.w>.224)discard;
    if(depthPass==1)return;
    vec3 view=normalize(eye-P),n=normalize(N);
    bool back=dot(n,view)<0.;
    if(back)n=-n;
    vec3 reflectV=reflect(-view,n);
    float nv=clamp(dot(view,n),0.,1.);
    float rim=pow(1.-nv,3.7);
    float delta=abs(dot(n,beam));
    float shadow=vis(P,.00175,.00086+.00042*(1.-delta));
    float z=1./gl_FragCoord.w;
    if(kind==3){
        float lathe=sin(1593.*st.x);
        float theta=st.y-.73*min(T,34.);
        float spin=.62+.37*sin(3.*theta+2.*st.x)+.13*cos(7.*theta);
        vec3 gold=mix(vec3(.62,.25,.068),vec3(1.,.71,.305),s(.12,.95,spin));
        vec3 res=gold*(.125+.32*delta+.32*spin+.06*lathe+shine(view,n,reflectV,rim)*1.45);
        res+=gold*pow(max(0.,cos(5.*theta)),13.)*1.19;
        res*=.25+.75*shadow;
        res*=1.-.69*gauss((st.x-.29)*360.);
        res*=1.-.65*gauss((st.x-.115)*480.);
        if(st.x<.051 && abs(sin(st.y+1.12)*st.x)<.007)res*=.089;
        res+=gold*gauss(hubholes(st)*370.)*.78;
        pixel=vec4(res,coc(z));return;
    }
    vec2 p=vec2(fract(st.x),st.y+.5);
    vec2 pp=(p-.5)/vec2(.959,.704)+.5;
    float bx=box(p-.5,vec2(.4795,.352),.0135);
    float idx=floor(st.x);
    float dither=hash12(floor(st*vec2(1050.,790.)));
    // Physical reel and signed frame number, shared by the entire width of an exposure.
    float pitch=shot==3?182.:(shot==4?167.:(shot==5?124.:131.));
    float offset=shot>=6?20.:0.;
    float reel=floor((idx-offset)/pitch+.5);
    float exposureID=idx-offset-pitch*reel;
    float date=0.;
    vec3 negative=frame(idx,pp);
    if(kind==1){
        if(abs(idx)<.1)negative=texture(frameA,pp).rgb;
        if(idx==1.)negative=texture(frameB,pp).rgb;
        if(idx==-1.)negative=texture(frameC,pp).rgb;
    }
    if((kind==0||kind==4) && hasArchive==0){
        if(idx>=1271.||idx<164.|| (idx>239.&&idx<378.))negative=frame(694.+mod(11.*idx,537.),pp);
        negative=pow(max(negative,0.),vec3(.85));
    }
    if((kind==0||kind==4) && hasArchive==1){
        float strip=reel+(shot==3?0.:(shot==4?8.:(shot==5?13.:24.)));
        vec3 cut=floor(texelFetch(gate,ivec2(32.+exposureID,34.-strip),0).rgb*255.+.5);
        vec2 q=pp;
        if(back)q.y=1.-q.y;
        if(cut.g>.5)q=1.-q;
        negative=historical(cut.r,q);
        date=cut.b+2000.;
    }
    if(kind==2 && hasArchive==1){
        float change=s(8.74,9.47,T-.047*mod(idx,45.)-.16*sin(floor(idx/45.)*.23));
        float cell=floor(hash11(idx*1.59+62.5)*90.);
        vec3 contact=plate(history,vec2(10.),cell,pp);
        float energy=dot(contact,vec3(.24,.66,.1));
        contact*=.535/(.71+energy*.72);
        negative=mix(negative,contact,change);
    }
    vec3 base=pow(max(vec3(.003),negative),vec3(2.05));
    if(shot==3 && mod(idx,182.)>171. || shot==3 && mod(idx,182.)<10.){
        float seq=mod(floor(idx*3.+(T-13.5)*8.),48.);
        float sampleP=drawAt(seq,pp);
        if(mod(floor((idx+45.)/182.),7.)==0.)
             base=mix(vec3(.95,.72,.42),vec3(.69,.01,.002),sampleP);
    }
    float heat=.11+.78*sq(.5+.5*sin(idx*19.97+1.1));
    float frameLight=(1.-s(-.002,.001,bx));
    vec3 acetate=vec3(.047,.013,.004)*(.52+heat)+vec3(.006,.004,.006);
    float band=abs(st.y);
    if(band>.358)acetate*=.71;
    if(kind==0||kind==4)acetate+=vec3(.11,.023,.003)*(.18+heat*.77)*s(.28,.49,band);
    vec3 c=mix(acetate,base,frameLight);
    if(kind==2 && back){
        vec3 red=tex.w>.5?vec3(.91,.036,.008):vec3(.087,.043,.026);
        c=mix(.71*red,red,frameLight);
    }
    float gridMark=0.;
    if(st.y>.452){
        gridMark=stampAt(src2,vec2(p.x,(st.y-.453)*22.8));
    }
    if(st.y<-.453){
        vec2 at=vec2((p.x-.075)*35.,(st.y+.495)*24.);
        float n0=mod(floor(st.x)+1440.,1440.)+1.;
        if(date>0.)n0=date;
        if(kind==1)n0=idx==0.?1431.:(idx==1.?1091.:(idx==-1.?1231.:n0));
        float j=floor(at.x);
        if(j>=0.&&j<4.)gridMark=num(n0/pow(10.,3.-j),vec2(fract(at.x),at.y));
        if(p.x>.74&&p.x<.969)gridMark=max(gridMark,step(.42,hash11(floor(p.x*168.)+idx*10.)));
    }
    float glowline=gauss((abs(st.y)-.485)*650.)*.6+gauss((band-.357)*750.)*.28;
    float shineH=gauss((hd-.012)*58.)+gauss((band-.497)*890.);
    float ridge=gauss((bx-.001)*650.);
    float nick=pow(hash11(floor(st.y*1755.+.31*noise(10.*st))),79.)*s(.3,.86,noise(st*vec2(7.,13.)));
    float luster=.57+.58*delta;
    if(kind==1)luster=1.23;
    if(kind==0||kind==4)luster*=.89+.51*pow(.5+.5*cos(idx*2.13-.82*T),3.);
    float shade=mix(.25+.75*shadow,.71+.29*shadow,1.-paper);
    c*=luster*(.917+dither*.14)*shade;
    c+=vec3(1.,.52,.106)*(gridMark*(.71+.82*(1.-paper))+.21*nick+.18*glowline+.135*ridge);
    vec3 spec=shine(view,n,reflectV,rim);
    vec3 wave=.63+.37*spectral(.7*sin(st.x*3.)+band*9.+reflectV.x*4.-.29*T);
    c+=spec*wave*(.035+.23*rim+.101*float(kind==0||kind==4))*(.32+.68*shadow);
    c+=(vec3(.88,.44,.12)*(.11+.73*rim)+spec*.67)*shineH;
    c+=vec3(.061,.143,.235)*pow(1.-nv,6.);
    c+=vec3(.091,.029,.005)*s(.36,.497,band)*(1.-paper);
    if(kind==0||kind==4){
        c+=vec3(.069,.016,.002)*heat*(.38+.52*delta)*(1.-paper);
        c+=vec3(.062,.21,.353)*s(.8,1.,-reflectV.x)*smoothstep(.5,1.,reflectV.z);
    }
    if(shot==4 || shot==5){
        float run=gauss((mod(st.x*1.53+T*2.29,8.)-4.)*1.4);
        float hot=s(.1,.93,cos(st.x+.58*T+P.y*1.2));
        float film=s(.345,.37,abs(st.y));
        vec3 blue=vec3(.044,.43,.64);
        vec3 flame=vec3(1.,.13,.012);
        vec3 color=mix(blue,flame,.46+.53*sin(idx*.26+T*1.17));
        c*=mix(vec3(.38,.50,.73),vec3(1.08,.78,.595),hot);
        c+=color*(spec*(.38+.31*film)+(.32*shineH+film*.47)*(.26+.62*hot)+.47*run*film);
        c+=vec3(1.56,.28,.052)*pow(run,4.)*(.021+.83*film);
        c+=color*pow(rim,2.)*.37;
        c+=vec3(.65,.88,1.)*gauss(34.*(dot(reflectV,normalize(vec3(.59,-.341,.816)))-.268))*(.13+.18*rim);
    }
    if(kind==4){
        // Reflections in black enamel. Two broad softboxes and a fine gilded window.
        vec3 R=reflectV;
        float k=dot(R,normalize(vec3(.57,-.46,.683)));
        float rimlight=pow(1.-nv,3.);
        float cap=s(.63,.96,n.z);
        float polish=s(.15,.93,abs(n.z));
        float a=dot(R,normalize(vec3(-.28,.36,.89)));
        float b=dot(R,normalize(vec3(.64,.46,.63)));
        float roll=dot(R,normalize(vec3(.36,.88,-.271)));
        float track=dot(R,normalize(vec3(.83,-.36,.52)));
        float fin=.79+.21*noise(vec2(1694.*P.z,st.x*11.));
        float curve=dot(R,normalize(vec3(-.85,.2,.51)));
        float crown=pow(max(0.,a),13.)*.5+pow(max(0.,b),13.)*.35;
        float shadeL=vis(P,.0042,.0012);
        vec3 carbon=mix(vec3(.0013,.0026,.0054),vec3(.006,.009,.015),.5+.5*n.z);
        carbon*=.74+.26*delta;
        float rail=s(.406,.487,abs(st.y));
        vec3 cool=vec3(.61,.815,1.);
        vec3 warm=vec3(1.,.76,.51);
        vec3 boxing=cool*(.073*crown+.122*gauss((roll-.526)*10.)+.049*gauss((roll-.48)*4.));
        boxing+=vec3(1.,.939,.859)*(.133*gauss(14.*(track-.116))+.115*gauss(49.*(track-.18)))*s(-.74,.38,R.z);
        boxing+=warm*(.23*gauss(24.*(curve-.699))+.49*gauss(72.*(curve-.733)))*s(-.22,.68,R.y);
        boxing+=cool*.18*pow(max(0.,k),39.);
        boxing+=warm*(.38*pow(sat(dot(R,beam)),18.)+2.2*pow(sat(dot(R,beam)),164.));
        boxing+=warm*.045*gauss((R.z+.6)*3.4)*fin;
        float edgeGlint=gauss((abs(st.y)-.46)*114.)*.27*pow(sat(.5+.5*sin(2.59*st.x-.49*T)),2.);
        float gloss=1.-.37*s(-.92,-.43,R.z);
        float edge=gauss((abs(st.y)-.464)*95.);
        float topgloss=dot(R,normalize(vec3(.711,.34,.625)));
        float window=.17*gauss((topgloss-.72)*15.)+.57*gauss((topgloss-.738)*70.);
        float window2=.77*gauss((roll+.37)*45.)+.214*gauss((roll+.4)*12.);
        vec3 ref=boxing*gloss+cool*window2+.84*warm*window;
        float brushing=.77+.23*fin;
        vec3 enamel=carbon+ref*(.16+1.06*rail+.48*rimlight)*brushing;
        enamel+=mix(cool,warm,s(.0,.21,n.y))*(edgeGlint+.93*edge*(.21+.79*sq(.5+.5*cos(3.71*st.x-.43*T))));
        enamel+=vec3(.039,.046,.057)*rimlight;
        enamel*=mix(.225,1.,.42*shadeL+.58*shadow);
        enamel*=mix(.66,1.,s(.10,.31,P.z));
        enamel*=1.+.034*(dither-.5);
        // In the light the original exposure is first fully legible and then seals up.
        float tracer=gauss(mark*13.);
        float shiver=gauss(mark*5.);
        float burn=s(.342,.451,abs(st.y));
        c=mix(c,enamel,sealing);
        c+=vec3(1.,.613,.273)*(tracer*(.51+1.01*burn)+shiver*.163);
        c+=vec3(1.,.802,.572)*tracer*gauss((mark-.008)*51.)*1.48;
    }
    pixel=vec4(c,coc(z));
}
