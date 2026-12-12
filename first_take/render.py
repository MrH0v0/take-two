from pathlib import Path
import os,sys,time,math,subprocess,argparse
base=Path(__file__).resolve().parent
os.chdir(base)
Path('proofs').mkdir(exist_ok=True)
import numpy as np
import moderngl as gl
from titles import Letters
from PIL import Image
from math import sin,cos,pi,radians
def smooth(x):
    a=min(1,max(0,x))
    return a*a*(3-2*a)
def inter(a,b,z):return a+(b-a)*z
def orbit(az,el):
    az,el=radians(az),radians(el)
    return (np.array([cos(az),sin(az),0.]), np.array([-sin(az)*sin(el),cos(az)*sin(el),cos(el)]), np.array([-sin(az)*cos(el),cos(az)*cos(el),-sin(el)]))
def scene(t):
    shot=sum(t>=cut for cut in [9,16.5,24,30,36,42,49.5])
    start=[0,9,16.5,24,30,36,42,49.5][shot]
    end=[9,16.5,24,30,36,42,49.5,60][shot]
    b=(t-start)/(end-start)
    p=.53*smooth(b)+.47*b
    day=0.
    shift=(0.,0.)
    target=(0.,0.,.45)
    if shot<=2:
        a,e,D,fov,ap,ev=0,4,4,30,.019,1.
    if shot in (2,3):
        zoom=smooth((t-23.)/3.6)
        move=smooth((t-23.)/7.)
        a,e,D,fov,ap,ev=-55+8*zoom+62*move,12+9*zoom-21*move,3.4-2.1*zoom-.19*move,29-3*zoom,.019+.018*zoom,.97-.23*smooth((t-22.)/3)
        target=(.155*zoom,-.04*zoom,.57-.06*zoom+.42*move)
        shift=(.355*(1.-zoom),-.012*(1.-zoom))
    if shot==4:
        a,e,D,fov,ap,ev=6+22*b,6.+5*p,3.15+.25*p,34,.015,.71
        target=(0.,0.,.49)
        shift=(.375,0.)
        day=.03*smooth(p)
    if shot==5:
        a,e,D,fov,ap,ev=32+83*b,24+30*p,1.42+.34*p,29,.033,.73
        target=(.05,.0,.56-.16*p)
        day=.03+.08*smooth(p)
    if shot==6:
        a,e,D,fov,ap,ev=112+61*b,62+26*smooth(b),2.73+2.87*(1-(1-b)**2.65),32,.02,.72
        target=(0.,0.,.21)
        day=.11+.21*p
    if shot==7:
        a,e,D,fov,ap,ev=180+17*b,14.-9.3*p,4.2+1.34*(1-(1-b)**2),29,.014,.65
        target=(0.,0.,.21)
        shift=(.067+.293*smooth(b*1.55),-.098)
        day=.565+.435*smooth(b*1.56)
    opening=.045+.15*smooth((t-27)/9)+.805*smooth((t-34.)/12.6)
    rt,up,fw=orbit(a,e)
    eye=np.array(target)-D*fw
    foc=D-{2:.245,3:.245+.09*smooth((t-23.)/3.6)-.067*smooth((t-23.)/7.),4:.23,5:.321-.23*p,6:.125}.get(shot,0.)
    return dict(T=float(t),shot=shot,day=day,opening=opening,focus=foc,aperture=ap,F=math.tan(radians(fov*.5)),exposure=ev,eye=tuple(eye),rightV=tuple(rt),upV=tuple(up),front=tuple(fw),shift=shift)

