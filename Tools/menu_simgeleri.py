# -*- coding: utf-8 -*-
"""
Ana menünün (toon garaj) simgeleri (u260): sahnelerin toon çizimi gibi düz renk, tek sert gölge bandı (lavantaya kayık),
sınırında yarı ton noktaları, ince koyu çizgi; parlama yok. Resources/UI/AnaMenuToon/Simgeler/<ad>.png (128 px; 512'de çizilip küçültülür).
Yalnız numpy + PIL. Kullanım (repo kökünden):
  for a in kayit yildiz kupa ayar kos takvim para; do python3 Tools/menu_simgeleri.py $a Resources/UI/AnaMenuToon/Simgeler/$a.png; done
Arayüz: UiAnaMenuSutun.cs > AgToonSimge (Icons.Kind -> ad).
"""
import numpy as np, sys, os
from PIL import Image
N=512
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)+0.5
X=(xx/N*2-1)*1.1; Y=(yy/N*2-1)*1.1   # -1..1 (biraz bosluk), y asagi
PX=N/2.0/1.1  # birim -> piksel
def circle(cx,cy,r): return lambda x,y: np.hypot(x-cx,y-cy)-r
def rbox(cx,cy,hw,hh,r=0.0,rot=0.0):
    c,s=np.cos(rot),np.sin(rot)
    def f(x,y):
        px=(x-cx)*c+(y-cy)*s; py=-(x-cx)*s+(y-cy)*c
        qx=np.abs(px)-hw+r; qy=np.abs(py)-hh+r
        return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
    return f
def seg(ax,ay,bx,by,r):
    def f(x,y):
        pax,pay=x-ax,y-ay; bax,bay=bx-ax,by-ay
        h=np.clip((pax*bax+pay*bay)/(bax*bax+bay*bay),0,1)
        return np.hypot(pax-bax*h,pay-bay*h)-r
    return f
def poly(pts,r=0.0):
    pts=np.array(pts,np.float32)
    def f(x,y):
        d=np.full(x.shape,1e9,np.float32); s=np.ones(x.shape,np.float32)
        n=len(pts)
        for i in range(n):
            ax,ay=pts[i-1]; bx,by=pts[i]
            ex,ey=bx-ax,by-ay; wx,wy=x-ax,y-ay
            h=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey),0,1)
            d=np.minimum(d,(wx-ex*h)**2+(wy-ey*h)**2)
            c1=y>=ay; c2=y<by; c3=ex*wy>ey*wx
            m=(c1&c2&c3)|(~c1&~c2&~c3)
            s=np.where(m,-s,s)
        return s*np.sqrt(d)-r
    return f
def ell(cx,cy,rx,ry):
    return lambda x,y: (np.hypot((x-cx)/rx,(y-cy)/ry)-1)*min(rx,ry)
U=lambda *fs: (lambda x,y: np.min([f(x,y) for f in fs],axis=0))
SUB=lambda a,b: (lambda x,y: np.maximum(a(x,y),-b(x,y)))
OUT=np.array([0x2a,0x26,0x36])/255.0
LAV=np.array([0.42,0.40,0.62])   # sahnelerin golgesi gibi soguk lavanta
def hx(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)])/255.0
img=np.zeros((N,N,4),np.float32)
def put(cov,col):
    a=np.clip(cov,0,1)[...,None]
    col=np.broadcast_to(np.array(col,np.float32),img[...,:3].shape) if np.ndim(col)==1 else col
    img[...,:3]=img[...,:3]*(1-a)+col*a
    img[...,3:]=img[...,3:]*(1-a)+a
