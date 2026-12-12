"""Compare the projected ribbon model to the first black Blossom on OpenAI's public spacing diagram."""
from pathlib import Path
import numpy as np, cv2,re
def topology():
    svg=Path('proofs/reference.svg').read_text(encoding='utf-8')
    code=re.findall(r'<path d="([^"]+)" fill="black"',svg)[0]
    rings=[]
    for group in code.split('M')[1:]:
        start=None;ring=[]
        for letter,coords in re.findall('([MCLHVZ])([^MCLHVZ]*)','M'+group):
            a=np.array([float(j) for j in coords.split()])
            if letter=='M':ring.append(a);start=a
            elif letter=='L':ring.append(a)
            elif letter=='V':ring.append(np.array([ring[-1][0],a[0]]))
            elif letter=='H':ring.append(np.array([a[0],ring[-1][1]]))
            elif letter=='C':
                t=np.linspace(.0,1.,71)[1:,None]
                p=ring[-1]*(1-t)**3+a[:2]*3*t*(1-t)**2+a[2:4]*3*t**2*(1-t)+a[4:6]*t**3
                ring.extend(list(p))
            elif letter=='Z':ring.append(start)
        rings.append((np.array(ring)-[280.292,359.448])*[1,-1])
    return rings
def paint(rings,scale=3):
    center=scale*150
    fields=np.zeros((center*2,center*2),np.uint8)
    for shape in rings:cv2.fillPoly(fields,[np.rint(center+shape*[scale,-scale]).astype(np.int32)],255)
    return fields
def source(scale=3):
    center=scale*150
    layers=[np.rint(center+shape*[scale,-scale]).astype(np.int32) for shape in topology()]
    return cv2.fillPoly(np.zeros((center*2,center*2),np.uint8),layers,255)
if __name__=='__main__':
    scale=3
    cn=scale*150
    im=255-cv2.cvtColor(source(scale),cv2.COLOR_GRAY2BGR)
    for j in range(-140,141,10):
        col=(83,97,195) if j==0 else (179,148,118)
        cv2.line(im,(cn+j*scale,0),(cn+j*scale,cn*2),col,1)
        cv2.line(im,(0,cn-j*scale),(cn*2,cn-j*scale),col,1)
        cv2.putText(im,str(j),(cn+j*scale-10,cn-3),cv2.FONT_HERSHEY_SIMPLEX,.36,(62,134,239),1,cv2.LINE_AA)
        cv2.putText(im,str(j),(cn+1,cn-j*scale-1),cv2.FONT_HERSHEY_SIMPLEX,.36,(62,134,239),1,cv2.LINE_AA)
    cv2.imwrite("proofs/target.png",im)