class Engine:
    def __init__(self,w=1280,h=720):
        self.c=c=gl.create_standalone_context(require=430)
        self.w,self.h=w,h
        self.letters=Letters(c,w,h);self.samples=1;self.fps=24;self.titles=True
        print(c.info["GL_RENDERER"],w,h,flush=True)
        self.p={};self.vaos={}
        def code(f):return Path('gl/common.glsl').read_text(encoding='utf8')+'\n'+(Path('gl/petal.glsl').read_text(encoding='utf8') if f in ('flower.vert','thread.vert') else '')+Path('gl',f).read_text(encoding='utf8')
        for name in ['world','mix','flower','focus','finish','thread','letter','pollen']:
            isgeo=name in ('flower','thread','pollen')
            pr=self.p[name]=c.program(vertex_shader=code(name+'.vert' if isgeo else 'screen.vert'),fragment_shader=code(name+'.frag'))
            if name!="flower":self.vaos[name]=c.vertex_array(pr,[])
        def mesh(w,h,flower):
            u,v=np.meshgrid(np.linspace(0,1,w),np.linspace(-1.,1.,h) if flower else np.linspace(0.,1.,h))
            if flower:
                u=.5-.49999*np.cos(pi*u)
                v=np.sin(v*pi*.5)
            a=np.stack((u,v),axis=-1).astype('f4')
            I=np.arange((h-1)*w,dtype='i4').reshape(h-1,w)[:,:-1]
            ind=np.stack([I,I+1,I+w,I+w,I+1,I+w+1],axis=2).astype('i4')
            return c.vertex_array(self.p['flower'],[(c.buffer(a),'2f','param')],c.buffer(ind))
        self.petals=mesh(144,111,True)
        self.stamen=mesh(31,10,False)
        def fb(scale=1,dual=False,u8=False):
            dim=(w//scale,h//scale)
            def tex():
                obj=c.texture(dim,4,dtype='f1' if u8 else 'f2')
                obj.repeat_x=obj.repeat_y=False
                obj.filter=(gl.LINEAR,gl.LINEAR)
                return obj
            depth=c.depth_texture(dim) if dual else None
            if dual:depth.compare_func=''
            return c.framebuffer([tex(),tex()] if dual else [tex()],depth)
        self.first,self.second,self.refl=fb(dual=True),fb(dual=True),fb(2,True)
        self.refpic=fb(2)
        self.bg,self.mixed,self.focal,self.grade,self.out=fb(),fb(),fb(),fb(),fb(u8=True)
        self.null=c.texture((2,2),4,data=bytes(16))
    def setup(self,pr,buf,texs,more):
        buf.use()
        for key,val in (self.u|dict(size=buf.size)|more).items():
            if key in pr:pr[key].value=val
        for n,tex in enumerate(texs):
            k='src'+(str(n+1) if n else '')
            if k in pr:
                tex.use(n);pr[k].value=n
    def screen(self,name,buf,*texs,**params):
        self.c.disable(gl.DEPTH_TEST|gl.BLEND)
        self.setup(self.p[name],buf,texs,params)
        self.vaos[name].render(vertices=3)
    def drawflower(self,buf,layer=0,mirror=0):
        pr=self.p["flower"]
        self.c.enable(gl.DEPTH_TEST)
        self.c.disable(gl.BLEND)
        self.setup(pr,buf,[],dict(layer=layer,mirror=mirror))
        buf.clear()
        (self.first.depth_attachment if layer else self.null).use(7)
        pr['prevZ'].value=7
        pr['kind'].value=0
        self.petals.render(instances=11)
        pr['kind'].value=1
        self.stamen.render(instances=144)
    def single(self,t,j=(0.,0.),weight=1.):
        self.u=scene(t)|dict(jitter=j)
        k=self.u['shot']
        if t<22.15:
            self.screen('world',self.focal,self.null)
        else:
            if k in (4,5,7):
                self.drawflower(self.refl,mirror=1)
                self.screen('mix',self.refpic,*self.refl.color_attachments,*([self.null]*3),mirror=1)
            self.screen('world',self.bg,self.refpic.color_attachments[0])
            self.drawflower(self.first)
            self.drawflower(self.second,layer=1)
            self.screen('mix',self.mixed,*self.first.color_attachments,*self.second.color_attachments,self.bg.color_attachments[0],mirror=0)
            self.mixed.color_attachments[0].build_mipmaps(max_level=5)
            self.screen("focus",self.focal,self.mixed.color_attachments[0])
        if t<25.55:
            self.setup(self.p['thread'],self.focal,[],{})
            self.c.enable(gl.BLEND)
            self.c.blend_func=(gl.ONE,gl.ONE)
            self.p['thread']['beads'].value=0
            self.vaos['thread'].render(mode=gl.TRIANGLE_STRIP,vertices=898,instances=(286 if k>=2 else 276))
            self.p['thread']['beads'].value=1
            self.vaos['thread'].render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=(3900 if k>=2 else 2150))
            self.c.disable(gl.BLEND)

        if 39.28<t<49.5:
            self.setup(self.p["pollen"],self.focal,[],{})
            self.c.enable(gl.BLEND)
            self.c.blend_func=(gl.ONE,gl.ONE)
            self.vaos['pollen'].render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=2460)
            self.c.disable(gl.BLEND)
        self.focal.color_attachments[0].build_mipmaps(max_level=7)
        self.setup(self.p["finish"],self.grade,[self.focal.color_attachments[0]],dict(weight=weight))
        self.c.enable(gl.BLEND)
        self.c.blend_func=(gl.ONE,gl.ONE)
        self.vaos['finish'].render(vertices=3)
        self.c.disable(gl.BLEND)
    def frame(self,t):
        S=self.samples
        jitter={1:[(0,0)],2:[(-.25,.25),(.25,-.25)],4:[(-.125,-.375),(.375,-.125),(-.375,.125),(.125,.375)]}
        points=jitter.get(S,[((i+.5)/S-.5,((5*i)%S+.5)/S-.5) for i in range(S)])
        self.grade.clear()
        for i,j in enumerate(points):
            self.single(t+(i+.5)/S*.52/self.fps,j,1./S)
        tex,interval,idx=self.letters.choose(t if self.titles else -1)
        self.screen('letter',self.out,self.grade.color_attachments[0],tex,windowT=interval,card=idx)
        return self.out.read(components=3,alignment=1)
    def proof(self,t,path):
        start=time.perf_counter()
        pic=Image.frombytes("RGB",(self.w,self.h),self.frame(t)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        print(f'{t:.2f}s, frame time {(time.perf_counter()-start)*1000:.2f} ms',flush=True)
        pic.save(path,quality=96,subsampling=0)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('seconds',nargs='*',type=float)
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--tag',default='s')
    p.add_argument('--samples',type=int,default=1)
    p.add_argument('--clean',action='store_true')
    a=p.parse_args()
    engine=Engine(a.width,a.width*9//16)
    engine.samples=a.samples;engine.titles=not a.clean
    for t in a.seconds:
        engine.proof(t,Path('proofs',f'{a.tag}{t:g}.jpg'))
