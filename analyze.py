from render import *
from math import atan2,exp
import json
baseShader='gl/ribbon.frag'
studio=Studio(480,270)
c=studio.c
def code(f):return Path(f).read_text(encoding='utf8')+'\n'
head=code('gl/common.glsl')+code('gl/light.glsl')
instr='''
    if(kind==0 || kind==4){
        vec2 orient=normalize(vec2(dFdy(st.y),-dFdx(st.y)))*(back?-1.:1.);
        pixel=vec4(reel+1.,exposureID+32.,orient.x,orient.y);
        return;
    }
'''
prog=c.program(vertex_shader=head+code('gl/ribbon.vert'),fragment_shader=head+code(baseShader).replace('vec3 negative=frame(idx,pp);',instr+'    vec3 negative=frame(idx,pp);'))
studio.p['ribbon']=prog
studio.surface=c.vertex_array(prog,[(studio.verts,'3f 3f 4f','pos','normal','attr')],studio.tris)
tot=[]
Y,X=np.mgrid[-1:1:270j,-1:1:480j]
weights=(1.-.59*(X**2))*(1.-.45*(Y**2))
for t in np.r_[np.arange(13.51,16,.16),np.arange(20.02,26,.16),np.arange(26.02,35.9,.22),38.4,42.56,np.arange(42.7,48.2,.20)]:
    studio.single(t,(0.,0.))
    frame=np.frombuffer(studio.scene.read(components=4,dtype='f4'),np.float32).reshape(270,480,4)
    r,j,x,y=frame.transpose(2,0,1)
    m=(r>=1.)&(j>=9.)&(j<60.)&np.isfinite(x)&np.isfinite(y)
    grp=(r[m].round()*64+j[m].round()).astype('int')
    v=[np.bincount(grp,weights=(u*weights)[m]) for u in [1,x,y,X,Y]]
    rank=[]
    for i in np.argsort(-v[0]):
        a,b,d,xx,yy=[u[i] for u in v]
        if a<70:break
        rank.append((int(i//64-1),int(i%64-32),int(a*1000/(270*480)),int(np.degrees(atan2(d,b))),round(float(xx/a),2),round(float(yy/a),2)))
    tot.append((round(float(t),3),rank))
Path('proofs/visibility.json').write_text(json.dumps(tot))
