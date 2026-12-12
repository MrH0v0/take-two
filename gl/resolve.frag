in vec2 uv;
out vec4 pixel;
void main(){pixel=vec4(texture(src,uv).rgb,1.);}
