"""Loft six interlocking strips through the edges of the current Blossom.
Run this optional preflight from a fresh copy of OpenAI's spacing diagram.
The model itself needs only the resulting paired guide curves, in millimetres.
"""
from pathlib import Path
import numpy as np, cv2,requests
Path('proofs').mkdir(exist_ok=True)
from silhouette import topology,source,paint
if not Path('proofs/reference.svg').exists():
    import hashlib
    r=requests.get('https://images.ctfassets.net/kftzwdyauwt9/3hUGLn3ypllZ0oa01qOYVq/28e8188e6f11b84c3e876569d492734f/Blossom_Light.svg',timeout=20)
    r.raise_for_status()
    if hashlib.sha256(r.content).hexdigest()!='01485e70cea6df8422f5abc643fbbd3c153442cc41da0e7d8e7451801ebf26e2':
        raise ValueError('Reference drawing changed, check the curve definitions before resampling.')
    Path('proofs/reference.svg').write_bytes(r.content)
def resamp(a,n):
    a=np.asarray(a)
    d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    u=np.linspace(0,d[-1],n+1)
    return np.stack([np.interp(u,d,w) for w in a.T],axis=1)
def nearest(r,x,y):return np.argmin(np.sum((r-[x,y])**2,axis=1))
def cut(r,start,end,sign=1):
    i=nearest(r,*start);j=nearest(r,*end)
    return r[(i+sign*np.arange((sign*(j-i))%len(r)+1))%len(r)]
def roundcorner(a,b,m,n):
    t=np.linspace(0,1,24)[:,None]
    return (1-t)**3*a+3*(1-t)**2*t*b+3*t**2*(1-t)*m+t**3*n
def make(index):
    th=index*np.pi/3
    M=np.array([[np.cos(th),np.sin(th)],[-np.sin(th),np.cos(th)]])
    rings=[r@M for r in topology()]
    def find(p):
        return min(rings[:7],key=lambda r:np.min(np.linalg.norm(r-p,axis=1)))
    front=find([-46.7,-9.])
    left=find([-15.76,-45.0])
    ctr=rings[3]
    # The ends tuck in underneath the next strip. Visible edges follow the vector contour.
    elbow=cut(front,[-46.7,-9.],[-71.1,8.47])
    inner=cut(front,[-71.1,66.73],[10.2,106.19])
    bevel=cut(left,[-15.76,-45.],[-86.73,1.58],-1)
    back=cut(left,[-86.73,1.58],[-86.73,61.96],-1)
    outer=cut(rings[7],[-84.87,79.44],[26.35,113.34],-1)
    foot=cut(ctr,[0,-36],[-31.11,-18.5])
    # A single hidden continuation is reconstructed where each incoming end meets the rim.
    extension=roundcorner(back[-1],back[-1]+[0,5.95],outer[0]-[1.28,6.24],outer[0])
    neck=np.vstack([back,extension])
    endA=inner[-1]+[6.,-5.3]
    endB=outer[-1]+[5.1,-6.7]
    baseA=foot[0]+[6.65,-3.84]
    baseB=bevel[0]+[6.65,-3.84]
    ia=np.vstack([baseA,foot,elbow])
    ib=np.vstack([baseB,bevel])
    va=np.vstack([elbow[-1],inner[0]])
    vb=neck
    def connect(first,neck,curve,end):
        a=resamp(first,96)
        b=resamp(neck,69)
        c=resamp(curve,110)
        d=resamp(np.array([curve[-1],end]),8)
        return np.vstack([a,b[1:],c[1:],d[1:]])@M.T
    A=connect(ia,va,inner,endA);B=connect(ib,vb,outer,endB)
    dist=np.linalg.norm(A-B,axis=1)
    print('strip',index,'width',np.round([dist.min(),dist.mean(),dist.max()],2),'edge spans',len(elbow),len(inner),len(bevel),len(outer),len(foot))
    return np.stack([A,B])
def compare(rails):
    polygons=[np.vstack([a,b[::-1]]) for a,b in rails]
    ref=source(8)>0
    model=paint(polygons,8)>0
    err=cv2.cvtColor(((1-model)*240).astype('uint8'),cv2.COLOR_GRAY2BGR)
    err[ref&~model]=(0,0,211)
    err[~ref&model]=(228,134,0)
    cv2.imwrite('proofs/compare.png',cv2.resize(err,(900,900),interpolation=cv2.INTER_AREA))
    print('Ortho intersection / union %.4f%%'%(100*(ref&model).sum()/(ref|model).sum()))
if __name__=='__main__':
    rails=np.array([make(i) for i in range(6)])
    compare(rails)
    np.save('assets/rails.npy',rails.astype('f4'))
