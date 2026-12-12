in vec2 corner;
in vec3 rad;
in float soft;
out vec4 pixel;
void main(){
    float d=length(corner);
    float f=mix(gauss(1.48*d),(.38+.22*gauss((d-.79)*11.))*(1.-s(.7,1.12,d)),soft);
    pixel=vec4(rad*(f+.073*gauss(.64*d)),0.);
}
