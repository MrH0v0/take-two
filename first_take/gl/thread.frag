in vec3 color;
in vec2 loc;
in vec3 attr;
uniform int beads;
out vec4 pixel;
void main(){
    float len2=dot(loc,loc);
    float p=exp(-len2*1.78);
    vec3 c=color*p;
    if(beads==1){
        float d=sqrt(len2);
        c+=color*.09*exp(-len2*.31);
        c+=.11*color*(1.-s(.86,1.,d));
        if(attr.x>.1){
            c=color*(.72*gauss(1.17*d)+.28*gauss(.62*d)+.51*gauss(7.*(d-.61)));
            c+=vec3(.8,.79,.74)*gauss(length(loc-vec2(-.27,.31))*6.)*6.;
        }
    }
    pixel=vec4(c,0.);
}
