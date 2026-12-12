"""Type and ink plates for the contact printer."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import cv2,math
a=Path('assets')
mono='C:/Windows/Fonts/consolab.ttf'
cond='C:/Windows/Fonts/impact.ttf'
hand=str(a/'Caveat[wght].ttf')
def font(name,size,weight=640):
    ft=ImageFont.truetype(name,size)
    if name==hand:ft.set_variation_by_axes([weight])
    return ft
def label(draw,x,y,caption,f,col=255,anchor='mm',track=0):
    if not track:
        draw.text((x,y),caption,font=f,fill=col,anchor=anchor)
    else:
        if anchor[0]=='m':x-=(f.getlength(caption)+(len(caption)-1)*track)/2
        for ch in caption:
            draw.text((x,y),ch,font=f,fill=col,anchor='lm')
            x+=f.getlength(ch)+track
def path(d,P,w=8,fill=255):
    d.line(P,width=w,fill=fill,joint='curve')
def poly(d,P,fill=255):
    d.polygon(P,fill=fill)
def scrib(d,P,w=8,c=255):
    z=np.array(P)
    for k in range(3):
        xx=np.stack((z[:-1]*.75+z[1:]*.25,z[:-1]*.25+z[1:]*.75),axis=1).reshape(-1,2)
        z=np.r_[[z[0]],xx,[z[-1]]]
    pts=list(zip(z[:,0].astype(int),z[:,1].astype(int)))
    for i in range(1,len(pts)):
        x=i/len(pts)
        path(d,pts[i-1:i+1],max(1,int(w*(.63+.41*math.sin(3.14*x)+.13*math.sin(14*x)))),c)
def rotated_text(im,xy,txt,ft,angle,ink=255,anchor='lm'):
    lay=Image.new('L',im.size)
    d=ImageDraw.Draw(lay);label(d,*xy,txt,ft,ink,anchor=anchor)
    lay=lay.rotate(angle,Image.Resampling.BICUBIC,center=xy)
    im.paste(lay,(0,0),lay)
def finish(im,file):
    im.save(a/file)
def edge():
    img=Image.new('L',(2048,128));d=ImageDraw.Draw(img)
    label(d,33,66,'+  OPENAI   11   •   REVERSAL   5211',font(mono,48),anchor='lm',track=4)
    rng=np.random.default_rng(77)
    for i in range(75):
        w=rng.choice([3,4,5,8])
        if rng.random()>.32:d.rectangle((1300+9*i,41,1300+9*i+w,84),fill=255)
    poly(d,[(2011,41),(2011,86),(2041,63)])
    finish(img,'edge.png')
    img=Image.new('L',(1600,160));d=ImageDraw.Draw(img)
    for i in range(10):label(d,(i+.5)*160,82,str(i),font(mono,148))
    finish(img,'numbers.png')
def pen():
    im=Image.new('L',(2048,1024));d=ImageDraw.Draw(im)
    rotated_text(im,(1265,257),'again?',font(hand,258,710),9)
    scrib(d,[(1332,402),(1538,350),(1835,314),(1912,328),(1712,358),(1542,396)],12)
    scrib(d,[(1539,411),(1591,435),(1661,488),(1652,574),(1583,630)],12)
    scrib(d,[(1592,559),(1574,655),(1655,617)],13)
    finish(im,'again.png')
    im=Image.new('L',(2048,1024))
    d=ImageDraw.Draw(im)
    label(d,1000,479,'2',font(cond,928))
    label(d,312,488,'TAKE',font(mono,98),track=12)
    label(d,1732,488,'TAKE',font(mono,98),track=12)
    label(d,1024,970,'A   F L O W E R   F O R   O P E N A I',font(mono,33))
    finish(im,'leader.png')
def letter():
    im=Image.new('L',(2048,1600))
    d=ImageDraw.Draw(im)
    rotated_text(im,(130,316),'Dear OpenAI,',font(hand,207,640),3)
    rotated_text(im,(135,669),'Thanks for all the',font(hand,198,610),2)
    rotated_text(im,(236,900),'second tries.',font(hand,215,620),4)
    rotated_text(im,(460,1280),'Happy 11th!',font(hand,236,720),3)
    finish(im,'letter.png')
    im=Image.new('L',(2048,1600));d=ImageDraw.Draw(im)
    scrib(d,[(556,1423),(683,1387),(1269,1330),(1580,1336),(1661,1358),(1527,1338),(1213,1373),(953,1407)],10)
    scrib(d,[(1663,1123),(1631,1092),(1592,1097),(1588,1143),(1657,1217),(1695,1114),(1672,1091),(1621,1160)],9)
    finish(im,'underline.png')
    im=Image.new('L',(2048,1600));d=ImageDraw.Draw(im)
    x,y=1660,289
    for R,w in [(215,8),(200,3),(117,4)]:
        d.ellipse((x-R,y-R,x+R,y+R),outline=255,width=w)
    for text,R,center,direction in [('OPENAI',161,-90,1),('2015 • 2026',161,90,-1)]:
        for j,ch in enumerate(text):
            ang=center+(j-(len(text)-1)/2)*direction*(19 if center<0 else 14)
            pos=(x+R*math.cos(math.radians(ang)),y+R*math.sin(math.radians(ang)))
            rotated_text(im,pos,ch,font(mono,63 if center<0 else 48),-ang+center,anchor='mm')
    label(d,x,y-3,'11',font(cond,177))
    for j in [-1,1]:d.ellipse((x+158*j-11,y-11,x+158*j+11,y+11),fill=255)
    for k in range(4):
        path(d,[(int(x+200+i),int(y+39*(k-1.5)+14*math.sin(i*.029))) for i in range(180)],5)
    im=im.rotate(-12,Image.Resampling.BICUBIC,center=(x,y))
    finish(im,'seal.png')
    im=Image.new('L',(1200,900));d=ImageDraw.Draw(im)
    label(d,600,405,'11',font(cond,755))
    finish(im,'eleven.png')
def guide():
    im=Image.new('L',(2560,1440));d=ImageDraw.Draw(im)
    for y in (66,1376):
        for i in range(137):
            x=57+i*18
            h=[21,9,9,9,11][i%5]
            path(d,[(x,y),(x,y+(-h if y==66 else h))],2)
        path(d,[(52,y),(2500,y)],2)
    label(d,141,135,'TAKE 01',font(mono,43),anchor='lm',track=5)
    label(d,2100,1311,'1,440 FRAMES',font(mono,32),anchor='lm',track=4)
    finish(im,'guide.png')
if __name__=='__main__':
    edge();pen();letter();guide()
