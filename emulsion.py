"""Print the archive onto the 3D film. Each optical frame has its own exposure and direction."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np
import json
from functools import lru_cache
from silhouette import source
from math import atan2,degrees,cos,sin,pi
from collections import defaultdict
P=Path
A=P('assets')
F=A
W,H=640,384
colors=['#ffe139','#45e4d3','#55a7ff','#ff646b','#76ee94']
paper='#fff5d9'; coal='#111518';green='#0a9f79'
@lru_cache(None)
def font(name,k,weight):
    p={'i':'InstrumentSerif-Italic.ttf','s':'InstrumentSerif-Regular.ttf','d':'DMSans[opsz,wght].ttf'}
    f=ImageFont.truetype(str(F/p[name]),k)
    if name=='d':f.set_variation_by_axes([40,weight])
    return f
def label(im,txt,at,size,ink='#ffffff',typ='d',weight=610,maxw=0):
    d=ImageDraw.Draw(im)
    f=font(typ,int(size),weight)
    if not maxw:maxw=im.width*.90
    a,b,c,e=d.textbbox((0,0),txt,font=f)
    if c-a>maxw:
        f=font(typ,int(size*maxw/(c-a)),weight)
        a,b,c,e=d.textbbox((0,0),txt,font=f)
    d.text((int(at[0]-(a+c)/2),int(at[1]-(b+e)/2)),txt,ink,font=f)
def flat(c,portrait=False):
    return Image.new('RGB',(H,W) if portrait else (W,H),c)
def art(key,portrait=False,anchor=(.5,.5),zoom=1.,box=None):
    im=Image.open('files/'+key+'.jpg').convert('RGB')
    if box is not None:im=im.crop(tuple(round(q*r) for q,r in zip(box,im.size*2)))
    return ImageOps.fit(im,(H,W) if portrait else (W,H),method=Image.Resampling.LANCZOS,centering=anchor,bleed=.5*(1.-1./zoom))
M=Image.fromarray(source(4))
M=M.crop(M.getbbox())
def knot(im,x,y,h,color='#ffffff'):
    m=M.resize((round(h*M.width/M.height),h),Image.Resampling.LANCZOS)
    im.paste(color,(x-m.width//2,y-m.height//2,x-m.width//2+m.width,y-m.height//2+m.height),m)
def word(im,x,y,w):
    typ=Image.open('files/h0.jpg').convert('L')
    typ=ImageOps.invert(typ)
    typ=typ.crop((round(850*.27),round(478*.38),round(850*.73),round(478*.61)))
    b=typ.point(lambda p:255 if p>60 else 0).getbbox()
    typ=typ.crop(b)
    m=typ.resize((w,round(typ.height*w/typ.width)),Image.Resampling.LANCZOS)
    im.paste(coal,(x-m.width//2,y-m.height//2,x-m.width//2+m.width,y-m.height//2+m.height),m)
def register():
    cards={}
    def add(key,im):
        if im.width==H and im.height==W: im=im.transpose(Image.Transpose.ROTATE_90)
        assert im.size==(W,H),key
        assert key not in cards
        cards[key]=im
    for name in ['s2','s4','s7','s8','s12','s20','s22','s31','s6','s28','r0','r2','l1','l5','l3','a1','a3','a9','a10','a11','a12','a13','a5','e11','e16','e27','e37','f16','f23','f24','f29','f33','f38','f40','f42','f5','f3','f2','p0','i0','x0','x1','k0','w0','b0','c0','g0','o1','m0','f1','f4','a2']:
        add(name,art(name,anchor={'s7':(.45,.4),'a9':(.5,.4),'a1':(.5,.4),'a12':(.5,.61),'f38':(.5,.13),'a5':(.5,.7)}.get(name,(.5,.5))))
    for name in ['a12','a11','a1','f38','o1','s31','s12','g0','e28','r0','a9','s28','s2','f5']:
        add('v'+name,art(name,True,anchor={'a12':(.39,.5),'s31':(.63,.5),'r0':(.263,.5),'s2':(.42,.5),'s12':(.4,.5)}.get(name,(.5,.5))))
    # Early DALL-E chair, full silhouette with the original white page around it.
    ch=Image.open('files/e28.jpg')
    im=flat('white')
    im.paste(ch.resize((H,H),Image.Resampling.LANCZOS),((W-H)//2,0))
    add('chair',im)
    im=flat('#f7f2e4')
    word(im,320,192,501)
    add('word',im)
    im=flat('#fffaf2')
    label(im,'Introducing',(320,73),77,coal,'s')
    word(im,320,193,451)
    label(im,'DECEMBER   11,   2015',(320,316),30,coal,'d',680)
    add('intro',im)
    im=flat(coal);knot(im,320,192,289);add('night',im)
    im=flat(green);knot(im,320,192,274);add('jade',im)
    im=flat(paper);knot(im,320,192,279,'#111216');add('ink',im)
    im=flat('#0a1014');label(im,'2015',(320,192),270,paper,'s');add('year',im)
    im=flat(green);knot(im,320,116,154)
    label(im,'ChatGPT',(320,274),134,'white','d',645)
    add('chat',im)
    im=flat('#079a76',True);knot(im,192,244,239)
    label(im,'ChatGPT',(192,460),97,'white','d',660)
    add('vchat',im)
    im=flat('#0f1014')
    label(im,'DALL·E',(320,155),178,'white','d',620)
    for j,c in enumerate(colors):ImageDraw.Draw(im).rectangle((85+94*j,269,179+94*j,307),fill=c)
    add('dalle',im)
    im=flat('#faf8f1',True)
    for j,c in enumerate(colors):ImageDraw.Draw(im).rectangle((36+62*j,197,98+62*j,261),fill=c)
    label(im,'DALL·E',(192,367),127,coal,'d',620);add('vdalle',im)
    im=flat('#151515'); label(im,'Sora',(320,195),217,'white','d',525)
    add('sora',im)
    im=flat('#1b2135');label(im,'Whisper',(320,190),150,'#b3fd85','d',580)
    add('whisper',im)
    im=flat('#252b2f');label(im,'GPT-2',(320,193),183,'#f6d6ac','d',570);add('two',im)
    im=flat('#080d35');label(im,'GPT-3',(320,193),183,'#ffe2ca','d',520);add('three',im)
    im=flat('#f8f4e7');label(im,'GPT-4o',(320,193),151,coal,'d',620);add('four',im)
    im=art('o0',zoom=1.1);add('omni',im)
    im=flat('#ffe693');label(im,'o1',(320,177),254,coal,'d',580);add('o1mark',im)
    im=art('v0',zoom=1.65);add('five',im)
    im=art('d0',zoom=1.95);add('codexapp',im)
    im=flat('#1225ab');label(im,'Codex',(320,195),169,'#f7f6fb','d',575);add('codex',im)
    im=art('d0',True,anchor=(.5,.5))
    ImageDraw.Draw(im).rectangle((0,436,H,640),fill='#221b89')
    label(im,'Codex',(192,531),111,'white','d',600)
    add('vcode',im)
    im=flat('#15181b');label(im,'OpenAI',(320,188),161,'#fffef8','d',623);add('name',im)
    im=flat('#f9f8f1')
    for j,val in enumerate([.32,.74,1.,.61,.37]):
        x=320+68*(j-2);h=val*145
        ImageDraw.Draw(im).rounded_rectangle((x-25,192-h,x+25,192+h),radius=25,fill=coal)
    add('voice',im)
    im=flat('#111318');label(im,'GPT-5',(320,191),183,'#f4e8da','d',555);add('gpt5',im)
    return cards
def imposition(cards):
    # Coordinate u is measured in sprocket pitches. The portrait inserts have a quarter-turn in the gate.
    names=list(cards)
    gallery='s8 s12 s20 s31 s6 s4 s2 s28 r0 r2 l1 a1 a9 a12 a13 a5 e16 e37 f16 f24 f29 f33 f38 f40 f42 f5 f3 i0 w0 c0 g0 o1 m0 chair'.split()
    heads={3:0,4:8,5:13,6:24}
    rng=np.random.default_rng(11)
    nav={(r,i):str(rng.choice(gallery)) for i in range(-32,32) for r in range(35)}
    def strip(shot,r,start,order):
        row=heads[shot]+ord(r)-65
        for i,n in enumerate(order.split(),start):
            nav[row,i]=n
            assert n in names,n
    strip(3,'A',-5,'b0 two p0 three a13 a9 dalle')
    strip(3,'B',-5,'w0 whisper f38 f4 f5 f16 k0 o1')
    strip(3,'C',-5,'e16 e11 chair a5 dalle a12 s8 s2')
    strip(3,'D',-6,'l3 l1 i0 year intro r0 jade s2 s4 x1')
    strip(3,'E',-6,'r2 l1 s12 c0 chat s31 codexapp vcode f16')
    strip(3,'F',-7,'x1 p0 f5 s4 word s8 f38 a9 f2')
    strip(3,'G',-6,'s28 s6 o1 four voice s4 chat')
    strip(3,'H',-5,'f3 a1 e16 o1mark x0')
    strip(4,'A',-8,'e27 f33 a1 f23 k0 c0 night s12 s28 s7 vs2 f38 f3 o1mark s4 four codexapp f16')
    strip(4,'B',-8,'f38 s4 f5 f24 a9 dalle f16 va12 vchat s6 s20 r2 r0 l1 f42 k0 i0')
    strip(4,'C',-8,'s28 f2 c0 chat s31 a12 word s2 w0 s6 s8 sora m0 f40 f38 o1')
    strip(4,'D',-8,'s20 f5 a1 l1 r0 e37 s2 s4 g0 codexapp x1 k0 f24 jade f1 e16 f4')
    strip(4,'E',-8,'f5 f38 f3 o1 w0 a13 s31 dalle chair r0 word s4 f16 a1 night s2 s22')
    strip(5,'A',0,'a1 f5 s6 va9 s4 f42 codex night')
    strip(5,'B',0,'f38 s12 o1mark s20 a9 voice f5 a2')
    strip(5,'C',0,'a5 f3 name r2 l1 i0 r0 w0')
    strip(5,'D',0,'l1 x1 s20 five codexapp a12 dalle f40')
    strip(5,'E',0,'f38 r2 x0 a5 f3 o1 va1 m0')
    strip(5,'F',0,'e11 c0 s28 vf38 sora s20 e27 f40')
    strip(5,'G',0,'i0 f16 s12 r0 chair f1 f24 o1')
    strip(5,'H',0,'b0 o1 s8 chat f5 k0 c0 r2')
    strip(5,'I',0,'e27 f2 vcode a12 word s6 codexapp o1')
    strip(5,'J',0,'s22 s20 jade s2 s31 f16 f42 f40')
    strip(5,'K',0,'a1 f40 s7 vdalle a1 f33 i0 l5')
    strip(6,'A',0,'i0 night s2 five gpt5 f16 a1 f38 word')
    strip(6,'B',0,'l5 vr0 l1 r0 r2 f16 s4 f38 e16')
    strip(6,'C',0,'r2 k0 g0 s4 e16 s8 a9 f38 o1')
    strip(6,'D',0,'e11 chair dalle a5 e16 f16 f3 a1 s31')
    strip(6,'E',0,'f24 a9 f1 f33 f4 e37 s28 f3 i0')
    strip(6,'F',0,'w0 whisper s31 s12 f40 o1 f2 s2 r0')
    strip(6,'G',0,'s22 f38 f3 f24 s31 a9 k0 s20 f5')
    strip(6,'H',0,'s6 s2 s20 sora s4 s8 s12 s31 o1')
    strip(6,'I',0,'b0 word i0 voice s6 s31 vdalle va12 f24 va1')
    strip(6,'J',0,'c0 chat s28 r0 jade va1 vr0 vchat c0 a13')
    strip(6,'K',0,'g0 codexapp a1 vf38 s7 vcode vs2 s4 f3')
    # Give each physical still a fixed orientation chosen from its area-weighted projection.
    uv=defaultdict(lambda:0j)
    for t,samples in json.loads((P('proofs/visibility.json') if P('proofs/visibility.json').is_file() else P('stock/visibility.json')).read_text()):
        shot=3 if t<16 else 4 if t<23.5 else 5 if t<26 else 6
        for r,j,a,rot,x,y in samples:
            addr=(heads[shot]+r,j)
            theta=rot*(pi/180)
            uv[addr]+=(cos(theta)+sin(theta)*1j)*(a**1.3)*(32 if 38<t<40 else 1)
    lookup=np.zeros((35,64,3),np.uint8)
    def year(n):
        if n in ['codexapp','vcode']:return 2026
        if n in ['x0','x1','five','codex','gpt5']:return 2025
        if n.startswith('s') or n in ['vs2','m0','o1mark','four','omni','o1','voice']:return 2024
        if n.startswith('f') or n in ['k0','g0','vf38','vf5']:return 2023
        if n.startswith('l'):return 2018
        if n in ['vr0','r0','r2','b0','two']:return 2019
        if n in ['p0','three']:return 2020
        if n in ['chair','ve28','e11','e16','e27','e37']:return 2021
        if n in ['intro','year','i0','word','name']:return 2015
        return 2022
    for (r,j),name in nav.items():
        theta=uv[r,j]
        if name=='s7':theta*=-1j
        elif name.startswith('v') and name!='voice':theta*=1j
        turn=int(theta.real<0)
        lookup[r,j+32]=names.index(name),turn,year(name)-2000
    Image.fromarray(lookup).save(A/'gate.png')
    P('proofs/positions.json').write_text(json.dumps({'frames':names,'reels':[[nav[k,i] for i in range(-10,16)] for k in range(35)]},indent=2))
if __name__=='__main__':
    cards=register()
    print(len(cards))
    plate=Image.new('RGB',(W*10,H*10))
    for i,(k,im) in enumerate(cards.items()):plate.paste(im,(W*(i%10),H*(i//10)))
    assert len(cards)<=100
    plate.resize((1450,870),Image.Resampling.LANCZOS).save('proofs/assets.jpg',quality=94)
    plate.save(A/'archive.jpg',quality=97,subsampling=0)
    imposition(cards)
    (A/'archive.enabled').write_text('Archive Cut\n',encoding='utf8')
