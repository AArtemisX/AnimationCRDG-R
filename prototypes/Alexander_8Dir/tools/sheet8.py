import sys
from PIL import Image, ImageDraw
from common import ROOT, DIRS
kind=sys.argv[1]; step=int(sys.argv[2]); out=sys.argv[3]
n=20 if kind=='walk' else 48
fr=list(range(0,n,step)); cw,ch=150,280
o=Image.new('RGBA',(cw*len(fr),ch*8),(70,80,105,255)); dr=ImageDraw.Draw(o)
for r,d in enumerate(DIRS):
    for c,f in enumerate(fr):
        im=Image.open(f'{ROOT}export/{kind}_{d}/{kind}_{d}_{f:04d}.png').crop((232,60,792,1000)).resize((cw,int(cw*940/560)))
        o.alpha_composite(im,(c*cw,r*ch))
    dr.line([(0,r*ch+int(cw*900/560)),(o.width,r*ch+int(cw*900/560))],fill=(255,90,90))
    dr.text((3,r*ch+2),d,fill=(255,230,120))
o.save(out)
