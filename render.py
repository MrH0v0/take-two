import os,sys,time,argparse
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
import numpy as np
import moderngl as gl
(root/'proofs').mkdir(exist_ok=True)
from PIL import Image
from shape import shape
from camera import camera
class Studio:
    def __init__(self,w,h):
        c=self.c=gl.create_standalone_context(require=430)
        print(c.info['GL_RENDERER'],w,h,flush=True)
        self.w=w;self.h=h;self.samples=1
        self.frame_rate=24
        self.res=(w,h)
        self.tex={}
        self.archive=(root/'assets/archive.enabled').is_file()
        print('Emulsion:', 'Archive' if self.archive else 'First take', flush=True)
        for name,fname in [('src','1440'),('sketch','pencil-test'),('src2','edge'),('src3','numbers'),('letter','letter'),('stamp','seal'),('pencil','underline'),('guide','guide'),('frameA','take1430'),('frameB','take1090'),('frameC','take1230'),('leader','leader'),('editor','again'),('history','archive'),('gate','gate'),('rush1','s2-sequence'),('rush2','s4-sequence'),('rush3','s7-sequence')]:
            is_archive=name in ('history','gate','rush1','rush2','rush3')
            if is_archive and not self.archive:
                continue
            suffix='.jpg' if is_archive and name!='gate' else '.png'
            path=root/'assets'/(fname+suffix)
            if name in ('frameA','frameB','frameC') and not path.is_file():
                path=root/'stock'/(fname+'.jpg')
            if not path.is_file():
                raise FileNotFoundError(f"{path.name} missing. Run python prepare.py first.")
            with Image.open(path) as source:
                im=source.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            tx=c.texture(im.size,len(im.getbands()),im.tobytes(),alignment=1)
            tx.repeat_x=tx.repeat_y=False
            tx.build_mipmaps(max_level=5)
            tx.anisotropy=4.
            self.tex[name]=tx
        def glcode(name):
            src=(Path('gl')/name).read_text(encoding='utf8')
            return src+'\n'
        def code(name):return glcode('common.glsl')+glcode('light.glsl')+glcode(name)
        self.p={};self.quad={}
        for name in ['ribbon','room','focus','print','resolve']:
            self.p[name]=prog=c.program(vertex_shader=code('ribbon.vert' if name=='ribbon' else 'screen.vert'),fragment_shader=code(name+'.frag'))
            if name!='ribbon':self.quad[name]=c.vertex_array(prog,[])
        self.verts=c.buffer(reserve=6_000_000,dynamic=True)
        self.tris=c.buffer(reserve=5_000_000,dynamic=True)
        self.surface=c.vertex_array(self.p['ribbon'],[(self.verts,'3f 3f 4f','pos','normal','attr')],self.tris)
        def fb(depth=False,fmt='f2'):
            tx=c.texture(self.res,4,dtype=fmt)
            tx.repeat_x=tx.repeat_y=False
            return c.framebuffer([tx],c.depth_renderbuffer(self.res) if depth else None)
        self.zmap=c.depth_texture((2048,2048))
        self.zmap.compare_func=''
        self.zmap.repeat_x=self.zmap.repeat_y=False
        self.shad=c.framebuffer([],self.zmap)
        self.scene=fb(True)
        self.focal=fb()
        self.grade=fb()
        self.out=fb(False,'f1')
        self.null=c.texture((2,2),1,bytes(4))
        self.numbers=np.asarray(Image.open(root/'assets/eleven.png').resize((45,32),Image.Resampling.LANCZOS))>126
        self.lettering=True
    def use(self,name,buf,readTex=None,**extra):
        buf.use()
        prog=self.p[name]
        for key,x in (self.val|dict(size=self.res)|extra).items():
            if key in prog:prog[key].value=x
        units=self.tex|dict(prevZ=self.zmap if not extra.get('depthPass',0) else self.null)
        if readTex:units['src']=readTex.color_attachments[0]
        n=0
        for k,v in units.items():
            if k in prog:
                v.use(n);prog[k].value=n;n+=1
        return prog
    def single(self,t,j):
        self.val=camera(t)|dict(jitter=j,hasArchive=int(self.archive))
        k=self.val['shot']
        meshes=shape(t,k,self.numbers)
        c=self.c
        if meshes:
            verts=[];indexes=[];offset=0
            for a,b in meshes:
                verts.append(a);indexes.append(b+offset);offset+=len(a)
            ind=np.concatenate(indexes)
            self.verts.write(np.concatenate(verts))
            self.tris.write(ind)
            count=len(ind)
            c.enable_only(gl.DEPTH_TEST)
            self.use('ribbon',self.shad,depthPass=1)
            self.shad.clear()
            self.surface.render(vertices=count)
        self.scene.clear()
        c.enable_only(0)
        self.use('room',self.scene)
        self.quad['room'].render(vertices=3)
        if meshes:
            c.enable_only(gl.DEPTH_TEST)
            self.use('ribbon',self.scene,depthPass=0)
            self.surface.render(vertices=count)
        c.enable_only(0)
        self.scene.color_attachments[0].build_mipmaps(max_level=5)
        self.use('focus',self.focal,self.scene)
        self.quad['focus'].render(vertices=3)
        self.focal.color_attachments[0].build_mipmaps(max_level=7)
        self.use('print',self.grade,self.focal,weight=1./self.samples)
        c.enable_only(gl.BLEND)
        c.blend_func=(gl.ONE,gl.ONE)
        self.quad['print'].render(vertices=3)
        c.enable_only(0)
    def frame(self,t):
        S=self.samples
        pattern={1:[(0.,0.)],2:[(-.25,.25),(.25,-.25)],3:[(-.33,-.23),(.33,-.16),(0.,.39)],4:[(-.125,-.375),(.375,-.125),(-.375,.125),(.125,.375)]}[S]
        self.grade.clear()
        shutter=.365 if 20.<=t<30. else .5
        for n,jitter in enumerate(pattern):
            self.single(t+(.25+((n+.5)/S-.5)*shutter)/self.frame_rate,jitter)
        self.use('resolve',self.out,self.grade)
        self.quad['resolve'].render(vertices=3)
        return self.out.read(components=3,alignment=1)
    def proof(self,t,path):
        start=time.monotonic()
        pic=Image.frombytes('RGB',self.res,self.frame(t)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        print(t,round((time.monotonic()-start)*1000),'ms',flush=True)
        pic.save(path,quality=96,subsampling=0)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('times',nargs='+',type=float)
    ap.add_argument('-w',type=int,default=960)
    ap.add_argument('-s',type=int,default=1)
    ap.add_argument('-p',type=str,default='a')
    args=ap.parse_args()
    c=Studio(args.w,args.w*9//16);c.samples=args.s
    for t in args.times:c.proof(t,'proofs/'+args.p+f'{t:g}.jpg')
