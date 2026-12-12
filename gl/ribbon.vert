layout(location=0) in vec3 pos;
layout(location=1) in vec3 normal;
layout(location=2) in vec4 attr;
out vec3 P,N;
out vec4 tex;
void main(){
    P=pos; N=normal; tex=attr;
    if(depthPass==1) gl_Position=vec4(lamp(pos),1.);
    else gl_Position=project(pos);
}
