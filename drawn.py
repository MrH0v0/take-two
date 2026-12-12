"""A 48 drawing pencil test, photographed on twos. Contours are plotted at 3x resolution."""
import cv2
import numpy as np
from math import sin,cos,pi
from shape import s
D=3
W,H=768,432
def make(k):
    u=k/48
    rng=np.random.default_rng(1066+k)
    page=np.zeros((H*D,W*D),np.uint8)
    def line(pts,w=3.3,alpha=247,repeat=1):
        points=np.array(pts,dtype=float)
        for _ in range(repeat):
            p=points.copy()
            p+=rng.normal(size=points.shape)*.64
            for i in range(1,len(p)):
                a=(i+.5)/len(p)
                th=w*(.76+.27*sin(4*a+.15*k)+.1*sin(a*8.)+rng.uniform(-.12,.12))
                cv2.line(page,tuple(np.rint(p[i-1]*D).astype(int)),tuple(np.rint(p[i]*D).astype(int)),int(alpha*rng.uniform(.83,1)),max(1,round(th*D)),cv2.LINE_AA)
    def curved(pts,width=3.3,portion=1,rep=1,alpha=248):
        if portion<.03:return
        a=np.array(pts,dtype=float)
        for _ in range(3):
            z=np.stack((a[:-1]*.71+a[1:]*.29,a[:-1]*.29+a[1:]*.71),1).reshape(-1,2)
            a=np.r_[[a[0]],z,[a[-1]]]
        line(a[:max(2,int(len(a)*portion))],width,alpha,rep)
    def roundel(cx,cy,rx,ry,w,fill=False):
        a=np.linspace(.6,2*pi+.78,34)
        p=np.stack([cx+rx*np.cos(a),cy+ry*np.sin(a)],1)
        if fill:cv2.fillPoly(page,[np.rint(p*D).astype('i4')],217,cv2.LINE_AA)
        line(p,w,253,2)
    # The graphite ground and a single bouncing seed
    x0=382
    ground=351
    for i in range(4):
        length=[190,120,95,47][i]
        x=x0+[-3,23,-16,-42][i]
        curved([(x-length,ground+i*4),(x-15,ground+3+i*3),(x+length,ground-3+i*4)],2 if i<2 else 1.3,1,1,218)
    if k<14:
        h=np.interp(k,[0,1,2,3,4,5,6,7,8,9,10,11,12,13],[112,118,131,152,187,232,290,345,321,309,318,335,345,346])
        dx=53*(1.-s(0,8,k))
        x=x0-dx
        rx=17 if k in (7,12) else 8.2
        ry=6 if k in (7,12) else 12
        roundel(x,h,rx,ry,2.6,True)
        if 2<=k<=7:
            for j in range(3):
                cx=x+(j-1)*11
                line([(cx-7,h-24),(cx-12,h-40-8*j)],1.8,200)
        if k in (7,8,9,12,13):
            for j in range(6):
                a=.31+pi*j/7
                line([(x+22*cos(a),351-16*sin(a)),(x+51*cos(a),351-41*sin(a))],2.4)
    if k>=12:
        grow=s(11,27,k)
        shift=16*cos(.36*k)*grow*(1-s(30,43,k))
        Y=ground-176*grow-45*s(35,46,k)
        X=x0+shift+(384-x0)*grow
        curved([(x0,ground+3),(x0+5,ground-62*grow),(X-23,Y+55*grow),(X,Y)],5,1,2)
        curved([(x0-5,ground+2),(x0,ground-58*grow),(X-19,Y+55*grow),(X+6,Y+2)],1.91)
        for j in range(2):
            fl=s(15+4*j,23+4*j,k)
            if fl==0:continue
            bx=375+shift*.47
            by=310-35*j-15*s(35,46,k)
            direction=2*j-1
            tx=bx+direction*(102+14*j)*fl
            ty=by-(51+11*sin(.45*k))*fl
            curved([(bx,by),(bx+(tx-bx)*.39,ty-15*fl),(tx,ty),(tx-38*direction*fl,by),(bx,by)],3.2,rep=2)
            curved([(bx,by),(tx-.61*(tx-bx),by-17*fl),(tx,ty)],2.2)
            for n in range(5):
                x1=bx+(tx-bx)*(.22+.081*n)
                y1=by+(ty-by)*(.22+.07*n)
                line([(x1,y1),(x1+direction*7*fl,y1+9*fl)],1.25,160)
        bud=s(19,26,k)
        if bud>0.:
            r=(9+10*s(24,33,k))*bud
            if k<29:roundel(X,Y,r,r*(1.84-.7*s(22,30,k)),3.2,True)
            for j in range(11):
                c=s(23+(j*4)%11*.43,30+(j*4)%11*.43,k)
                if c<.005:continue
                a=j*2*pi/11.-pi*.5-.26*(1.-c)+.035*sin(j*2+k*.5)+.85*s(36,48,k)
                L=(88+10*sin(71.*j+1.1)+6*sin(k*.62+j))*c
                L+=43*s(38,48,k)
                th=(21.+3.*sin(j*2.7))*c
                def ph(x,y):
                    return (X+x*cos(a)-y*sin(a),Y+x*sin(a)+y*cos(a))
                pts=[ph(10,0),ph(L*.52,-th*.75),ph(L*.93,-th),ph(L,th*.3),ph(.79*L,1.55*th),ph(.34*L,th*.61),ph(10,0)]
                curved(pts,3.6,1,2)
                curved([ph(12,0),ph(L*.52,th*.016),ph(L*.7,-th*.18)],1.5)
            roundel(X,Y,r+5,r+5,4.1)
            for n in range(8):
                x=X+(n-3.5)*4.
                line([(x-6,Y+10),(x+6,Y-11)],2.2,236)
            if 32<=k<41:
                for i in range(11):
                    phi=i*2*pi/11+.33
                    lo=103+8*(k-32);hi=lo+max(2,37-(k-32)*4)
                    line([(X+lo*cos(phi),Y+lo*sin(phi)),(X+hi*cos(phi),Y+hi*sin(phi))],2.2,202)
    return cv2.resize(page,(W,H),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    art=[make(i) for i in range(48)]
    atlas=np.block([art[k:k+8] for k in range(0,48,8)])
    cv2.imwrite('assets/pencil-test.png',atlas)
    cv2.imwrite('proofs/pencil-check.png',255-cv2.resize(atlas,(1248,530),interpolation=cv2.INTER_AREA))
