# 由去背圖產生「分層」貓公車 Lottie：身體 + 12 個可獨立擺動的部位（腳、尾巴、人物）
# 需要 Pillow + numpy。用法：python3 scripts/make-bus.py  → 產生 public/fx/bus.json、bus.lottie 與部位 PNG
import json,math,zipfile,os
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
SRC=Image.open('assets/catbus-cutout.png').convert('RGBA');K=600/SRC.width
W=600;H=round(SRC.height*K);BUS=SRC.resize((W,H),Image.LANCZOS);BUS.save('public/fx/bus.png',optimize=True)
CW,CH,FR=1000,240,270;BASE=230/W*100;Y0=CH-H*BASE/100/2-6
# name,cx,cy,rx,ry,pivotx,pivoty,rotDeg,bobPx,phaseFrames,flicker
PARTS=[('pawL',140,860,175,125,250,770,11,0,0,0),('pawF',520,940,150,135,570,810,11,0,9,0),('legR',880,900,140,120,850,790,9,0,4.5,0),
('tail',1060,800,125,130,975,770,8,0,7,0),('mei',175,365,130,135,175,470,4,5,2,0),('noface',215,175,125,120,250,270,5,3,5,0),
('kiki',520,110,110,115,520,225,3,5,8,0),('chihiro',705,195,100,100,705,275,3,5,11,0),('haku',870,150,150,110,720,210,5,0,3,0),
('calcifer',925,420,60,80,925,475,7,0,0,1),('howl',855,315,75,85,855,400,3,4,6,0),('sosuke',825,545,70,85,825,630,3,6,12,0),('jiji',395,140,55,60,395,200,6,0,1,0)]
def ease(u):return u*u*(3-2*u)
def kf(v,linear=True):
    o=[]
    for i,(t,s) in enumerate(v):
        d={'t':t,'s':s}
        if i<len(v)-1:d['i']={'x':[1] if linear else [0.63],'y':[1]};d['o']={'x':[0] if linear else [0.37],'y':[0]}
        o.append(d)
    return {'a':1,'k':o}
def wave(A,ph,f=lambda x:x):
    ts=[0]+[ph+4.5+9*k for k in range(-1,31) if 0<ph+4.5+9*k<FR]+[FR];ts=sorted(set(ts))
    return [(t,f(A*math.sin(2*math.pi*(t-ph)/18))) for t in ts]
P=[];S=[];R=[]
for t in range(0,FR+1,3):
    b=0;x=130;rot=0
    if t<120:u=t/120;x=130+740*ease(u);mv=math.sin(math.pi*u);b=abs(math.sin(math.pi*t/9))*14*min(1,mv*2);rot=-3*math.sin(math.pi*t/9)*mv;scx=-1
    elif t<135:v=(t-120)/15;x=870;scx=-math.cos(math.pi*v)
    elif t<255:u=(t-135)/120;x=870-740*ease(u);mv=math.sin(math.pi*u);b=abs(math.sin(math.pi*t/9))*14*min(1,mv*2);rot=3*math.sin(math.pi*t/9)*mv;scx=1
    else:v=(t-255)/15;x=130;scx=math.cos(math.pi*v)
    P.append((t,[round(x,2),round(Y0-b,2),0]));S.append((t,[round(BASE*(1-0.03*b/14)*scx,3),round(BASE*(1+0.04*b/14),3),100]));R.append((t,[round(rot,2)]))
assets=[{"id":"bus","w":W,"h":H,"u":"","p":"bus.png","e":0}];layers=[]
for i,(n,cx,cy,rx,ry,px,py,A,B,ph,fl) in enumerate(PARTS):
    cx,cy,rx,ry,px,py=[v*K for v in(cx,cy,rx,ry,px,py)]
    x0,y0=max(0,int(cx-rx)),max(0,int(cy-ry));x1,y1=min(W,int(cx+rx)+1),min(H,int(cy+ry)+1)
    m=Image.new('L',(W,H),0);ImageDraw.Draw(m).ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=255);m=m.filter(ImageFilter.GaussianBlur(5))
    a=np.array(BUS);a[...,3]=(a[...,3].astype(float)*np.array(m)/255).astype(np.uint8)
    Image.fromarray(a).crop((x0,y0,x1,y1)).save(f'public/fx/p_{n}.png',optimize=True)
    assets.append({"id":"p_"+n,"w":x1-x0,"h":y1-y0,"u":"","p":f"p_{n}.png","e":0})
    rot=kf(wave(A,ph),False);pos=kf(wave(B*K*1.0,ph+4.5,lambda v:[round(px,2),round(py+v,2),0]),False) if B else {"a":0,"k":[round(px,2),round(py,2),0]}
    sc=kf(wave(1,ph,lambda v:[round(100+9*v,2)]*2+[100]),False) if fl else {"a":0,"k":[100,100,100]}
    layers.append({"ddd":0,"ind":i+2,"parent":1,"ty":2,"nm":n,"refId":"p_"+n,"sr":1,"ao":0,"ip":0,"op":FR,"st":0,"bm":0,
    "ks":{"o":{"a":0,"k":100},"r":rot,"p":pos,"a":{"a":0,"k":[round(px-x0,2),round(py-y0,2),0]},"s":sc}})
layers.append({"ddd":0,"ind":1,"ty":2,"nm":"catbus","refId":"bus","sr":1,"ao":0,"ip":0,"op":FR,"st":0,"bm":0,
"ks":{"o":{"a":0,"k":100},"r":kf(R),"p":kf(P),"a":{"a":0,"k":[W/2,H/2,0]},"s":kf(S)}})
def lot(u):
    return {"v":"5.7.0","fr":30,"ip":0,"op":FR,"w":CW,"h":CH,"nm":"catbus","ddd":0,"assets":[dict(a,u=u) for a in assets],"layers":layers}
json.dump(lot(""),open('public/fx/bus.json','w'),separators=(',',':'))
with zipfile.ZipFile('public/fx/bus.lottie','w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('manifest.json',json.dumps({"version":"1","generator":"nenmatsu-tabi","animations":[{"id":"bus"}]}))
    z.writestr('animations/bus.json',json.dumps(lot('/images/'),separators=(',',':')))
    for a in assets:z.write('public/fx/'+a['p'],'images/'+a['p'])
print('layers',len(layers),'json KB',os.path.getsize('public/fx/bus.json')//1024)