cov=lambda d: np.clip(0.5-d*PX,0,1)
def golge_rengi(base): return base*0.62*0.7+LAV*base.mean()*0.62*0.3*1.6
# yari ton noktalari (toon sahnelerdeki gibi): golge bandinin sinirinda kucuk noktalar
_ds=0.055
_gx=(np.mod(X+_ds/2,_ds)-_ds/2); _gy=(np.mod(Y+_ds/2,_ds)-_ds/2)
_nokta=np.hypot(_gx,_gy)
def parca(f,renk,der=0.045,cizgi=0.04,isik=True,parla=True):
    """Toon: duz renk, tek sert golge bandi (sag alt, lavantaya kayik), sinirinda yari ton noktalari, ince koyu cizgi,
    altta duz renkli ince kalinlik. Parlama yok."""
    base=hx(renk) if isinstance(renk,str) else np.array(renk)
    gol=golge_rengi(base)
    d0=f(X,Y); dd=f(X,Y-der) if der>0 else d0
    put(cov(np.minimum(d0,dd)-cizgi),OUT)
    if der>0: put(cov(dd),gol)
    put(cov(d0),base)
    if isik:
        g=f(X-0.15,Y-0.18)
        band=np.maximum(d0,-g)                    # yuzun sag alt seridi
        put(cov(band),gol)
        # sinirdan iceri dogru kuculen noktalar (yalniz yuzde, bandin disinda 0.10 birim)
        uz=np.clip(-g,0,None)
        r=np.clip(0.020-uz*0.16,0,None)
        nk=(uz>0)&(uz<0.12)&(d0<0)&(g<0)
        put(np.where(nk,cov(_nokta-r),0)*(r>0.003),gol)
    return d0
def parlak(cx,cy,rx,ry,a=0.9):
    pass   # toon: parlama yok
def cizgi(f,w=0.03,renk=None):
    put(cov(f(X,Y)-w), OUT if renk is None else hx(renk))

ad=sys.argv[1]
if ad=='kayit':
    parca(rbox(0,0,0.72,0.72,0.16),'#5f8fd6')
    parca(rbox(0.02,-0.45,0.40,0.22,0.06),'#d9dbe6',der=0.0,cizgi=0.04)
    put(cov(rbox(0.16,-0.45,0.08,0.13,0.03)(X,Y)),OUT)
    parca(rbox(0,0.30,0.50,0.30,0.08),'#f1e6cc',der=0.0,cizgi=0.04,isik=False)
    for yy_ in (0.20,0.36): put(cov(rbox(0,yy_,0.34,0.025,0.02)(X,Y)),hx('#cfae86'))
    parlak(-0.48,-0.50,0.09,0.06)
elif ad=='yildiz':
    pts=[]
    for i in range(10):
        a=-np.pi/2+i*np.pi/5; r=0.86 if i%2==0 else 0.40
        pts.append((r*np.cos(a),r*np.sin(a)+0.02))
    parca(poly(pts,0.07),'#e9bf4f')
    parlak(-0.22,-0.30,0.10,0.07)
elif ad=='kupa':
    kulp=U(lambda x,y: np.abs(circle(-0.46,-0.30,0.20)(x,y))-0.055, lambda x,y: np.abs(circle(0.46,-0.30,0.20)(x,y))-0.055)
    parca(kulp,'#e9bf4f',der=0.0,isik=False)
    tas=U(rbox(0,0.52,0.38,0.10,0.04),rbox(0,0.38,0.22,0.07,0.03),rbox(0,0.20,0.07,0.14,0.02))
    parca(tas,'#c48f2c')
    kase=lambda x,y: np.maximum(ell(0,-0.40,0.46,0.48)(x,y), -(y+0.56))
    parca(kase,'#e9bf4f')
    pts=[]
    for i in range(10):
        a=-np.pi/2+i*np.pi/5; r=0.17 if i%2==0 else 0.075
        pts.append((r*np.cos(a),r*np.sin(a)-0.24))
    put(cov(poly(pts,0.01)(X,Y)),hx('#fff3c9'))
