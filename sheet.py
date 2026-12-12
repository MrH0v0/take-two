from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys,math
def arrange(frames,w,name,columns=4):
    h=w*9//16
    dest=Image.new('RGB',(w*columns,(h+23)*math.ceil(len(frames)/columns)),(27,22,20))
    pen=ImageDraw.Draw(dest)
    font=ImageFont.load_default(size=15)
    for i,(t,pic) in enumerate(frames):
        x,y=i%columns*w,i//columns*(h+23)
        dest.paste(pic.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        pen.text((x+8,y+h+2),f'{float(t):05.2f}',font=font,fill='#efc98b')
    dest.save('proofs/'+name+'.jpg',quality=93)
if __name__=='__main__':
    tag=sys.argv[1]
    files=[f for f in Path('proofs').glob(tag+'*.jpg') if f.stem[len(tag):].replace('.','').isdigit()]
    files.sort(key=lambda f:float(f.stem[len(tag):]))
    arrange([(f.stem[len(tag):],Image.open(f)) for f in files],int(sys.argv[2]),tag+'-sheet')
