"""AGAIN? | score, room and Foley for TAKE TWO. 120 BPM, 24 fps."""
from pathlib import Path
import os, math, re, json
from functools import lru_cache
import numpy as np
from scipy import signal
import soundfile as sf
os.chdir(Path(__file__).resolve().parent)
Path('proofs').mkdir(exist_ok=True)
sr=44100
def frames(t):return int(round(t*sr))
def note(key):
    return 12*(int(key[-1])+1)+{'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[key[0]]+key.count('#')
samples={}
source=Path('assets')
if not (source/'orchestra').is_dir():raise SystemExit('Run python prepare.py --instruments first.')
for path in (source/'orchestra').glob('*.wav'):
    name,key=path.stem.split('_',1)
    if name not in ('hp','bow','pno','vn','va','vc','pizz','pick','mal','clar'):continue
    root=note(key)+(0 if name in ('hp','bow') else 12)
    samples.setdefault(name,{})[root]=path
def filter_audio(a,hz,kind='low',order=2):
    return signal.sosfilt(signal.butter(order,hz,kind,fs=sr,output='sos'),a,axis=0).astype('f4')
def level(x):
    n=int(sr*.093)
    chunks=x[:len(x)//n*n].reshape(-1,n*2)
    return max(.00001,np.max(np.mean(chunks**2,axis=1))**.5)
def mono2st(x):
    return x if x.ndim==2 else np.stack((x,x),axis=-1)
def ramp(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
@lru_cache(48)
def sample(inst,midi):
    root=min(samples[inst],key=lambda a:abs(a-midi))
    x,r=sf.read(samples[inst][root],dtype='float32')
    x=mono2st(x)
    onset=np.argmax(np.max(abs(x),1)>np.max(abs(x))*(.023 if inst in ('pno','hp','pizz','pick','mal') else .06))
    cutoff={'pno':36,'hp':42,'vn':185,'va':89,'vc':48,'bow':120,'pizz':55,'pick':94,'mal':49,'clar':141}[inst]
    x=filter_audio(x,cutoff,'high',3)
    x=x[max(0,onset-int(r*(.004 if inst in ('pno','hp','pizz','pick','mal') else .093))):int(8*r)]
    # Keep room for the natural tuning and vibrato of the ensemble.
    cents={'pno':3.,'hp':6.,'vc':1.,'va':-1.,'vn':-1.5,'bow':0.,'mal':-2.,'pizz':-2.,'pick':-4.,'clar':-4.}[inst]
    rate=(r/sr)*2**((midi-root+cents/100)/12)
    pts=np.arange(0,len(x)-1,rate)
    index=pts.astype('i4')
    frac=(pts-index).astype('f4')[:,None]
    x=x[index]+(x[index+1]-x[index])*frac
    if inst=='pno':x=filter_audio(x,5200)
    if inst in ('vn','va'):x=filter_audio(x,5700)
    return x/level(x)
rng=np.random.default_rng(11122015)
buses={k:np.zeros((sr*54,2),np.float32) for k in ['keys','strings','air','drum','foley','old']}
events=[]
def place(stem,t,x,pan=0):
    i=frames(t)
    if i<0:x=x[-i:];i=0
    if i>=sr*54:return
    x=x[:sr*54-i]
    if pan!=0:x=x*np.sqrt(np.array([[1-pan,1+pan]],dtype='f4'))
    buses[stem][i:i+len(x)]+=x
def play(inst,t,key,dur,amp,pan=None,attack=None,release=None):
    midi=note(key) if isinstance(key,str) else key
    events.append((round(t,3),inst,midi,round(dur,3),round(amp,3)))
    instp=inst in ('pno','hp','pizz','pick','mal')
    amp*=rng.uniform(.95,1.05)
    if pan is None:pan={'vc':.33,'va':.13,'vn':-.32,'bow':.16,'hp':-.23,'pick':-.29,'pizz':.22,'mal':.16,'clar':-.09,'pno':np.clip((midi-63)*.015,-.36,.35)}[inst]
    if instp:t+=rng.uniform(-.008,.008)
    if inst=='clar':
        t-=.044
        if attack is None:attack=.049
        if release is None:release=.115
    if inst in ['pick','pizz','mal']:
        if release is None:release=.125 if inst!='mal' else .199
    if attack is None:attack=.0012 if instp else .29
    if release is None:release=.79 if instp else .66
    x=sample(inst,midi)
    x=x[:frames(dur+release)]
    scale=np.arange(len(x),dtype='f4')/sr
    env=ramp(0,attack,scale)*ramp(len(x)/sr,min(dur,.88*len(x)/sr),scale)
    if not instp and inst!='clar':
        env*=(.63+.37*np.sin(np.pi*scale/(len(x)/sr))+.104*np.sin(4.7*scale+float(midi)))
    y=x*(amp*env[:,None])
    if inst=='pno' and amp<.59:y=filter_audio(y,2900+amp*2000)
    place('keys' if instp else 'strings' if inst!='bow' else 'air',t,y,pan)
def hall(x,rt,lag):
    count=frames(rt)
    t=np.arange(count)/sr
    out=[]
    for k in range(2):
        ir=rng.normal(0,1,count)*np.exp(-6.908*t/rt)*ramp(0,.051,t)
        ir=filter_audio(ir,5700)
        ir/=np.linalg.norm(ir)
        ir=ir*.84
        for dt,lev in [(.011,.27),(.019,.17),(.033,.23),(.049,.13),(.062,.16),(.086,.12)]:
            ir[frames(dt+rng.uniform(0,.009))]+=lev
        ir=filter_audio(ir,137,'high',1)
        mix=.8*x[:,k]+.2*x[:,1-k]
        out.append(signal.oaconvolve(mix,ir)[:len(x)-frames(lag)])
    return np.pad(np.stack(out,axis=1),((frames(lag),0),(0,0)))
# Four noises in the cutting room. Close, dry stereo with a touch of mechanical drift.
def unit(x):
    return x/(np.sqrt(np.mean(x*x))+.000001)
def noise(d,lo,hi):
    return unit(filter_audio(filter_audio(rng.normal(size=frames(d)),lo,'high'),hi))
def direct(x,t,v,p=0,stem='foley'):
    place(stem,t,mono2st(x)*v,p)
def rub(t,d,v,p,loops=3,low=.0):
    z=np.arange(frames(d),dtype='f4')/frames(d)
    wav=(.5-.5*np.cos(2*np.pi*(loops*z+.059*np.sin(14.3*z))))**.51
    hand=ramp(0,.068,z)*ramp(1.,.908,z)*(.19+.81*wav)
    fine=noise(d,2330-low*800,7250-low*2200)
    rough=noise(d,430,1910-low*510)
    body=noise(d,217,498)
    bristle=noise(d,23,87)
    grain=rng.uniform(0,1,len(z))
    slip=(grain>.986)*rng.normal(size=len(z))
    tooth=unit(filter_audio(slip,3790))
    dry=.21*fine+.33*rough+.17*body+.19*tooth
    edge=signal.lfilter([.14],[1.,-1.85*np.cos(6.283*1183./sr),.85],dry)
    bite=unit(filter_audio(edge,563,'high'))
    pressure=np.clip(.81+.47*bristle,.08,1.58)
    x=hand**1.6*(dry*.81+.29*bite)*pressure
    gain=.59 if t<5 else (.495 if t<20 else .399)
    direct(x,t,v*gain,p)
    if t<5 or t>35:flick(t,rng.uniform(.061,.14),p,.832,.089)
def turn(t,d,v,pan,frq=1.,rate=1.):
    z=np.arange(frames(d),dtype='f4')/frames(d)
    x=.19*noise(d,1920,6900)+.87*noise(d,154*frq,424*frq)+.29*noise(d,677*frq,1353*frq)
    env=np.sin(np.pi*z)**2*ramp(0,.09,z)*ramp(1.,.91,z)
    pos=pan*np.sin(rate*np.pi*(z-.5))
    place('foley',t,(x*v*env)[:,None]*np.sqrt(1.+np.stack([-pos,pos],1)))
@lru_cache(64)
def percussion(f):
    x,r=sf.read(source/'orchestra'/(f+'.wav'),dtype='float32')
    x=mono2st(x)
    return x/level(x)
def hit(f,t,v=1.,p=0,rate=1.,dur=3.,stem='drum'):
    v0=percussion(f)
    q=np.arange(0,min(len(v0)-1,frames(dur)*rate),rate)
    i=q.astype(int)
    x=v0[i]+(v0[i+1]-v0[i])*(q-i)[:,None]
    x=x*ramp(len(x),len(x)*.68,np.arange(len(x)))[:,None]
    place(stem,t,x*v,p)
def flick(t,v,p=0,f=1.,metal=.31):
    d=.061
    z=np.arange(frames(d),dtype='f4')/sr
    pulse=np.exp(-z*375*f)
    j=noise(d,1350,6530)
    x=np.sin(6.283*z*(613.-112.*z/.011)*f)*np.exp(-z*207*f)
    x+=metal*np.sin(6.283*z*2990*f)*np.exp(-z*151*f)
    x+=.78*j*pulse+.36*noise(d,465,1963)*np.exp(-z*161*f)
    direct(x,t,v,p)
def projector(t,d,v,f=24):
    for j in range(int(d*f)):
        a=t+j/f+rng.uniform(-.001,.001)
        gain=(1. if j%2==0 else .57)*(.76+.24*np.cos(j*1.26))*rng.uniform(.9,1.1)
        flick(a,v*gain,-.22,rng.uniform(.8,1.04))
        flick(a+.014,v*gain*.53,.23,rng.uniform(1.11,1.34))
    z=np.arange(frames(d))/sr
    x=.47*np.sin(2*np.pi*z*f*4.03)+.6*noise(d,125,278)+.4*noise(d,650,5420)
    direct(x*ramp(0,.12,z)*ramp(d,d-.09,z),t,v*.104,.13)
def clack(t,v=1.):
    hit('click_1',t-.007,v*.103,-.06,.67,.13)
    flick(t,v*1.07,.2,.73,.53)
    flick(t+.036,v*.57,-.31,1.31)
    hit('tap_2',t+.016,v*.095,-.06,.75,.18)
def kick(t,v,hard=False):
    x=percussion('bd_mf1' if hard else 'bd_pp1')
    place('drum',t-.026,filter_audio(x[:frames(3.)],192)*v)
def tail(key,t,d,v,p):
    x=sample('hp',note(key))[:frames(d)][::-1]
    s=np.arange(len(x))/len(x)
    x=x*(ramp(0,.90,s)*ramp(1.,.934,s))[:,None]
    place('air',t-len(x)/sr,x/level(x)*v,p)
def cymbal(t,d,v):
    x=filter_audio(percussion('cym_mp1')[:frames(d)][::-1],6510)
    s=np.arange(len(x))/len(x)
    x=x*(ramp(0,.89,s)*ramp(1.,.979,s))[:,None]
    place('air',t-len(x)/sr,x/level(x)*v,.25)
# The previous soundtrack is physically stopped. The music will have to start over.
x,r=sf.read(source/'first-take.flac',dtype='float32')
z=np.arange(frames(1.29))/sr
phase=np.cumsum(1.008-.992*ramp(.688,1.196,z))+.179*sr
old=np.stack([np.interp(phase,np.arange(len(x)),x[:,j]) for j in range(2)],1)
place('old',0,old/level(old)*.68*(ramp(0,.049,z)*ramp(1.26,1.055,z))[:,None])
projector(.014,1.098,.185,20)
turn(.066,.89,.095,-.76)
clack(1.115,.82)
rub(1.60,.719,.237,.16,1,.85)
rub(2.138,.339,.152,.19,1)
for tm,du,reps in [(2.368,.286,3),(2.683,.217,2),(2.932,.221,2),(3.179,.142,1),(3.29,.233,1)]:
    rub(tm,du,.196,.462,reps)
rub(4.30,.433,.31,-.08,1,.79)
hit('rake_Fast_rr1',4.564,.116,.08,1.72,.28)
clack(4.779,1.47)
kick(4.78,.41)
turn(4.71,.62,.147,-.86,1.28)
turn(4.88,.51,.113,.89,.86)
tail('D4',5.5,.61,.125,-.31)
projector(5.47,2.15,.252)
for j in [5.5,6.5]:
    hit('click_1',j,.152,.14,.973 if j<6 else 1.31)
    hit('tap_2',j,.124,-.37,.88)
    z=np.arange(frames(.092))/sr
    direct(np.sin(2*np.pi*z*1000)*ramp(0,.006,z)*ramp(.092,.051,z),j,.084,.023)
    clack(j,.5)
    kick(j,.248)
# A storm of paper. The accelerating flip resolves in the paired ones.
for start,d,v in [(7.50,2.35,.21),(9.886,1.54,.16),(12.216,1.25,.252)]:
    turn(start-.25,d+.289,v*.62,.76,1.36)
    for j in range(159):
        u=(j+.2)/160.
        flick(start+u*d,v*np.sin(np.pi*u)**.68*rng.uniform(.55,1.11),rng.uniform(-.8,.8),rng.uniform(.63,1.55),.065)
for i,(tm,gain,pan) in enumerate([(7.41,.097,.36),(8.39,.055,-.39),(9.96,.095,-.32),(10.638,.111,.41),(12.24,.141,.39),(12.87,.137,-.47)]):
    hit(f'roll_v1_rr{i%2+1}',tm,gain,pan,1.32)
for t,d,p,v in [(13.25,.74,-.81,.105),(14.55,1.03,.52,.089),(15.52,.5,-.59,.12),(19.23,1.13,-.71,.177),(20.6,1.34,.86,.09),(21.86,1.52,-.82,.084),(23.04,.95,.72,.133),(25.04,1.41,-.51,.129),(28.3,2.14,.54,.088),(34.09,1.84,-.57,.136)]:
    turn(t,d,v,p,.81)
clack(15.992,.86)
projector(16.,3.79,.203,12)
for g,t in enumerate([16.+7/12,17.,17.33,17.68,18.,18.32,18.55,18.81,19.04]):
    flick(t,.627 if g<2 else .19,0,.73+.09*g,.18)
    if g>=2:rub(t,.257 if g<5 else .126,.154 if g<6 else .091,-.12+.04*g,2)
rub(35.447,.407,.163,-.36,1,.95)
clack(35.667,.59)
for start,d,n in [(36.13,.68,4),(37.26,.86,5),(38.52,.787,4),(39.88,.831,4),(41.04,.489,2)]:
    for k in range(n):
        rub(start+d*k/n,d/n*rng.uniform(.8,1.14),rng.uniform(.107,.161),.12+.41*k/n,int(rng.integers(1,4)),.46)
rub(41.503,.146,.121,.59,1)
turn(41.673,.386,.084,.39)
kick(41.961,.36)
hit('click_1',41.958,.076,.32,.46,.169)
flick(41.965,.79,.33,.414,.046)
hit('tap_2',41.943,.167,.23,.49,.198)
rub(41.996,.119,.16,.27,1,.9)
flick(42.146,.31,.23,.782,.05)
# The little question. Intervals from the rejected film, played with the fingers.
def seq(i,t,data,v=1.,dt=.5):
    for a,b,d,g in data:play(i,t+a*dt,b,d*dt,g*v)
def arp(i,t,keys,v=.26,step=.125,d=.24,pan=None):
    for j,k in enumerate(keys.split()):
        play(i,t+step*j,k,d,v*(1.-.066*(j%4))*(1.09 if j%3==0 else .966),pan)
def stab(i,t,keys,v=.26,d=.24,spread=.009):
    for j,k in enumerate(keys.split()):
        play(i,t+spread*j,k,d,v*(1.-.041*j))
def hold(i,t,keys,v,d,att=.32,rel=.36):
    for j,k in enumerate(keys.split()):
        play(i,t-.096+.033*j,k,d+.065,v*(.97-.046*j),attack=att,release=rel)
seq('pizz',0,[(1.15,'D2',.43,.291),(2.332,'A2',.35,.234),(3.27,'D3',.34,.24),(4.77,'A2',.31,.46)],dt=1)
seq('mal',0,[(2.342,'D4',.31,.131),(2.723,'A4',.31,.145),(3.206,'E5',.24,.21),(3.442,'F#5',.4,.217),(4.782,'D4',.166,.213)],dt=1)
play('pick',3.45,'F#5',.17,.19)
play('clar',3.519,'A4',.28,.122)
play('clar',3.891,'B4',.226,.098)
for j,t in enumerate([5.5,6.5]):
    stab('pizz',t,['D2 A2','A2 E3'][j],.29)
    play('mal',t,['D4','E4'][j],.21,.18)
    stab('pick',t+.384,['F#4 A4','E4 B4'][j],.149,.19)
    play('pick',t+.785,['E4','C#5'][j],.19,.23)
    flick(t+.752,.318,.39)
arp('hp',6.993,'A3 E4 A4 C#5',.156,.125,.38)
# 3 + 3 + 2 with scurrying intervening semiquavers.
def bar(t,low,mid,high,sky,gain=1.,motion=1):
    a,b,c,d=mid.split()
    for u,k,v,du in [(0,low,.395,.37),(.748,a,.253,.18),(1.,b,.228,.28),(1.485,a,.305,.23),(1.751,c,.189,.19)]:
        play('pizz',t+u,k,du,v*gain)
    for u,k,v in [(.25,a,.18),(.375,c,.113),(.5,b,.165),(.75,d,.199),(1.138,c,.146),(1.25,b,.176),(1.5,d,.134),(1.758,c,.143)]:
        play('mal',t+u,k,.137,v*gain)
    for j,(u,v) in enumerate([(.008,.172),(.37,.15),(.744,.192),(1.26,.137),(1.497,.201)]):
        ks=high.split()
        play('pick',t+u,ks[j%len(ks)],.154,v*gain,-.31 if j%2 else -.18)
        if j in (0,2,4):play('pick',t+u+.015,ks[(j+1)%len(ks)],.149,v*.808*gain,.32)
    for i,k in enumerate(sky.split()):
        vel=(.266 if i in (0,3) else .199)*gain
        if k=='-':continue
        tm=t+i*.25
        play('mal',tm,k,.169,vel,.15)
        if i in (0,3,6):play('pick',tm,k,.19,vel*.88)
        if i%2==0:play('hp',tm,k,.39,vel*.491)
    for i in range(8):
        if i%3==1:
            hit('tap_2',t+i*.25,.045*gain,.44,.943,.103)
        else:
            flick(t+i*.25,.328*gain,.39 if i%2 else -.47,1.21 if i%3 else .76,.205)
    kick(t,.298*gain)
    if motion:
        hit('shim_2',t+.478,.049*gain,.46,1.21,.36)
        hit('shim_2',t+1.474,.056*gain,-.45,1.07,.39)
bar(7.5,'D2','A2 D3 F#3 A3','D4 F#4 A4 E5','D4 A4 - E5 F#5 - A4 D5')
bar(9.5,'G2','D3 G3 B3 D4','B3 F#4 A4 D5','B4 D5 - A5 F#5 E5 D5 -')
bar(11.5,'B2','F#3 B3 D4 F#4','B3 D4 F#4 A4','F#5 - D5 B4 A4 - F#4 D4',1.04)
bar(13.5,'A2','E3 A3 C#4 E4','C#4 E4 A4 B4','A4 E5 F#5 A5 E5 C#5 B4 E4',.962)
seq('clar',7.5,[(0,'D4',.47,.19),(.76,'A4',.318,.15),(1.5,'E5',.69,.21),(2.25,'F#5',.46,.175),(2.91,'E5',.19,.17),(3.5,'D5',.58,.189),(4.15,'B4',1.05,.22),(5.5,'A4',.35,.157),(6.,'G4',.54,.21),(6.77,'F#4',.26,.167),(7.25,'G4',.37,.167),(8.,'D4',.6,.168),(8.756,'F#4',.36,.165),(9.5,'A4',1.42,.237),(11.14,'F#4',.28,.156),(11.5,'G4',.32,.169),(12.,'A4',1.2,.251),(13.5,'C#5',.83,.189),(14.5,'B4',.49,.178),(15.25,'A4',.41,.166)])
for tm,k in [(7.5,'D3'),(9.5,'G3'),(11.5,'B3'),(13.5,'A3')]:
    hold('vc',tm,k,.184,1.248,.39,.507)
    hold('va',tm+.28,{'D3':'F#4','G3':'D4','B3':'F#4','A3':'E4'}[k],.095,1.21,.65)
tail('E5',11.49,1.36,.086,-.23)
hit('tap_2',11.495,.143,.37,1.53)
stab('pno',11.49,'B2 F#3 D4 F#4',.173,.813)
cymbal(13.475,1.37,.097)
tail('A4',13.5,1.25,.126,.43)
stab('pick',15.51,'A4 E5 C#5',.266,.243)
stab('pizz',15.49,'A2 E3',.369,.258)
arp('mal',15.485,'A4 C#5 E5 A5',.234,.111,.194)
hit('rake_Fast_rr1',15.616,.093,.39,1.5,.394)
# Hold the breath. The seed hits the staff twice and starts making notes.
play('mal',16.573,'D3',.257,.36,-.062)
play('pizz',16.582,'D2',.219,.36)
play('pick',16.607,'D4',.163,.182)
play('mal',16.769,'A4',.125,.171)
play('mal',17.,'A3',.222,.31)
play('pizz',17.002,'A2',.27,.26)
play('pick',17.007,'A4',.167,.213)
for j,k in enumerate('D4 F#4 A4 B4 E5 F#5 A5'.split()):
    t=17.293+j*.191
    play('mal',t,k,.205,.177+j*.013,-.381+j*.123)
    play('pick' if j<5 else 'hp',t+.014,k,.27,.151)
hold('va',17.41,'A3 D4',.111,1.474,.68)
stab('pno',18.632,'G3 D4 B4 D5',.181,.799,.027)
stab('pizz',18.638,'G2 D3',.289)
arp('hp',18.702,'D5 G5 A5 B5',.15,.091,.509)
play('clar',18.797,'D5',.286,.17)
play('clar',19.121,'E5',.224,.153)
play('clar',19.407,'F#5',.338,.171)
tail('F#4',19.99,1.31,.145,-.42)
cymbal(19.992,1.059,.091)
# Into the gate. The pinwheel takes the 3:3:2 ostinato and enlarges it.
bar(20.,'B2','F#3 B3 D4 F#4','D4 F#4 A4 B4','D5 B4 F#4 D4 F#4 B4 D5 F#5',.902)
bar(22.,'G2','D3 G3 B3 D4','B3 D4 G4 A4','E5 D5 B4 A4 G4 B4 D5 A5',.906)
bar(24.,'A2','E3 A3 B3 E4','B3 D4 E4 A4','E5 A4 D5 E5 B5 A5 G5 E5',.934)
for t,bass,body,top in [(20,'B2 F#3','D4 A4','B4'),(22,'G2 D3','B3 G4','D5'),(24,'A2 E3','C#4 A4','E5')]:
    hold('vc',t,bass,.218,1.81,.316,.526)
    hold('va',t,body,.149,1.87,.44,.469)
    hold('vn',t,top,.174,1.83,.532,.451)
    play('bow',t-.21,top,1.81,.067,.43,attack=.59)
    kick(t,.285)
seq('clar',20,[(0,'D4',.541,.232),(.75,'F#4',.546,.207),(1.5,'B4',.901,.217),(2.5,'A4',.49,.167),(3,'F#4',.97,.166),(4.,'E4',.83,.191),(5.,'G4',.48,.164),(5.84,'B4',.785,.184),(6.9,'D5',.917,.226),(8,'C#5',1.49,.216),(9.5,'B4',1.25,.188),(11,'A4',.784,.197)])
tail('D5',23.48,1.36,.105,.36)
kick(23.494,.354,True)
hit('roll_v1_rr2',23.32,.105,-.41,1.26)
for j,k in enumerate('A2 E3 A3 B3 C#4 E4 A4 B4 C#5 E5 A5'.split()):
    play('hp',24.77+j*.111,k,.624,.161+.009*j,-.54+.083*j)
cymbal(26.,2.359,.131)
tail('D4',26.,1.51,.124,.37)
# One long breath: four notes stretched out by a factor of four.
voices=[
 (26.,2.,'D2 A2','F#3 A3','D4 F#4','D4','D2 A2 D3 F#3 A3 D4 E4 A4'),
 (28.,2.,'F#2 C#3','F#3 A3','C#4 E4','A4','F#2 C#3 F#3 A3 C#4 E4 A4 C#5'),
 (30.,2.,'G2 D3','G3 B3','D4 A4','E5','G2 D3 G3 B3 D4 E4 B4 D5'),
 (32.,2.,'B2 F#3','B3 D4','A4 D5','F#5','B2 D3 F#3 B3 D4 A4 D5 F#5'),
 (34.,1.71,'A2 E3','B3 D4','E4 A4','E5','A2 E3 A3 B3 D4 E4 A4 E5')]
for j,(t,d,b,c,e,h,ar) in enumerate(voices):
    strength=[1.,.902,1.131,1.09,.915][j]
    hold('vc',t,b,.307*strength,d-.046,.363,.49)
    hold('va',t,c,.197*strength,d-.137,.51,.46)
    hold('vn',t,e,.146*strength,d-.169,.633,.57)
    hold('vn',t,h,.301*strength,d-.115,.467,.637)
    play('bow',t-.26,h,d-.219,.069,.4,attack=.751)
    play('pno',t+.011,h,.934,.317*strength)
    stab('pno',t,b,.217*strength,.962,.021)
    play('hp',t-.002,h,1.179,.167*strength)
    play('pizz',t,b.split()[0],.441,.295*strength)
    parts=ar.split()
    for k,ix in enumerate([0,2,3,4,7,6,5,3]):
        tm=t+k*.25
        play('hp',tm,parts[ix],.704,.211*strength*(1. if k%3==0 else .814),-.39)
        if k in (1,3,4,6):
            play('mal',tm,parts[ix],.274,.125*strength,.365)
        if k in (0,2,3,5,6) and j<4: play('pick',tm,parts[max(4,ix)],.29,.155*strength,.283)
    if j!=4:kick(t,.38*strength,j in (0,2))
    if j in (0,1,2,3):
        hit('shim_2',t+.49,.037,.457,1.,.49)
        hit('tap_2',t+1.492,.042,-.381,.714,.59)
seq('clar',26,[(1.,'F#4',1.797,.145),(3.,'E4',.821,.138),(4.,'C#4',1.21,.141),(5.49,'E4',1.846,.163),(7.46,'F#4',.62,.132),(8.2,'G4',1.167,.178),(9.5,'B4',1.26,.179),(11.,'A4',1.14,.139),(12.375,'D5',2.013,.167),(15.,'A4',1.12,.167),(16.5,'B4',1.36,.164),(18.,'A4',.99,.137)])
cymbal(30.02,2.084,.132)
tail('B4',30.,1.39,.17,-.35)
hit('roll_v1_rr2',29.39,.117,.26,.88)
tail('F#5',32.,1.614,.117,.48)
kick(34.,.325)
tail('E5',35.632,1.77,.167,-.39)
cymbal(35.612,2.25,.116)
kick(35.625,.39)
# The letter is a coda. A reply in the middle voice for each line of the note.
hold('vc',35.639,'D2 A2',.256,2.07,.223,.97)
hold('va',35.639,'F#3 D4',.133,2.099,.321,.947)
hold('vn',35.639,'A4 D5',.143,1.719,.33,.97)
stab('pno',35.654,'D3 A3 D4 F#4 A4 D5',.22,1.65,.048)
seq('pno',36.,[(.18,'D4',1.59,.321),(.938,'A4',1.454,.281),(1.405,'E5',.749,.289),(1.992,'F#5',.824,.271),(2.39,'E5',.652,.185),(2.746,'D5',.815,.291),(3.206,'B4',.735,.226),(3.667,'A4',.791,.225),(4.347,'F#4',.658,.243),(4.75,'A4',.511,.229),(5.113,'B4',.593,.179),(5.315,'A4',.454,.146)],dt=1)
for j,(tm,base,top,k) in enumerate([(37.245,'G2 D3','B3 D4','D5'),(38.588,'B2 F#3','B3 F#4','D5'),(39.933,'A2 E3','B3 E4','E5'),(41.95,'D2 A2','D4 F#4','A4')]):
    hold('vc',tm,base,.127 if j<3 else .182,1.27,.327,.571)
    hold('va',tm,top,.112,1.21,.416,.512)
    stab('pno',tm,base+' '+top,.168 if j<3 else .214,1.09,.034)
    play('hp',tm+.044,k,.864,.149)
play('mal',39.363,'A4',.194,.098,.52)
play('mal',39.798,'D5',.262,.143,.49)
arp('hp',40.48,'A3 E4 A4 B4 E5',.121,.216,.651)
stab('pno',41.978,'A4 D5',.211,.922,.031)
play('mal',41.986,'D5',.891,.121,.27)
play('hp',42.104,'F#5',.835,.104,-.29)
play('hp',42.158,'A5',.858,.081,.27)

# The cancellation stamp was about to be the last word. One more turn.
# Mend the film into six strips, then answer the descending light with six bells.
def bell(at,pitch,v,x):
    z=np.arange(frames(2.64))/sr
    hz=440*2**((note(pitch)-69)/12)
    y=np.zeros_like(z)
    for order,decay,amp in [(1.,.721,1.),(1.003,.69,.66),(2.01,.531,.164),(2.975,.208,.101),(4.14,.174,.055),(6.52,.052,.015)]:
        y+=amp*np.sin(2*np.pi*hz*order*z)*np.exp(-z/decay)
    direct(y*ramp(0,.011,z)*ramp(2.63,2.2,z),at,v,x,'air')
tail('A4',43.854,1.17,.096,-.26)
for j,k in enumerate('D5 A4 F#4 E4 D4 A3'.split()):
    tm=42.896+.197*j-.009*j*j
    flick(tm,.336,.4-.14*j,1.21-.123*j,.191)
    play('mal',tm,k,.192,.109+.013*j,.41-.146*j)
    play('pick',tm,k,.199,.101,-.27)
turn(42.842,1.54,.104,-.761,1.3)
turn(44.399,1.15,.116,.83,1.58)
turn(45.267,1.16,.103,-.59,.71)
for i in range(5):
    hit('roll_v1_rr'+str(1+i%2),43.399+i*.347,.061+.008*i,.462-.201*i,1.49-.109*i,.677)
    rub(43.68+i*.31,.325,.073,.379-.14*i,2,.54)
for tm,bs,inside,lead,ar,sx in [
    (44.,'B2 F#3','D4 F#4','A4','B2 F#3 B3 D4 A4 F#4',1.),
    (45.5,'G2 D3','G3 B3','D5','G2 D3 A3 B3 D4 F#4',.97),
    (47.,'E2 B2','G3 B3','E5','E3 B3 D4 G4 A4 B4',1.076),
    (48.5,'A2 E3','A3 D4','F#5','A2 E3 A3 C#4 E4 A4',.98)]:
    hold('vc',tm,bs,.211*sx,1.43,.294,.41)
    hold('va',tm,inside,.154*sx,1.47,.364,.39)
    hold('vn',tm,lead,.231*sx,1.31,.441,.574)
    play('bow',tm-.187,lead,1.42,.091,.4,attack=.431)
    play('pizz',tm,bs.split()[0],.373,.234)
    kick(tm,.256*sx)
    arp('hp',tm,ar,.229,.25,.54,-.34)
    stab('pno',tm,bs+' '+inside,.155,.963,.029)
    play('pno',tm+.023,lead,.87,.239)
    play('mal',tm+.747,ar.split()[-2],.37,.113,.44)
for j,k in enumerate('D4 A4 D5 E5 F#5 A5'.split()):
    tm=45.87+.135*j
    pan=-.57*math.cos(j*np.pi/3.)
    play('pick',tm,k,.18,.176,pan)
    hit('click_1',tm,.061,pan,.745+.083*j,.148)
    flick(tm,.381,pan,.591+.173*j,.342)
tail('B4',46.861,1.85,.103,-.36)
cymbal(46.853,1.547,.069)
kick(46.82,.326)
for j,k in enumerate('G4 B4 E5 F#5 A5 B5'.split()):
    tm=47.01+.239*j
    bell(tm,k,.096+.008*j,.46*math.sin(np.pi*j/3.-1.))
    play('hp',tm+.023,k,.53,.154,.41)
turn(46.802,1.802,.063,.67,1.94)
cymbal(48.568,2.051,.093)
tail('F#5',48.577,1.329,.158,.27)
bell(48.54,'D6',.114,.097)
hold('vn',48.717,'A4 E5',.161,1.263,.511,.462)
play('pno',49.471,'E5',.719,.262)
tail('A4',50.537,1.174,.104,-.169)
# The shadow meets the paper on the downbeat.
hold('vc',50.5,'D2 A2',.251,1.844,.226,.919)
hold('va',50.5,'D3 F#3',.196,1.864,.477,.742)
hold('vn',50.5,'A4 D5',.182,1.711,.403,.869)
kick(50.489,.318)
hit('tap_2',50.56,.072,-.31,.73,.178)
flick(50.568,.476,-.31,.495,.225)
stab('pno',50.526,'D2 A2 D3 F#3 D4 A4 D5',.214,1.314,.027)
play('hp',50.561,'D5',1.409,.206,.3)
rub(50.421,.279,.14,-.39,1,.54)
bell(50.572,'A5',.075,.112)
seq('pno',50.92,[(0,'A4',.79,.153),(.424,'E5',.644,.19),(.758,'F#5',.611,.189),(1.313,'D5',.829,.201)],dt=1.)
stab('hp',52.19,'D4 A4 D5',.143,1.113,.044)
play('mal',52.26,'D5',.621,.101)
bell(52.264,'D6',.052,-.23)

keys,strings,air,drum,foley,old=buses.values()
music=keys+strings+air+drum
music+=hall(keys*.384+strings*.349+air*.59+drum*.128,2.32,.019)
music+=hall(keys*.156+strings*.192+air*.313,4.01,.047)
fx=foley+hall(foley*.213,.67,.012)
blend=music+fx+old
blend=filter_audio(blend,34,'high')
t=np.arange(len(blend))/sr
ride=np.interp(t,[0,1.24,2.,4.37,4.78,5.49,7.,7.5,9.,11.45,13.5,15.86,16.9,18.3,19.9,20.1,23.,26.,29.,30.,32.,35.,35.8,36.6,39.,41.7,42.,43.],[1.23,1.34,1.61,1.56,1.16,1.37,1.3,1.12,1.17,1.13,1.159,1.242,1.43,1.34,1.13,1.,1.021,.986,.99,.944,.97,1.02,1.107,1.286,1.378,1.399,1.281,1.169])
ride*=np.interp(t,[42.,43.,44.,46.,48.5,50.,50.54,51.7,52.25,53.7],[1.,1.,.953,.884,.79,.872,.941,1.072,1.13,1.084])
blend*=(ramp(0,.017,t)*ramp(53.991,52.506,t)*ride)[:,None]
blend*=.148/np.sqrt(np.mean(blend**2))
blend=.849*np.tanh(blend/.849)
sf.write('assets/score.wav',blend,sr,subtype='PCM_24')
Path('proofs/score-events.json').write_text(json.dumps(sorted(events),indent=1))
print('events:',len(events),'peak',round(20*np.log10(np.max(abs(blend))),2),'rms',round(20*np.log10(np.mean(blend**2))*.5,2),'dB')
print('2-second RMS dB:',np.round(10*np.log10(np.mean(blend.reshape(27,-1)**2,axis=1)),1))
