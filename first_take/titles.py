"""The text layers are typeset as alpha plates, one channel per line."""
from pathlib import Path
import moderngl as gl
from PIL import Image, ImageFont, ImageDraw
import numpy as np
ROMAN='../assets/InstrumentSerif-Regular.ttf'
ITALIC='../assets/InstrumentSerif-Italic.ttf'
SANS='../assets/DMSans[opsz,wght].ttf'
# (start, end, line layouts). At 1920, baselines, point sizes, tracking in px.
cards=[
 (.76,8.47,[
 ('“We believe AI should be an extension',ROMAN,78,.1,960,252,'center'),
 ('of individual human wills …”',ITALIC,83,.0,960,342,'center'),
 ('INTRODUCING OPENAI    ·    DECEMBER 11, 2015',SANS,36,3.0,960,418,'center')]),
 (10.01,15.98,[
 ('Then we could talk.',ROMAN,95,.1,960,218,'center'),
 ('CHATGPT    ·    NOVEMBER 30, 2022',SANS,36,3.1,960,292,'center')]),
 (18.65,24.03,[
 ('Today I asked you',ROMAN,86,.0,226,451,'left'),
 ('to help me make a gift.',ITALIC,87,0,226,552,'left'),
 ('DECEMBER 11, 2026',SANS,36,3.1,231,642,'left')]),
 (30.37,35.75,[
 ('One petal',ROMAN,112,0,248,469,'left'),
 ('for each year.',ITALIC,111,.0,248,593,'left')]),
 (52.53,62.,[
 ('Happy 11th birthday,',ROMAN,83,0,202,432,'left'),
 ('OpenAI.',ROMAN,143,-1.9,199,579,'left'),
 ('Made with you, for you.',ITALIC,54,.5,206,680,'left')])]
class Letters:
    def __init__(self,c,w,h):
        self.c=c;self.w=w;self.h=h
        self.blank=c.texture((2,2),3,bytes(12));self.plates={}
        self.mask=None
    def prepare(self,idx):
        w,h=self.w,self.h
        ss=4 if w<=1920 else 2
        scale=w/1920*ss
        art=np.zeros((h,w,3),'u1')
        for channel,(label,fn,sz,tracking,x,y,align) in enumerate(cards[idx][2]):
            font=ImageFont.truetype(fn,round(sz*scale))
            if fn==SANS:font.set_variation_by_axes([22,545])
            mark=Image.new('L',(ss*w,int((sz*1.65+12)*scale)))
            draw=ImageDraw.Draw(mark)
            baseline=round((sz*1.15+4)*scale)
            top=round(y*scale-baseline)
            lengths=[font.getlength(letter)+tracking*scale for letter in label]
            for i in range(len(label)-1):
                pair=label[i:i+2]
                kern=font.getlength(pair)-font.getlength(pair[0])-font.getlength(pair[1])
                lengths[i]+=kern
            u=x*scale
            if align=='center':u-=(sum(lengths)-tracking*scale)/2
            for letter,advance in zip(label,lengths):
                draw.text((round(u),baseline),letter,font=font,fill=255,anchor='ls')
                u+=advance
            sub=np.asarray(mark.resize((w,round(mark.height/ss)),Image.Resampling.LANCZOS))
            art[round(top/ss):round(top/ss)+sub.shape[0],:,channel]=sub
        tex=self.c.texture((w,h),3,np.ascontiguousarray(art[::-1]),alignment=1)
        tex.repeat_x=tex.repeat_y=False
        tex.build_mipmaps(max_level=5)
        return tex
    def choose(self,t):
        for i,(start,end,_) in enumerate(cards):
            if start<=t<end:
                if self.mask!=i:
                    for tex in self.plates.values():tex.release()
                    self.plates={i:self.prepare(i)}
                    self.mask=i
                return self.plates[i], (t-start,end-t),i
        return self.blank,(0.,0.),-1
