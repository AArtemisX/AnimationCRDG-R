import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
F=sys.argv[1]; OUT=sys.argv[2]
im=Image.open(F).convert('RGBA')
B=dict(fig=(34,64,496,1034), head=(525,84,889,358), hback=(840,373,1160,660), hfront=(494,383,841,652), glasses=(1171,491,1434,580))
crop={k:im.crop(v) for k,v in B.items()}
arr={k:np.asarray(v).astype(int) for k,v in crop.items()}
def holes(a, closing=0, th=40):
    fr=(a[...,:3].max(-1)<th)&(a[...,3]>200)
    if closing: fr=nd.binary_closing(fr,iterations=closing)
    h=nd.binary_fill_holes(fr)&~fr; lab,n=nd.label(h); out=[]
    for i in range(n):
        ar=(lab==i+1).sum()
        if ar>1500: c=nd.center_of_mass(lab==i+1); out.append((c[1],c[0],ar))
    return sorted(out)
def eyes(a):
    bl=(a[...,:3].max(-1)<45)&(a[...,3]>200); lab,n=nd.label(bl); out=[]
    for i,s in enumerate(nd.find_objects(lab)):
        h=s[0].stop-s[0].start; w=s[1].stop-s[1].start; ar=(lab[s]==i+1).sum()
        if ar>400 and 0.9<h/w<1.7 and ar>0.6*h*w: c=nd.center_of_mass(lab==i+1); out.append((c[1],c[0]))
    return sorted(out)
fig=arr['fig']; fH,fW=fig.shape[:2]
fe=[e for e in eyes(fig[:470]) if 150<e[1]<400]; ey=int(fe[0][1]); fl=[(x,y+ey-55,a) for x,y,a in holes(fig[ey-55:ey+55,60:420],1,75)]; fl=[(x+60,y,a) for x,y,a in fl]; gl=holes(arr["glasses"]); he=eyes(arr['head'])
print('fig lenses',[(round(x),round(y)) for x,y,_ in fl],' piece lenses',[(round(x),round(y)) for x,y,_ in gl])
print('fig eyes',[(round(x),round(y)) for x,y in fe],' head eyes',[(round(x),round(y)) for x,y in he])
sg=(fl[-1][0]-fl[0][0])/(gl[-1][0]-gl[0][0]); se=(fe[-1][0]-fe[0][0])/(he[-1][0]-he[0][0])
print('scale from lenses',round(sg,3),' from eyes',round(se,3))
s=(sg+se)/2
comp=Image.new('RGBA',(fW,fH),(0,0,0,0)); place={}
def scaled(k): p=crop[k]; sx=float(__import__('os').environ.get('SX','1')) if k=='hback' else 1; return p.resize((round(p.width*s*sx),round(p.height*s)),Image.LANCZOS)
gx=(fl[0][0]+fl[-1][0])/2-s*(gl[0][0]+gl[-1][0])/2; gy=(fl[0][1]+fl[-1][1])/2-s*(gl[0][1]+gl[-1][1])/2
hx=(fe[0][0]+fe[-1][0])/2-s*(he[0][0]+he[-1][0])/2; hy=(fe[0][1]+fe[-1][1])/2-s*(he[0][1]+he[-1][1])/2
fal=fig[...,3]>128
hairm=(fig[...,:3].max(-1)<110)&(fig[...,0]-fig[...,2]>8)&fal; hairm[470:]=False
pad=200; T=np.pad(hairm.astype(np.float32),pad)
def fit(k):
    m=(np.asarray(scaled(k))[...,3]>128).astype(np.float32)
    r=cv2.matchTemplate(T,m,cv2.TM_SQDIFF); _,_,loc,_=cv2.minMaxLoc(r); return loc[0]-pad, loc[1]-pad
place['hfront']=fit('hfront')
cols=np.where(hairm.any(0))[0]; hcx=(cols.min()+cols.max())/2; bw=scaled('hback').width
bm=(np.asarray(scaled('hback'))[...,3]>128)
best=None
for y in range(-60,120,2):
  for x in range(int(hcx-bw/2)-40,int(hcx-bw/2)+41,2):
    c=np.zeros((fH+400,fW+400),bool); c[y+200:y+200+bm.shape[0],x+200:x+200+bm.shape[1]]=bm; c=c[200:200+fH,200:200+fW]
    sc=(c&hairm).sum()-(c&~fal).sum()*2
    if best is None or sc>best[0]: best=(sc,x,y)
place['hback']=(best[1],best[2]); print('hair centre',hcx,'hair_back w',bw,'figure hair w',cols.max()-cols.min())
print('hair_front at',place['hfront'],' hair_back at',place['hback'],' head at',(round(hx),round(hy)))
def put(k,x,y):
    big=Image.new('RGBA',(fW+400,fH+400),(0,0,0,0)); big.alpha_composite(comp,(200,200)); big.alpha_composite(scaled(k),(round(x)+200,round(y)+200)); comp.paste(big.crop((200,200,200+fW,200+fH)),(0,0))
put('hback',*place['hback'])
for k,(x,y) in (('head',(hx,hy)),):
    comp.alpha_composite(scaled(k),(round(x),round(y)))
put('hfront',*place['hfront'])
comp.alpha_composite(scaled('glasses'),(round(gx),round(gy)))
cm=np.asarray(comp)[...,3]>128; R=slice(0,440)
print('head silhouette IoU',round((cm[R]&fal[R]).sum()/(cm[R]|fal[R]).sum(),3),' extra px',(cm[R]&~fal[R]).sum(),' missing px',(fal[R]&~cm[R]).sum())
ch=np.asarray(comp).astype(int); chair=(ch[...,:3].max(-1)<110)&(ch[...,0]-ch[...,2]>8)&cm
print('figure hair covered',round((chair[R]&hairm[R]).sum()/hairm[R].sum(),3),' composite hair outside figure hair',(chair[R]&~hairm[R]).sum())
# hair_front alone over the face: does it cover glasses?
print('glasses offset vs head (px): lens mid - eye mid', round(gx+s*(gl[0][0]+gl[-1][0])/2-(hx+s*(he[0][0]+he[-1][0])/2),1))
W=fW; Hh=470; o=Image.new('RGBA',(W*3+40,Hh),(235,235,235,255))
o.alpha_composite(crop['fig'].crop((0,0,W,Hh)),(0,0)); o.alpha_composite(comp.crop((0,0,W,Hh)),(W+20,0))
d=np.full((Hh,W,4),235,np.uint8); d[...,3]=255
d[(fal&cm)[:Hh]]=(150,150,150,255); d[(fal&~cm)[:Hh]]=(220,40,40,255); d[(cm&~fal)[:Hh]]=(40,90,220,255)
o.alpha_composite(Image.fromarray(d),(2*W+40,0)); o.convert('RGB').save(OUT)