elif ad=='kos':
    parca(rbox(0,0,0.78,0.78,0.18),'#4f9a63')
    BEYAZ=hx('#f4efe2')
    kapi=lambda x,y: np.abs(rbox(0.40,0.02,0.20,0.56,0.03)(x,y))-0.045
    put(cov(kapi(X,Y)),BEYAZ)
    w=0.072
    adam=U(circle(-0.10,-0.46,0.115),
           seg(-0.16,-0.28,-0.30,0.06,w+0.01),
           seg(-0.18,-0.22,-0.42,-0.10,w*0.85), seg(-0.42,-0.10,-0.52,-0.28,w*0.85),
           seg(-0.17,-0.22,0.00,-0.06,w*0.85), seg(0.00,-0.06,0.12,-0.22,w*0.85),
           seg(-0.30,0.06,-0.08,0.24,w), seg(-0.08,0.24,-0.04,0.54,w),
           seg(-0.30,0.06,-0.46,0.30,w), seg(-0.46,0.30,-0.66,0.30,w))
    put(cov(adam(X,Y)),BEYAZ)
elif ad=='bayrak':
    parca(seg(-0.52,-0.62,-0.52,0.80,0.075),'#8a5a3a',der=0.0)
    w=[]
    for t in np.linspace(0,1,24): w.append((-0.44+t*1.16, -0.66+0.07*np.sin(t*2*np.pi)))
    for t in np.linspace(1,0,24): w.append((-0.44+t*1.16, 0.06+0.07*np.sin(t*2*np.pi+0.6) - (0.10 if t>0.98 else 0)))
    parca(poly(w,0.03),'#d9614f',der=0.05)
    parca(circle(-0.52,-0.70,0.12),'#e9bf4f',der=0.0,cizgi=0.045)
    parlak(-0.10,-0.48,0.10,0.05)
elif ad=='ayar':
    teeth=[rbox(0.62*np.cos(a),0.62*np.sin(a),0.17,0.15,0.05,a) for a in np.arange(8)*np.pi/4]
    g=U(circle(0,0,0.60),*teeth)
    g=SUB(g,circle(0,0,0.25))
    parca(g,'#a3a6b4')
    parca(circle(0,0,0.13),'#f1e6cc',der=0.0,cizgi=0.045,isik=False)
    parlak(-0.30,-0.40,0.10,0.06)
elif ad=='cikis':
    parca(circle(0,0,0.80),'#d9614f')
    x1=U(seg(-0.32,-0.34,0.32,0.30,0.10),seg(0.32,-0.34,-0.32,0.30,0.10))
    put(cov(x1(X,Y)-0.045),OUT); put(cov(x1(X,Y)),(0.95,0.92,0.86))
    parlak(-0.40,-0.46,0.11,0.07)
elif ad=='takvim':
    parca(rbox(0,0.08,0.74,0.70,0.14),'#f1e6cc')
    parca(rbox(0,-0.38,0.74,0.24,0.10),'#d9614f',der=0.0,cizgi=0.0)
    put(cov(rbox(0,-0.38,0.74,0.24,0.10)(X,Y)) * (Y > -0.38).astype(np.float32),hx('#d9614f'))
    for cx in (-0.36,0.36): parca(rbox(cx,-0.66,0.07,0.16,0.06),'#d9dbe6',der=0.0,cizgi=0.04,isik=False)
    for r_,yy_ in enumerate((0.04,0.34)):
        for c_,xx_ in enumerate((-0.40,0,0.40)):
            put(cov(rbox(xx_,yy_,0.11,0.09,0.03)(X,Y)), hx('#d6a062') if (r_,c_)!=(1,2) else hx('#d9614f'))
    parlak(-0.50,-0.44,0.08,0.05,0.8)
elif ad=='para':
    for i,yy_ in enumerate((0.52,0.28,0.04)):
        parca(U(ell(-0.18,yy_,0.50,0.18),rbox(-0.18,yy_+0.06,0.50,0.06)),'#e9bf4f',der=0.08,isik=False)
    parca(circle(0.40,-0.38,0.40),'#efc955',der=0.0)
    put(cov(np.abs(circle(0.40,-0.38,0.25)(X,Y))-0.03),hx('#c48f2c'))
    parlak(0.22,-0.56,0.08,0.05)
im=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8),'RGBA').resize((128,128),Image.LANCZOS)
im.save(sys.argv[2])
