import sys
from PIL import Image, ImageDraw
from common import ROOT, DIRS
names=['reference_full','head_base','hair_front','hair_back','torso','arm_left','arm_right','leg_left','leg_right']
cw,ch=110,150
out=Image.new('RGBA',(cw*len(names),ch*len(DIRS)),(40,44,60,255))
dr=ImageDraw.Draw(out)
for r,d in enumerate(DIRS):
    for c,n in enumerate(names):
        im=Image.open(f'{ROOT}parts/{d}/{n}.png'); im.thumbnail((cw-6,ch-16))
        out.alpha_composite(im,(c*cw+3,r*ch+14))
        dr.text((c*cw+3,r*ch+1),f'{d[:11]} {n[:9]}' if c==0 else n[:12],fill=(255,220,120))
out.save(sys.argv[1])
