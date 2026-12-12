import numpy as np
from math import sin,cos,pi
from functools import lru_cache
tau=np.pi*2
def s(lo,hi,t):
    z=np.clip((t-lo)/(hi-lo),0.,1.)
    return z*z*(3.-2*z)
def sp(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def nor(v):return v/np.maximum(1e-10,np.linalg.norm(v,axis=-1,keepdims=True))
def tr(a):return a[...,None]
def along(t):return nor(np.gradient(t,axis=-2))
def rotate(v,b,theta):
    return v*tr(np.cos(theta))+np.cross(b,v)*tr(np.sin(theta))+b*np.sum(b*v,axis=-1,keepdims=True)*tr(1.-np.cos(theta))
@lru_cache(64)
def quads(n,w,h):
    i=np.arange(n*w*h,dtype='i4').reshape(n,w,h)[:,:-1,:-1]
    return np.stack([i,i+h,i+1,i+1,i+h,i+h+1],axis=-1).ravel()
def block(P,U,V,mode,note):
    tx=np.gradient(P,axis=1)
    vy=np.gradient(P,axis=2)
    normal=nor(np.cross(tx,vy))
    a=np.concatenate((P,normal,np.stack(np.broadcast_arrays(U,V,mode,note),axis=-1)),axis=-1)
    return np.asarray(a.reshape(-1,10),dtype='f4'),quads(*P.shape[:3])
def ribbon(p,side,uv,mode=0,note=0,sag=.008,width=.76,h=5,twist=None):
    d=along(p)
    side=nor(side-np.sum(side*d,axis=2,keepdims=True)*d)
    if twist is not None:side=rotate(side,d,twist)
    v=np.linspace(-.5,.5,h)[None,None,:]
    w=tr(np.asarray(width)) if np.ndim(width) else width
    P=p[:,:,None,:]+side[:,:,None,:]*tr(v*w)+nor(np.cross(d,side))[:,:,None,:]*tr(sag*4*v*v)
    return block(P,uv[:,:,None],v+np.zeros_like(uv[:,:,None]),mode,note)
def edit(t):
    j=np.arange(2)[:,None]*2.-1.
    x=np.linspace(0.,3.,181)[None,:]+(j-1)*1.5
    k=s(4.78,5.55,t)
    slide=1.63*(1-s(.02,1.13,t))**2-.021*np.exp(-((t-1.12)*16)**2)
    z=.028+.0065*np.sin(5*x+.3)+.13*k*np.exp(-np.abs(x)*4.)+k*.045
    off=x+slide+j*(.63*k+.022*s(4.82,5.,t))
    y=j*(.245*k)+.03*x+.015*np.sin(x*1.7)+.23*x*k
    p=sp(off,y,z)
    r=ribbon(p,sp(x*0,1.,0.),x+.5,1,0,.003,.76,13,x*.002+.18*k*np.sin(2*x))
    pts,ind=r
    pts[:,0]+=pts[:,7]*.167
    return pts,ind
def mosaic(t,eleven):
    n=1440
    i=np.arange(n)[:,None,None]
    row=i//45;col=i%45
    x=col-22.
    y=(15.5-row)*.793
    rng=np.random.default_rng(22)
    a,b,c=rng.random((3,n,1,1))
    X,Y=np.meshgrid(np.linspace(-.5,.5,3),np.linspace(-.5,.5,3),indexing='ij')
    u=X[None];v=Y[None];l=v*.76
    sign=eleven.reshape(n,1,1)
    dist=np.sqrt(x*x+(.89*y)**2)
    start=s(7.21,8.89,t-.027*dist-.12*b)
    peel=s(9.51,10.27,t-.044*col-.002*row+.27*np.sin(.2*row))
    lift=s(12.04,13.86,t-.022*(x+12)-.26*c)
    flip=np.pi*((1.-start)+sign*peel)+np.sin(peel*np.pi)*.47+3.6*lift*a
    rx=u*(1.-.038*np.sin(flip))
    ry=l*np.cos(flip)
    rz=l*np.sin(flip)
    rot=(b-.5)*.013+(1-start)*(a-.5)*.86+lift*(c-.5)*1.21
    xx=x+rx*np.cos(rot)-ry*np.sin(rot)-lift*y*.53
    yy=y+ry*np.cos(rot)+rx*np.sin(rot)+lift*x*.33
    zz=.034+np.abs(.46*np.sin(flip))+(1-start)*(.7+b*4.5)+rz+np.sin(peel*np.pi)*.73+peel*sign*.33+lift*lift*(30.*a+17.)
    ucoord=u+i+.5
    return block(sp(xx,yy,zz),ucoord,v+0.*i,2,sign+u*0.)
def aerial(t,shot):
    if shot==3:
        i=np.arange(8)[:,None]
        u=np.linspace(-1,1,441)[None,:]
        x=6.9*u+0.*i
        k=t-13.5
        j=i-3.
        ph=.93*x+.67*j-1.39*k
        y=1.12*j+.56*np.sin(.65*x+1.17*j+k*.87)
        z=1.28+.58*np.cos(ph)-.12*np.sin(j+1.65*x)+.13*j
        p=sp(x,y,z)
        B=sp(0.,np.ones_like(x),.24*np.cos(ph))
        return ribbon(p,B,x*1.06+i*182.-k*(.62+.078*i),0,0,.007,.83,7,.82*np.sin(ph*.69)-.89*np.sin(j*4.125))
    if shot==4:
        i=np.arange(5)[:,None]
        u=np.linspace(-1,1,630)[None,:]
        k=t-20.
        a=u*2.55*np.pi+tau*i/5.+k*.51
        r=1.79+.32*np.cos(k*1.25+u*6.4+i*.71)
        z=-6.*u+.31*np.sin(2.*a+k*.54)
        p=sp(r*np.cos(a),r*np.sin(a),z)
        side=sp(.11*np.cos(a),.11*np.sin(a),-np.ones_like(a))
        return ribbon(p,side,16.8*u+167.*i+.87*k,0,0,.013,.86,9,.47*np.cos(1.7*a-.41*k)+.37)
    i=np.arange(11)[:,None]
    k=t-23.5
    u=np.linspace(.0,1,300)[None,:]
    rad=.23+3.6*u
    a=tau*i/11.+2.95*(1.-u)**1.3-.76*k
    z=.43*np.sin(3.*u+1.29*k)+.52*np.sin(6.2*u+i*.57)+.24*i/11.
    p=sp(np.cos(a)*rad,np.sin(a)*rad,z)
    side=sp(-np.sin(a),np.cos(a),.0)
    return ribbon(p,side,u*5.6+124*i+k*.67,0,0,.012,.665,8,1.21*np.sin(u*5.-1.13*k+.12*i))
def flower(t,fields=False):
    i=np.arange(11)[:,None]
    tt=np.linspace(.0,1.,284)[None,:]
    # Each ribbon goes out along the lit face, then curls back under the hub.
    phase=tau*tt
    lam=tau*i/11.
    scale=.97+.048*np.sin(5.23*i)
    lift=s(23.7,31.1,t-.18*np.mod(3*i,11))
    setdown=s(32.5,37.,t)
    turning=(.22*(t-26.)-.019*(t-26.)**2) if t<31.79 else .637
    turn=turning+.49*s(29.7,35.7,t)
    k=np.sin(tt*np.pi)**1.37
    R=.234+(1.80+.095*np.cos(i*2.28))*k*(.62+.38*lift)
    A=lam+turn+.31*np.sin(tt*np.pi)+.084*np.sin(phase+.8*i)+.084*np.cos(phase)*np.sin(t*.79+i)*(1.-setdown)
    Z=.305+.44*np.sin(phase)+(.40+.115*np.cos(i*3.42))*k+.16*np.sin(phase*.5)**4
    Z+=1.39*(1-lift)*k+.13*(1-setdown)*np.sin(i*2.9+t*1.41)*k+(.93*(1.-setdown))
    P=sp(R*np.cos(A)*scale,R*np.sin(A)*scale,Z)
    # Fall back to horizontal as a strip nests on the page.
    B=sp(-np.sin(A),np.cos(A),.0)
    twist=.18+.33*np.sin(phase-.69)+.58*np.sin(phase*.5+.83)*(1.-lift)+.097*np.cos(lam*4.+phase)
    twist+=.06*np.cos(tau*tt+t*.42+i)
    # Keep the film close to the binormal where each loop bends most sharply.
    twist*=1.-.92*np.exp(-((tt-.443)/.153)**2)*(1.-s(28.34,34.,t))
    seg=np.sqrt((np.diff(P,axis=1)**2).sum(axis=-1))
    U=np.c_[np.zeros(11),np.cumsum(seg,axis=1)]/1.02+np.mod(i*131.,1440.)+20.
    U+=4.27*(1.-s(26.,33.,t))+.36*np.sin(i*1.71)
    width=(.705+.108*np.sin(tt*np.pi))*((.50+.5*s(.16,.65,k))+0*i)
    width*=1.-.08*(1.-s(28.1,32.,t))*np.sin(tt*np.pi)**2
    if fields:
        d=along(P)
        side=rotate(nor(B-np.sum(B*d,axis=2,keepdims=True)*d),d,twist)
        return P,side*tr(width),U,nor(np.cross(d,side))
    return ribbon(P,B,U,0,0,.015,width,10,twist)
def hub(t):
    z=.93*(1.-s(32.5,37.,t))
    a=np.linspace(0,2*np.pi,193)[:,None]
    points=np.array([(.0005,.52),(.052,.52),(.059,.508),(.06,.48),(.09,.48),(.115,.45),(.24,.446),(.28,.45),(.30,.455),(.324,.47),(.353,.47),(.359,.46),(.359,.433),(.353,.426),(.30,.417),(.287,.389),(.206,.355),(.21,.32),(.30,.31),(.35,.31),(.36,.29),(.36,.268),(.351,.246),(.176,.227),(.176,.01),(.0005,.01)])
    R=points[:,0][None,:]
    H=points[:,1][None,:]
    v=sp(R*np.cos(a),R*np.sin(a),H+z)[None,...]
    return block(v,np.broadcast_to(R,v.shape[:3]),np.broadcast_to(a,v.shape[:3]),3,H+np.zeros(v.shape[:3]))
def shape(t,shot,eleven):
    if shot==0:return [edit(t)]
    if shot==1 or (shot==3 and t>=16.):return []
    if shot==2:return [mosaic(t,eleven)]
    if shot<6:return [aerial(t,shot)]
    if t>=42.66:return coda(t)
    return [flower(t),hub(t)]
# Six continuous sweeps. At the first exposure they match the corresponding
# six flower loops exactly. The five intervening loops roll back into the spool.
@lru_cache(1)
def guides():
    rails=np.load('assets/rails.npy').astype(float)
    return rails*.01404
def spin(v,theta):
    x,y,z=v.transpose(2,0,1)
    return sp(np.cos(theta)*x-np.sin(theta)*y,np.cos(theta)*y+np.sin(theta)*x,z)
def blend(a,b,f):return a+(b-a)*f
def coda(t):
    j=np.arange(6)[:,None]
    layers=[]
    allp,alls,allu,alln=flower(t,True)
    a,b=guides().transpose(1,0,2,3)
    u=np.linspace(0.,1.,a.shape[1])[None,:]
    if t<45.91:
        reel=1.-s(44.55,45.89,t)
        if reel>.0002:
            verts,ind=hub(t)
            verts[:,:3]*=np.array([reel,reel,reel*(.9+.1*reel)])
            verts[:,7]-=s(42.72,45.77,t)*10.3
            layers.append((verts,ind))
    if t<45.57:
        index=np.array([1,4,6,8,10])
        c=np.arange(5)[:,None]
        f=s(42.78,44.9,t-.079*c-.16*np.sin(u*np.pi))
        progress=1.-f
        w=progress**1.27
        turn=-2.8*f*(.26+.87*np.sin(np.pi*u))-.28*s(42.66,44.5,t)
        P=allp[index]
        S=alls[index]
        P=spin(P,turn)
        P[:,:,:2]*=tr(.071+.929*w)
        P[:,:,2]=P[:,:,2]*(.05+.95*w)+.17*np.sin(f*np.pi)*np.sin(np.pi*u)+.075*(1-w)
        W=spin(S,turn)*tr(.002+.998*w)
        v=np.linspace(-.5,.5,10)[None,None,:]
        pts=P[:,:,None]+W[:,:,None]*tr(v)+spin(alln[index],turn)[:,:,None]*tr(.015*4*v*v*w[:,:,None])
        UV=allu[index]+f*3.4
        if np.max(w)>.0002:layers.append(block(pts,UV[:,:,None],v+np.zeros_like(UV[:,:,None]),0,0))
    index=np.array([2,0,9,7,5,3])
    P0=allp[index];W0=alls[index];U0=allu[index];N0=alln[index]
    D0=-.42*s(42.66,44.34,t)+.93*s(43.71,45.43,t)-.51*s(45.1,46.91,t)
    wave=t-.073*j-.135*np.sin(u*np.pi)-.26*(1.-u)
    aim=s(43.32,46.23,wave)
    bow=np.sin(np.pi*aim)
    bob=(.66*s(42.94,45.37,t)-.38*s(45.45,47.25,t)-.28*s(48.79,50.66,t))
    # The free tips follow a longer trajectory than the roots.
    dist0=np.linalg.norm(P0[:,:,:2],axis=2)
    polar0=np.arctan2(P0[:,:,1],P0[:,:,0])
    pend=.5*(a+b)
    dist1=np.linalg.norm(pend,axis=2)
    polar1=np.arctan2(pend[:,:,1],pend[:,:,0])
    diff=(polar1-polar0+pi)%tau-pi
    ph=polar0+diff*aim+D0+.47*bow*np.cos(np.pi*u)
    radius=blend(dist0,dist1,aim)+bow*(.07+.17*np.cos(t*3.+j+u*3.))
    height=.176+.214*s(.029,.147,u)*(1.-s(.207,.383,u))+.216*s(.375,.554,u)*(1.-s(.676,.968,u))
    height+=.006*np.cos(6.28*u)+.05*(1.-s(0.,.084,u))+.042*s(.926,1.,u)
    z=blend(P0[:,:,2],height,aim)+bob+bow*(.24+.176*np.sin(j*2.07+6.*u-t*2.0))
    P=sp(radius*np.cos(ph),radius*np.sin(ph),z)
    # Angle interpolation keeps the full strip width as the film turns back over itself.
    D1=a-b
    norm0=np.linalg.norm(W0,axis=2)
    norm1=np.linalg.norm(D1,axis=2)
    horizontal=np.arctan2(W0[:,:,1],W0[:,:,0])
    target=np.unwrap(np.arctan2(D1[:,:,1],D1[:,:,0]),axis=1)
    winding=np.unwrap(target-np.unwrap(horizontal,axis=1),axis=1)
    winding+=tau*np.rint(-winding[:,167:168]/tau)
    az=horizontal+winding*aim+D0
    el=np.arcsin(np.clip(W0[:,:,2]/norm0,-1.,1.))*(1-aim)+bow*.61*np.sin(6.3*u+1.1*j-2.*t)
    width=blend(norm0,norm1,s(43.32,46.18,wave+.21))
    W=sp(np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el))*tr(width)
    tang=along(P)
    projected=nor(W-tang*np.sum(W*tang,axis=2,keepdims=True))*tr(width)
    W=blend(W,projected,tr(bow**2*.71))
    # Arc length carries the projected film stock; the picture stops with the knot.
    mileage=np.c_[np.zeros(6),np.cumsum(np.linalg.norm(np.diff(pend,axis=1),axis=2),axis=1)]
    U=blend(U0,U0[:,0:1]+1.56+3.107*mileage,s(43.2,46.86,wave))
    tilt=.106*s(43.17,45.81,t)-.106*s(45.81,48.15,t)
    a0=-.211*s(43.13,45.35,t)+.211*s(45.35,48.83,t)+.039*s(50.05,52.24,t)
    P=spin(P,a0);W=spin(W,a0)
    def tip(v):
        x,y,z=v.transpose(2,0,1)
        return sp(x,y*cos(tilt)-z*sin(tilt),y*sin(tilt)+z*cos(tilt))
    P=tip(P);W=tip(W)
    through=s(46.58,48.03,t+.28*u-.032*j)
    if t<46.28:
        v=np.linspace(-.5,.5,10)[None,None,:]
        N=blend(spin(N0,D0),np.array([0.,0.,1.]),tr(aim))
        sag=.015*4*v*v*(1.-aim[:,:,None])
        pts=P[:,:,None]+W[:,:,None]*tr(v)+N[:,:,None]*tr(sag)
        layers.append(block(pts,U[:,:,None],v+np.zeros_like(U[:,:,None]),4,u[:,:,None]+0.*v))
    else:
        # Cut a radiused edge, give the film a convex face and a dark return.
        # Each pair of coordinates is the fractional width and the depth behind the face.
        profile=np.array([[-.50,-1.],[-.50,-.74],[-.50,-.28],[-.499,-.164],
          [-.495,-.116],[-.485,-.079],[-.465,-.049],[-.439,-.031],[-.402,-.021],[-.32,-.013],
          [-.203,-.005],[-.095,-.001],[0.,0.],[.095,-.001],[.203,-.005],[.32,-.013],[.402,-.021],
          [.439,-.031],[.465,-.049],[.485,-.079],[.495,-.116],[.499,-.164],[.50,-.28],
          [.5,-.74],[.5,-1.],[.46,-1.034],[-.46,-1.034],[-.5,-1.]])
        v=profile[None,None,:,0]
        bvel=profile[None,None,:,1]
        thick=through*.158+.001
        trim=v
        pts=P[:,:,None]+W[:,:,None]*tr(trim)
        bevelreturn=1.-.63*((1.-s(.0,.025,u))+s(.975,1.,u))
        pts[:,:,:,2]+=(thick*bevelreturn)[:,:,None]*bvel
        pts[:,:,:,2]+=(.016*through)[:,:,None]*(1.-(v*2.)**2)
        mat=u[:,:,None]+0.*v+.062*j[:,:,None]
        skin,faces=block(pts,U[:,:,None],v+np.zeros_like(U[:,:,None]),4,mat)
        # Close the underside of each tab where it tucks into the next loop.
        faces=[faces]
        stride=len(profile)
        for h in (0,pts.shape[1]-1):
            origin=(np.arange(6)*pts.shape[1]+h)*stride
            tri=np.stack([np.zeros(stride-3,dtype=int),np.arange(1,stride-2),np.arange(2,stride-1)],axis=1)
            faces.append((origin[:,None]+tri.ravel()).astype('i4').reshape(-1))
        layers.append((skin,np.concatenate(faces)))
    return layers
