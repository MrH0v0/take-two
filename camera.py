import math,numpy as np
from math import pi,sin,cos,radians
def ease(x):
    r=min(1,max(x,0))
    return r*r*(3.-2.*r)
def plane(a,e):
    a=radians(a);e=radians(e)
    right=np.array([cos(a),sin(a),0.])
    front=np.array([-sin(a)*cos(e),cos(a)*cos(e),-sin(e)])
    return right,np.cross(right,front),front
def camera(t):
    times=[0.,5.5,7.5,13.5,20.,23.5,26.,30.,36.,44.]
    k=sum(t>=x for x in times[1:-1])
    u=(t-times[k])/(times[k+1]-times[k])
    b=ease(u)
    p=.45*u+.55*b
    shade=1.
    shift=(0.,0.)
    angle=31
    center=(0.,0.,.05)
    bg=0.;exp=1.
    paper=0.
    focus_delta=0.
    if k<2:
        a=-3.7+8.8*ease((t-.85)/2.25)
        e=88.-4.*p
        dist=1.065+.712*ease((t-.71)/1.324)+.239*ease((t-4.36)/1.2)
        ap=.025;span=1.61
        paper=1.
        exp=.96
        center=(.0,.0,.036)
    elif k==2:
        a=-14.*(1.-ease(u*2.15))
        e=64.+25.89*ease(u*2.4)-26.*ease((u-.79)/.21)
        dist=7.1+39.86*ease(u*2.33)-23.*ease((u-.79)/.21)
        ap=.041-.034*ease(u*2.5)
        span=32.
        paper=1.
        exp=1.25
    elif k==3:
        b=ease(u*2.6);p=.45*u*2.6+.55*b
        if t>=16.:p=1.
        u=min(1.,u*2.6)
        a=54.-93.*p
        e=21.+32.*p
        dist=2.11+1.76*p
        center=(-2.+4.1*u,.08,1.24)
        angle=42
        ap=.014
        focus_delta=np.interp(t,[13.5,13.86,14.32,14.84,15.22,16.0],[1.22,1.78,2.67,3.12,3.44,3.57])-dist
        span=9.
        exp=1.08
    elif k==4:
        a=-32.-139.*u
        e=21.+64.*p
        dist=.88+1.37*p
        center=(.02,.09,1.42-3.21*u)
        angle=78.
        span=8.
        ap=.013
        focus_delta=np.interp(t,[20.,20.52,21.46,22.25,23.5],[1.75,1.73,1.5,1.40,1.72])-dist
        exp=1.27
    elif k==5:
        a=24.+22.*u
        e=71.+18.*p
        center=(.0,.0,.17)
        dist=7.4+3.4*p-8.23*ease((u-.57)/.43)
        angle=45.
        ap=.0098
        focus_delta=-1.13*(1.-ease((u-.13)/.55))
        exp=1.16
        span=6.
    elif k==6:
        a=28.+81.*u
        e=9.+24.*p
        center=(.34-.29*p,-.29+.39*p,1.85-.08*p)
        dist=2.66+1.78*p
        angle=38.
        span=5.2
        ap=.020
        focus_delta=np.interp(t,[26.,26.7,27.11,27.42,27.83,28.33,28.63,28.92,29.48,29.76,30.],[1.89,2.,2.11,2.02,2.10,2.25,2.34,2.49,3.12,3.25,3.86])-dist
        exp=1.13
    else:
        y=ease((t-30.)/6.)
        down=ease((t-32.3)/4.6)
        beat=math.exp(-((t-41.99)/.091)**2)
        drift=ease((t-36.)/8.)
        a=112.*(1.-y)+3.2*math.sin(down*pi)-.5*drift+.21*beat
        e=33.+54.*y-2.*drift
        dist=5.52+4.17*ease((t-30.)/3.5)+1.48*down-.21*drift+.062*beat
        center=(2.03*down+.047*drift,.07*drift,1.47-.96*down)
        angle=33.-4.*down
        ap=.026-.013*down
        span=7.3
        paper=ease((t-33.15)/2.7)
        exp=1.13-.085*down
    if t>=42.56:
        # A dolly down the left leaf of the birthday card, and the reverse path home.
        entry=ease((t-42.56)/2.68)
        top=ease((t-47.93)/2.54)
        leave=ease((t-49.86)/2.44)
        wait=ease((t-51.4)/2.6)
        shotin=entry-leave
        a+=79.*entry-19.*ease((t-45.13)/3.24)-60.*top+.38*top-.42*leave
        e+=-43.*entry+47.31*top-5.67*leave+1.74*wait+18.*(ease((t-45.15)/1.71)-ease((t-46.89)/1.7))
        dist+=-3.25*entry+1.17*top+2.28*leave-.12*wait+.5*(ease((t-43.10)/.84)-ease((t-44.42)/.81))+.36*(ease((t-45.1)/1.02)-ease((t-47.)/1.13))
        angle+=.4*entry-1.8*top+1.66*leave
        floatup=ease((t-42.68)/2.01)-ease((t-44.77)/1.71)
        center=(center[0]*(1-entry)+2.055*leave-.084*(entry-top),center[1]*(1-entry)+.0562*leave-.074*(entry-top),center[2]+.989*floatup+.094*entry-.347*top+.077*leave)
        ap+=.013*(entry-top)-.006*(top-leave)
        focus_delta=-.231*(entry-top)
        span=7.3-3.29*shotin
        exp-=.077*shotin
    rt,up,fw=plane(a,e)
    eye=np.array(center)-dist*fw
    l=np.array([-.69+.22*sin(t*.52),.46+.2*cos(t*.42),.89])
    if t>=43.:
        blend=ease((t-43.)/4.6)
        l=(1.-blend)*l+blend*np.array([-.68+.11*math.sin(.9*t),.674-.219*math.cos(t*.78),.81])
    l/=np.linalg.norm(l)
    lightX=np.cross(l,[0,0,1]);lightX/=np.linalg.norm(lightX)
    lightY=np.cross(l,lightX)
    return dict(shot=k,T=float(t),F=math.tan(radians(angle*.5)),aperture=ap,focus=dist+focus_delta,exposure=exp,aim=(0.,0.,0.),eye=tuple(eye),rightV=tuple(rt),upV=tuple(up),front=tuple(fw),shift=shift,beam=tuple(l),lightX=tuple(lightX),lightY=tuple(lightY),span=span,groundZ=bg,paper=paper)
