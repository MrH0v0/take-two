in vec2 uv;
out vec4 pixel;
uniform float weight;
float strokeCircle(vec2 q,float radius,float thick,float amt){
    float phi=fract((atan(q.y,q.x)-.48)/TAU);
    float radius0=radius+.005*sin(phi*TAU*3.)+.002*sin(phi*TAU*8.);
    float stroke=1.-s(thick*.67,thick*1.21,abs(length(q)-radius0));
    return stroke*(1.-s(amt-.007,amt+.005,phi))*(.83+.17*noise(q*386.));
}
vec3 leaderArt(vec2 q,float t){
    float wedge=fract(.25-atan(q.y,q.x)/TAU);
    float sweep=fract(t);
    float face=1.-s(.44,.443,max(abs(q.x)*.54,abs(q.y)));
    float boxedge=box(vec2(abs(q.x)-.855,fract((q.y+.5)*9.)-.5)*vec2(1.,.111),vec2(.022,.026),.005);
    vec3 burn=mix(vec3(1.,.809,.56),vec3(.87,.056,.009),s(.134,.14,t));
    float phase=step(.995,fract(t*3.));
    vec3 base=vec3(.023,.01,.006);
    vec3 c=mix(base,burn,face);
    c*=.74+.26*step(sweep,wedge);
    float d=length(q);
    float grid=1.-s(.0005,.00235,min(abs(q.x),abs(q.y)));
    c*=1.-grid*.76;
    c=mix(c,vec3(1.,.95,.77),1.-s(.0014,.0032,min(abs(d-.359),abs(d-.337))));
    float type=stampAt(leader,vec2(q.x*.5+.5,q.y+.5));
    if(q.x>.424){
        float n=clamp(floor(t*12.)+20.,0.,38.);
        vec2 mark=(q-vec2(.602,.006))*vec2(1.18,2.043)+vec2(.5,.51);
        type=s(.025,.68,drawAt(n,mark));
    }
    c=mix(c,vec3(.012,.008,.006),type);
    c=mix(c,vec3(1.16,.89,.55),1.-s(-.002,.002,boxedge));
    return c;
}
vec3 grade(vec3 x){
    vec3 q=max(vec3(0.),x);
    vec3 d=(q*(1.77*q+.19))/(q*(1.74*q+.64)+.269);
    return pow(clamp(d,0.,1.),vec3(.457));
}
vec3 diffusion(vec2 p,float z){
    vec2 o=exp2(z)*vec2(.6)/size;
    return .25*(textureLod(src,p+o,z).rgb+textureLod(src,p-o,z).rgb+textureLod(src,p+vec2(o.x,-o.y),z).rgb+textureLod(src,p+vec2(-o.x,o.y),z).rgb);
}
void main(){
    vec2 p=(uv-.5)*vec2(size.x/size.y,1.);
    vec2 q=p;
    float tick=floor(T*24.);
    vec2 wig=(vec2(hash11(tick+.9),hash11(tick*.71))-.5);
    vec3 a=textureLod(src,uv,0.).rgb;
    vec3 glow=diffusion(uv,2.)*.35+diffusion(uv,4.)*.32+diffusion(uv,5.)*.22+diffusion(uv,6.)*.11;
    a=a*.902+glow*.115;
    a+=vec3(.071,.022,.004)*glow.r*glow.r;
    if(shot==0){
        // red wax on the glass of the viewer
        vec2 coord=uv+vec2(.033,.042);
        float mask=stampAt(editor,coord)*s(.585,.6,coord.y);
        mask*=1.-s(T-.085,T+.04,2.27+1.15*sat((coord.x-.58)*2.5)+.31*step(coord.y,.67));
        float hand=strokeCircle(rot(-.12)*(q-vec2(.206,-.021))*vec2(.71,1.14),.15,.006,s(1.59,2.29,T));
        hand+=.61*strokeCircle(rot(-.14)*(q-vec2(.207,-.021))*vec2(.714,1.18),.155,.0023,s(2.12,2.46,T));
        float slash=1.-s(.005,.008,abs(q.x-.125*q.y+.002*sin(q.y*31.)));
        slash*=s(-.34,-.32,q.y)*(1.-s(.34,.37,q.y))*s(4.366,4.74,T+.45*q.y);
        a=mix(a,signature(),sat(hand+mask+slash)*(.72+.28*noise(q*397.))*(1.-s(4.72,5.05,T)));
    }
    if(shot==1){
        q+=wig*.012;
        a=leaderArt(q,T-5.5);
        a*=.92+.19*hash11(tick*.47);
        a+=.23*pow(noise(vec2(q.x*357.+wig.x,q.y*1.3)),9.);
    }
    if(T>=16. && T<20.){
        float f=clamp(floor((T-16.)*12.),0.,47.);
        float clos=s(19.12,20.,T);
        float zoom=1.+.036*s(16.,18.55,T)+6.2*pow(clos,3.);
        vec2 st=rot(.016*sin(f*.23)+.015-.30*clos)*(p+wig*.006)/zoom;
        vec2 cell=st*vec2(.64,1.14)+vec2(.5,.5+.203*clos);
        float card=box(cell-.5,vec2(.489,.486),.019);
        float edge=1.-s(-.001,.0015,card);
        float H=hole(vec2(st.y*.802+.5,.407+(abs(st.x)-.808)*1.23));
        float pen=drawAt(f,cell);
        float pressed=s(.07,.8,pen);
        vec3 page=vec3(.95,.806,.597)*(1.+.072*fabric(cell*1.7)+.029*noise(cell*27.)-.09*length(p));
        vec3 ink=mix(vec3(.009,.013,.017),vec3(.72,.014,.006),s(.191,.236,cell.y));
        page=mix(page,ink,pressed*(.92+.08*noise(cell*898.)));
        float sl=1.-s(.0,.0012,abs(abs(cell.y-.5)-.452));
        page*=1.-.15*sl;
        a=mix(vec3(.049,.012,.004),page,edge);
        a+=vec3(.29,.087,.015)*gauss((p.x+.81)*6.);
        if(H<0. && edge<.1) a=vec3(.92,.72,.45);
        a+=vec3(.855,.32,.045)*s(.841,.847,abs(st.x))*stampAt(src2,vec2(fract(st.y+.55),(abs(st.x)-.845)*36.));
        vec2 zc=vec2((cell.x-.813)*29.,(cell.y-.109)*15.);
        if(abs(zc.x-1.)<=1. && abs(zc.y-.5)<.5){
            float nn=num((f+1.)/(zc.x<1.?10.:1.),vec2(fract(zc.x),zc.y));
            a*=1.-nn*.55;
        }
        a*=.96+.058*hash11(f+.3);
        a=mix(a,vec3(.76,.024,.003),s(19.87,20.,T));
    }
    float matte=1.-.34*dot(p,p);
    a*=matte*exposure;
    float splice=gauss((T-5.486)*15.)+gauss((T-7.49)*27.)+.58*gauss((T-23.5)*16.)+.54*gauss((T-35.61)*3.7);
    a+=vec3(1.57,.43,.061)*splice*(.24+gauss((q.x+.55+q.y*.23)*1.52));
    vec3 c=grade(a);
    float grain=hash12(gl_FragCoord.xy+fract(tick*.37)*501.)+hash12(gl_FragCoord.yx+fract(tick*.633)*81.)-1.;
    c+=grain*(.015+.019*float(shot==1));
    c=mix(c,vec3(.018,.012,.009),.026);
    pixel=vec4(c*weight,weight);
}
