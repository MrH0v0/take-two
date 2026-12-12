"""A Flower for OpenAI / Made with You — original score, twenty measures at quarter = 80."""
from pathlib import Path
import os, math, re, json
from functools import lru_cache
import numpy as np
from scipy import signal
import soundfile as sf
os.chdir(Path(__file__).resolve().parent)
Path('proofs').mkdir(exist_ok=True)
Path('assets').mkdir(exist_ok=True)
sr=44100
def frames(t):return int(round(t*sr))
def note(key):
    return 12*(int(key[-1])+1)+{'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[key[0]]+key.count('#')
samples={}
for path in Path('../assets/orchestra').glob('*.wav'):
    name,key=path.stem.split('_',1)
    if name not in ('pno','vc','va','vn','hp','bow'):continue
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
    onset=np.argmax(np.max(abs(x),1)>np.max(abs(x))*(.023 if inst in ('pno','hp') else .06))
    cutoff={'pno':36,'hp':42,'vn':185,'va':89,'vc':48,'bow':120}[inst]
    x=filter_audio(x,cutoff,'high',3)
    x=x[max(0,onset-int(r*(.004 if inst in ('pno','hp') else .093))):int(8*r)]
    # Keep room for the natural tuning and vibrato of the ensemble.
    cents={'pno':3.,'hp':6.,'vc':1.,'va':-1.,'vn':-1.5,'bow':0.}[inst]
    rate=(r/sr)*2**((midi-root+cents/100)/12)
    pts=np.arange(0,len(x)-1,rate)
    index=pts.astype('i4')
    frac=(pts-index).astype('f4')[:,None]
    x=x[index]+(x[index+1]-x[index])*frac
    if inst=='pno':x=filter_audio(x,5200)
    if inst in ('vn','va'):x=filter_audio(x,5700)
    return x/level(x)
rng=np.random.default_rng(11122015)
buses={k:np.zeros((sr*60,2),np.float32) for k in ['keys','strings','air','drum']}
events=[]
def place(stem,t,x,pan=0):
    i=frames(t)
    if i<0:x=x[-i:];i=0
    if i>=sr*60:return
    x=x[:sr*60-i]
    if pan!=0:x=x*np.sqrt(np.array([[1-pan,1+pan]],dtype='f4'))
    buses[stem][i:i+len(x)]+=x
def play(inst,t,key,dur,amp,pan=None,attack=None,release=None):
    midi=note(key) if isinstance(key,str) else key
    events.append((round(t,3),inst,midi,round(dur,3),round(amp,3)))
    instp=inst in ('pno','hp')
    amp*=rng.uniform(.95,1.05)
    if pan is None:pan={'vc':.33,'va':.13,'vn':-.32,'bow':.16,'hp':-.23,'pno':np.clip((midi-63)*.015,-.36,.35)}[inst]
    if instp:t+=rng.uniform(-.014,.014)
    if attack is None:attack=.002 if instp else .49
    if release is None:release=.79 if instp else .66
    x=sample(inst,midi)
    x=x[:frames(dur+release)]
    scale=np.arange(len(x),dtype='f4')/sr
    env=ramp(0,attack,scale)*ramp(len(x)/sr,min(dur,.88*len(x)/sr),scale)
    if not instp:
        env*=(.63+.37*np.sin(np.pi*scale/(len(x)/sr))+.104*np.sin(4.7*scale+float(midi)))
    y=x*(amp*env[:,None])
    if inst=='pno' and amp<.59:y=filter_audio(y,2900+amp*2000)
    place('keys' if instp else 'strings' if inst!='bow' else 'air',t,y,pan)
def cue(t,notes,dur,amp=.36,inst='pno',spacing=.025):
    for j,k in enumerate(notes.split()):
        play(inst,t+j*spacing,k,dur,amp*(.9+.1*j))
def line(inst,t,seq,base=1.):
    for offset,key,dur,amp in seq:play(inst,t+offset*.75,key,dur*.75,amp*base)
def swell(inst,t,keys,dur,amp,pan=None,att=.67):
    for j,key in enumerate(keys.split()):
        play(inst,t-.14+j*.04,key,dur+.12,amp,pan,att,min(dur*.42,.85))
# bass, fifth / inner voices. D moves between a root, a seventh and an open suspension.
changes=[
(0,3,'D2 A2','D3 A3','F#4 A4','E5'),
(3,3,'G2 D3','G3 B3','D4 A4','F#5'),
(6,1.5,'B2 F#3','D3 A3','D4 F#4','D5'),
(7.5,1.5,'A2 E3','E3 A3','D4 E4','A4'),
(9,3,'D2 A2','F#3 A3','D4 A4','E5'),
(12,3,'G2 D3','D3 B3','D4 F#4','A4'),
(15,1.5,'A2 E3','A3 D4','E4 A4','B4'),
(16.5,1.5,'A2 E3','A3 C#4','E4 A4','C#5'),
(18,3,'B2 F#3','D3 A3','D4 F#4','B4'),
(21,3,'G2 D3','G3 B3','D4 F#4','A4'),
(24,3,'F#2 A2','A3 D4','E4 A4','D5'),
(27,3,'A2 E3','G3 C#4','E4 A4','E5'),
(30,3,'E2 B2','G3 B3','D4 F#4','B4'),
(33,3,'G2 D3','G3 B3','D4 F#4','A4'),
(36,3,'B1 F#2','B2 D3','F#4 B4','C#5'),
(39,1.5,'A1 E2','A2 G3','D4 G4','B4'),
(40.5,1.5,'A1 E2','A2 G3','C#4 E4','A4'),
(42,3,'D2 A2','F#3 A3','D4 A4','F#5'),
(45,3,'G2 D3','G3 B3','D4 F#4','A5'),
(48,1.5,'B2 F#3','F#3 A3','D4 F#4','D5'),
(49.5,1.5,'A2 E3','E3 A3','C#4 E4','C#5'),
(51,3,'G2 D3','D3 B3','D4 F#4','B4'),
(54,1.5,'A2 E3','A3 D4','D4 E4','A4'),
(55.5,.75,'A2 E3','G3 C#4','E4 A4','C#5'),
(56.25,3.75,'D2 A2','F#3 A3','D4 F#4','A4')]
for i,(t,d,low,mid,hi,top) in enumerate(changes):
    if t==0:
        cue(.08,'D3 A3',3.88,.194)
        continue
    drive=np.interp(t,[0,6,9,15,19,24,27,30,33,36,40.5,42,45,48,51,54,56.25],[.18,.35,.47,.55,.44,.69,.7,.39,.55,.91,1.,1.2,1.19,1.,.75,.51,.34])
    root=low.split()[0]
    play('pno',t+.014,root,d+.32,drive*.54+.064)
    play('pno',t+.04,low.split()[1],d,.28*drive)
    if 6<=t:
        swell('vc',t,root,d-.09,drive*.55,att=min(d*.49,.56))
    if t>=9:
        swell('va',t,mid.split()[1],d-.12,drive*.345,att=min(d*.5,.72))
    if 15<=t<=28 or 32<t<=49.5:
        swell('vc',t,mid.split()[0],d-.15,drive*.273,.02,.48)
    if t>=12:
        swell('vn',t,hi.split()[0],d-.16,drive*.28,-.23,.59)
    if 21<=t<=55:
        swell('vn',t,hi.split()[1],d-.14,drive*.257,-.41,.58)
    if 21<=t<=39 or t>=48:
        swell('vn',t,top,d-.13,drive*.236,-.13,min(.85,d*.5))
    if t>=9 and t!=56.25:
        cue(t+.34,mid,d-.18,.27*drive)
    if 17<t<30 or 35<t<51:
        arp=mid.split()+hi.split()+[top]+hi.split()[::-1]+mid.split()[1:]
        for j,key in enumerate(arp[:round(d/.375)]):
            play('hp',t+j*.375+.018,key,min(1.7,d+.08-j*.375),drive*(.185+.048*math.cos(j*1.45)))
# Treble part. The second phrase is an answer with a changed ending.
line('pno',.11,[
 (0,'D4',3.2,.59),(1,'A4',2.87,.52),(2.45,'E5',1.5,.43),(3.05,'F#5',2.9,.48),
 (4.13,'B3',3.1,.25),(4.94,'D4',3,.37),(6.03,'A4',1.9,.46),(7.53,'F#4',1.05,.32),
 (8.05,'D5',2.18,.42),(9.48,'B4',.84,.34),(10.02,'A4',2.29,.41),(11.03,'E4',2.18,.28)])
line('pno',9.04,[
 (0,'D4',3,.55),(.95,'A4',2.86,.51),(2.52,'E5',1.82,.51),(3,'F#5',2.28,.48),
 (4,'A5',2.67,.48),(5.51,'F#5',1.61,.31),(6.06,'E5',1.64,.42),(7.54,'D5',1.61,.34),
 (8,'B4',1.61,.44),(9.02,'A4',2.78,.37),(10.09,'C#5',1.29,.37),(11.45,'E5',1.26,.36),
 (12,'D5',3.06,.56),(13,'A4',2.32,.39),(14.54,'F#4',1.5,.45),(15.04,'E4',1.11,.26),
 (16,'D4',2.74,.43),(17.5,'B3',2.84,.33),(18.02,'A4',2.13,.43),(19.51,'B4',1.19,.36)])
line('pno',24.02,[
 (0,'D5',3.05,.56),(1,'E5',1.51,.43),(1.5,'F#5',2.37,.41),(3.08,'A5',1.39,.37),
 (4,'G5',1.83,.46),(5.5,'E5',1.16,.35),(6.02,'C#5',1.89,.33),(7,'B4',1.21,.22)])
# One eleven-note harp figure appears as the glass takes shape.
for i,k in enumerate('E3 B3 D4 F#4 A4 B4 D5 F#5 G5 A5 B5'.split()):
    play('hp',30.035+i*.497,k,2.4,.386-.014*i)
line('pno',30.05,[(0,'G4',3.47,.42),(3.05,'E4',1.94,.25),(4,'B4',2.56,.46),(5.47,'A4',1.47,.33),(6.08,'F#4',1.49,.28),(7,'D4',1.08,.25)])
for offset,melody in [(36,'B3 F#4 B4 C#5 D5 F#5 D5 C#5'),(39,'G4 B4 D5 E5 C#5 E5 A5 C#6')]:
    for k,v in enumerate(melody.split()):play('pno',offset+.377*k,v,1.41,.34+.013*k)
for i,k in enumerate('A3 E4 A4 B4 C#5 E5 A5 B5 C#6'.split()):play('hp',40.55+i*.161,k,1.32,.22+.009*i)
# In full bloom, the violins finally complete the opening interval.
line('vn',41.76,[
 (0,'D5',1.21,.61),(1.02,'A5',1.61,.604),(2.51,'E5',.74,.49),(3.,'F#5',1.21,.58),
 (4.,'B5',1.76,.57),(5.59,'A5',1.06,.56),(6.64,'F#5',1.52,.55),(8.,'D5',2.1,.42),
 (10.11,'E5',1.52,.34),(11.65,'D5',3.6,.25)])
line('pno',42.02,[
 (0,'D4',2.8,.64),(0.015,'D5',2.12,.55),(1,'A4',3.01,.58),(2.5,'E5',1.31,.5),(3,'F#5',2.2,.56),
 (4,'A5',1.48,.48),(5.52,'B5',1.42,.43),(6.02,'A5',1.81,.51),(7,'F#5',1.76,.49),
 (8,'D5',2.13,.56),(9.48,'B4',.94,.32),(10.,'C#5',2.17,.45),(11.,'E5',1.2,.41),
 (12.,'B4',2.79,.44),(13.,'A4',2.6,.4),(14.51,'F#4',1.54,.33),(15.04,'D4',1.23,.24),
 (16.,'E4',2.28,.39),(17.01,'A4',1.85,.36),(18.,'C#5',1.15,.31),(18.5,'E5',1.1,.28)])
cue(56.26,'D3 F#3 A3 D4 A4 D5',3.08,.283,spacing=.06)
play('hp',57.013,'D6',2.26,.143)
for t,k,d,a in [(1.28,'A4',3.36,.021),(7.64,'E5',2.8,.033),(11.27,'A5',3.,.044),(16.08,'E5',3.65,.057),(21.52,'D5',4.,.054),(27.,'A4',3.1,.066),(30.,'B4',2.6,.057),(35.04,'F#5',3.71,.072),(39.,'A4',5.6,.094),(44.,'D5',3.78,.064),(50.08,'D5',3.24,.054),(55.3,'A4',3.1,.048)]:
    play('bow',t,k,d,a,attack=1.2,release=1.)
for t,vol in [(9,.19),(16.5,.13),(24,.22),(30,.145),(36,.33),(39,.27),(42,.61),(45,.34),(49.5,.265),(56.25,.12)]:
    f='bd_mf1' if vol>=.3 else 'bd_pp1'
    x,r=sf.read('../assets/orchestra/'+f+'.wav',dtype='float32')
    x=filter_audio(mono2st(x),158)
    x=x[:frames(3.38)]
    place('drum',t-.024,x/level(x)*vol*ramp(len(x),len(x)*.4,np.arange(len(x)))[:,None])
# Reverse harp tails and a bowed cymbal follow the silver strand, focus pull, and sunrise.
for t,d,k,level0 in [(3.76,1.62,'A4',.067),(9.,2.27,'D4',.111),(16.5,2.2,'A4',.124),(23.57,2.07,'D4',.11),(30.,2.38,'E4',.119),(36.,1.45,'B4',.131),(42.,2.8,'A4',.157),(49.5,2.1,'E5',.114)]:
    x=sample('hp',note(k))[:frames(d)][::-1]
    a=np.arange(len(x),dtype='f4')/len(x)
    y=x*(ramp(0,.88,a)*ramp(1.,.95,a))[:,None]
    place('air',t-d,y/level(y)*level0,.29)
for t,d,a in [(23.68,2.7,.027),(41.96,3.74,.077),(49.46,2.3,.038)]:
    x,r=sf.read('../assets/orchestra/cym_mp1.wav',dtype='float32')
    x=filter_audio(mono2st(x)[:frames(d)],4900)
    z=np.arange(len(x),dtype='f4')/len(x)
    y=x*(ramp(0,.94,z)*ramp(1.,.91,z))[:,None]
    place('air',t-d,y/level(y)*a)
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
keys,strings,air,drum=buses.values()
blend=keys+strings+air+drum
blend+=hall(keys*.51+strings*.43+air*.76+drum*.135,3.5,.021)
blend+=hall(keys*.18+strings*.145+air*.48,5.8,.066)
blend=filter_audio(blend,30,'high')
t=np.arange(len(blend))/sr
ride=np.interp(t,[0,8.5,11,21,28,29.98,34,38.7,42,46.9,50.3,55,59],[1.3,1.35,1.19,1.21,1.08,1.16,1.12,.95,.97,1.,1.03,1.21,1.17])
blend*= (ramp(0,.08,t)*ramp(59.985,57.55,t)*ride)[:,None]
blend*=.149/np.sqrt(np.mean(blend**2))
blend=.89*np.tanh(blend/.89)
sf.write('assets/score.wav',blend,sr,subtype='PCM_24')
Path('proofs/score-events.json').write_text(json.dumps(sorted(events),indent=1))
print('events:',len(events),'peak',round(20*np.log10(np.max(abs(blend))),2),'rms',round(20*np.log10(np.mean(blend**2))*.5,2),'dB')
print('3-second RMS dB:', np.round(10*np.log10(np.mean(blend.reshape(20,-1)**2,axis=1)),1))
