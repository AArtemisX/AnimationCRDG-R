"""Milo left view head matched to the right view (2026-11-26).

  .venv/bin/python match_side_head.py [--dry out.png]

Why: the left parts sheet drew the hair taller and wider than the right sheet, so with the same overall head height
(normalize_heads) the left face read small and the head swollen at the back - only in this view. The right view is
the one that looks right, and the two side views are mirror views of the same head, so the left view takes its
proportions from it (nothing is mirrored or drawn - only scale and position of the left pieces change):
  1. hair pieces (hair_front, hair_back + children) scaled about the head_base centre so hair height and width per
     head_base height match the right view (geometric mean of the two ratios)
  2. hair moved so its top above head_base and its front/back offset match the right view (mirrored direction)
  3. the whole head group scaled about its bottom centre so head_base height / body height = the right view
  4. (user choices 2026-11-26: x0.85 from previews/left_hair_variants_2026-11-26.png, then x0.94 more = variant B of
     previews/left_variants2_2026-11-26.png) hair pieces then x0.80 (0.85 x 0.94) about the
     head_base bottom centre, so the hair comes down and in towards the face: --extra-hair 0.799
Run calib8 afterwards.
"""
import os,sys,json,numpy as np
from PIL import Image, ImageOps
ROOT='/Users/tanapolauyporn/Documents/Ai-District/prototypes/sprite-characters/characters/milo/'
os.environ['SPRITE_CHAR_ROOT']=ROOT
sys.path.insert(0,'/Users/tanapolauyporn/Documents/Ai-District/prototypes/Alexander_8Dir/tools')
from rig8 import Rig
DRY='--dry' in sys.argv; PAD=300
def subtree(P,root):
    out={root};g=True
    while g:
        g=False
        for n,p in P.items():
            if n not in out and p.get('parent') in out: out.add(n);g=True
    return out
def boxes(d,j):
    P=j['parts'];r=Rig(d,j);ref=j['norm']['ref_size'];size=(ref[0]+2*PAD,ref[1]+2*PAD)
    a=lambda ns:np.asarray(r.render({n:{'opacity':0} for n in r.parts if n not in ns},size=size,k=1,ox=PAD,oy=PAD).getchannel('A'))>128
    def bb(m): ys,xs=np.where(m);return np.array([xs.min()-PAD,ys.min()-PAD,xs.max()-PAD,ys.max()-PAD],float)
    return bb(a({'head_base'})),bb(a(subtree(P,'hair_front')|subtree(P,'hair_back'))),bb(a(set(r.parts))),bb(a(subtree(P,'head_base')))
def move(P,names,k,ax,ay,dx=0,dy=0):
    for n in names:
        p=P[n];p['x']=round(ax+(p['x']-ax)*k+dx,2);p['y']=round(ay+(p['y']-ay)*k+dy,2);p['s']=round(p['s']*k,4)
R=json.load(open(ROOT+'rigs/right.json'));b,h,A,_=boxes('right',R);H=b[3]-b[1]
tgt=dict(hh=(h[3]-h[1])/H,hw=(h[2]-h[0])/H,top=(b[1]-h[1])/H,cx=-(((h[0]+h[2])/2-(b[0]+b[2])/2)/H),hb=H/(A[3]-A[1]))
j=json.load(open(ROOT+'rigs/left.json'));P=j['parts'];hair=subtree(P,'hair_front')|subtree(P,'hair_back')
b,h,A,_=boxes('left',j);H=b[3]-b[1]
k=float(np.sqrt((tgt['hh']/((h[3]-h[1])/H))*(tgt['hw']/((h[2]-h[0])/H))))
move(P,hair,k,(b[0]+b[2])/2,(b[1]+b[3])/2)
b,h,A,_=boxes('left',j);H=b[3]-b[1]
dy=(b[1]-tgt['top']*H)-h[1]; dx=((b[0]+b[2])/2+tgt['cx']*H)-(h[0]+h[2])/2
move(P,hair,1,0,0,dx,dy)
for _ in range(3):
    b,h,A,g=boxes('left',j);H=b[3]-b[1];T=A[3]-A[1];r0=H/T
    if abs(r0-tgt['hb'])<0.002: break
    f=tgt['hb']/r0; gh=g[3]-g[1]; kk=f*(T-gh)/(T-f*gh)
    move(P,subtree(P,'head_base'),kk,(g[0]+g[2])/2,g[3])
b,h,A,_=boxes('left',j);H=b[3]-b[1]
EX=float(sys.argv[sys.argv.index('--extra-hair')+1]) if '--extra-hair' in sys.argv else None
if EX:
    b,h,A,_=boxes('left',j); move(P,hair,EX,(b[0]+b[2])/2,b[3])
    j.setdefault('fit',{})['left_hair_extra']=f'2026-11-26: hair x{EX} about the head_base bottom centre (user choice)'
print('hair scale %.3f move %.1f,%.1f'%(k,dx,dy))
print('target',{q:round(v,3) for q,v in tgt.items()})
print('left now',dict(hh=round((h[3]-h[1])/H,3),hw=round((h[2]-h[0])/H,3),top=round((b[1]-h[1])/H,3),cx=round(((h[0]+h[2])/2-(b[0]+b[2])/2)/H,3),hb=round(H/(A[3]-A[1]),3)))
j.setdefault('fit',{})['left_head_match']=f'2026-11-26: hair x{k:.3f} and placed like the right view (mirrored), head_base / body = right view'
if not DRY: json.dump(j,open(ROOT+'rigs/left.json','w'),indent=1)
else:
    l=Rig('left',j).render(bg=(68,80,110,255)); rr=ImageOps.mirror(Rig('right',R).render(bg=(68,80,110,255)))
    o=Image.new('RGB',(1000,1000));o.paste(rr.crop((262,40,762,1000)).resize((500,960)),(0,0));o.paste(l.crop((262,40,762,1000)).resize((500,960)),(500,0));o.save(sys.argv[-1])
