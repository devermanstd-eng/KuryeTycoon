# -*- coding: utf-8 -*-
"""
Toon Kurulum ekranının form panolarının resimleri (u266): masada duran bir başvuru formu panosu (sert pano, üstünde form
kâğıdı, kâğıdın kıvrık köşesi, basılı form çizgileri, sağ üstte resmi damga) ve panonun metal kıskacı. Sahneler gibi 3B yüzey
(yükseklik alanı: panonun yuvarlak pahı, kâğıdın kalınlığı, kıvrık köşe, kıskacın plakası / kolu / perçinleri) toon
gölgelendirmeyle çizilir: ışık 3 sert kademe, gölge kademeleri lavantaya kayık, sınırda yarı ton noktaları, koyu mürekkep
dış çizgiler, düz lavanta düşen gölge. Blender gerekmez (yalnız numpy + PIL).
  form_pano.png   1024 x 1024, 9 dilimli (KurulumToon.uss: -unity-slice-left 90, top 250, right 164, bottom 124)
  form_klips.png  320 x 200 (UiKurulumKagit.cs panelin üst ortasına takar)
Kullanım: python3 Tools/kurulum_form.py Resources/UI/KurulumToon/form_pano.png Resources/UI/KurulumToon/form_klips.png
"""
import numpy as np, sys
from PIL import Image
rng=np.random.default_rng(5)

def kutu(a,r):
    if r<1: return a
    for ax in (0,1):
        c=np.cumsum(np.pad(a,[(r+1,r) if i==ax else (0,0) for i in range(a.ndim)],mode='edge'),axis=ax)
        n=a.shape[ax]
        a=(np.take(c,np.arange(2*r+1,2*r+1+n),axis=ax)-np.take(c,np.arange(n),axis=ax))/(2*r+1)
    return a
def gauss(a,r):
    for _ in range(3): a=kutu(a,max(1,r))
    return a
def rrect_sdf(H,W,x0,y0,x1,y1,r):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)+0.5
    cx,cy=(x0+x1)/2,(y0+y1)/2; hx,hy=(x1-x0)/2-r,(y1-y0)/2-r
    qx,qy=np.abs(xx-cx)-hx,np.abs(yy-cy)-hy
    return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r

LIGHT=np.array([-0.45,-0.55,0.70]); LIGHT/=np.linalg.norm(LIGHT)
LAV=np.array([0.42,0.40,0.62])
INK=np.array([46,36,52])/255

def toon_shade(height, albedo, mask, ink_w=2.0, levels=(0.60,0.82,1.0), steps=(0.55,0.86)):
    gy,gx=np.gradient(gauss(height,1))
    n=np.dstack([-gx,-gy,np.ones_like(height)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    lam=np.clip((n*LIGHT).sum(2),0,1)/LIGHT[2]   # 1 on flat
    lam=np.clip(lam,0,1.5)
    return lam,n

def render_pano(W=1024,H=1024):
    m=26  # shadow margin
    # board
    bsd=rrect_sdf(H,W,m,m,W-m,H-m,28)
    board_h=np.sqrt(np.clip(-bsd/14,0,1))*30.0   # yuvarlak kenarli pano (14 px pah)
    board=bsd<0
    # paper
    px0,py0,px1,py1=m+34,m+96,W-m-34,H-m-38
    psd=rrect_sdf(H,W,px0,py0,px1,py1,6)
    paper=psd<0
    # dog-ear corner bottom-right
    c=60
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)+0.5
    ear=(xx-(px1-c))+(yy-(py1-c))>c   # region beyond the fold line inside corner
    fold=paper&ear
    paper_h=np.where(paper,30.0+1.6,0)
    # fold: flap lifted, slanted
    d_fold=((xx-(px1-c))+(yy-(py1-c))-c)/np.sqrt(2)
    flap=paper&(d_fold>0)
    H_=np.maximum(board_h,paper_h)
    H_=np.where(flap,30.0+1.6+np.clip(d_fold,0,None)*0.25,H_)
    # albedo
    alb=np.zeros((H,W,3))
    grain=gauss(rng.normal(0,1,(H,W)),1)*0.6+gauss(rng.normal(0,1,(H,W)),6)*2.0
    masonite=np.array([150,104,66])/255*(1+0.05*grain[...,None])
    alb[:]=masonite
    paper_col=np.array([242,236,220])/255*(1+0.012*gauss(rng.normal(0,1,(H,W)),1)[...,None])
    alb=np.where(paper[...,None],paper_col,alb)
    # printed form details (top band within top slice): two blue rules + header box line
    blue=np.array([92,112,168])/255; red=np.array([200,80,70])/255
    def rect(x0,y0,x1,y1,col,a=1.0):
        sel=(xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)&paper
        alb[sel]=alb[sel]*(1-a)+col*a
    rect(px0+22,py0+18,px1-22,py0+21,blue)
    rect(px0+22,py0+25,px1-22,py0+26.5,blue,0.8)
    # left red margin line (left slice)
    rect(px0+18,py0+34,px0+20,py1-16,red,0.7)
    # faint ruled lines across (center: stretched fine since horizontal)? skip in center
    # resmi damga (sag ust kose): kirmizi halka, yari saydam, hafif egik
    cxs,cys=px1-78,py0+70
    rr=np.hypot(xx-cxs,yy-cys)
    ring=(np.abs(rr-46)<3.2)|(np.abs(rr-36)<1.6)
    nois=gauss(rng.normal(0,1,(H,W)),1)>-0.35
    sel=ring&paper&nois
    alb[sel]=alb[sel]*0.35+red*0.65
    # damganin ortasinda yildiz: kucuk bes kollu
    ang=np.arctan2(yy-cys,xx-cxs); kol=0.5+0.5*np.cos(5*(ang+np.pi/2))
    star=(rr<10+12*kol)&paper&nois
    alb[star]=alb[star]*0.4+red*0.6
    # imza / tarih satirlari yerine alt kenarda iki ince satir (alt dilimde)
    rect(px0+30,py1-34,px0+230,py1-32.5,blue,0.7)
    rect(px1-300,py1-34,px1-120,py1-32.5,blue,0.7)
    # fold flap back side darker
    alb=np.where(flap[...,None],np.array([226,218,198])/255,alb)
    lam,n=toon_shade(H_,alb,board)
    # cast shadows: paper on board, board on ground, flap on paper
    def drop(mask,dx,dy,blur):
        s=np.roll(np.roll(mask.astype(float),dy,0),dx,1); return np.clip(gauss(s,blur),0,1)
    sh_board=drop(board,12,16,3)*(~board)
    sh_paper=drop(paper,4,6,1)*(board&~paper)
    sh_flap=drop(flap,-5,-5,1)*(paper&~flap)
    lam=lam*(1-0.45*sh_paper)*(1-0.4*sh_flap)
    # toon quantize
    t=np.where(lam>0.86,1.0,np.where(lam>0.55,0.84,0.62))
    shade=t[...,None]*1.0
    shadow_tint=np.where(t[...,None]<0.99, (1-(1-t[...,None])*0.9)*np.array([1,1,1])*0+ ( t[...,None]*np.ones(3)*0.7+LAV*0.3*(t[...,None]) ),np.ones(3))
    col=alb*np.where(t[...,None]<0.99,t[...,None]*(0.75+0.25*LAV/LAV.mean()),1.0)
    # yari ton noktalari: golge kademesine yakin aydinlik pikseller (sahnelerdeki gibi)
    ds=7; gxx=np.mod(xx,ds)-ds/2; gyy=np.mod(yy+np.floor(xx/ds)%2*ds/2,ds)-ds/2
    yakin=np.clip((0.95-lam)/0.12,0,1)*(t>0.99)
    nok=np.hypot(gxx,gyy)<1.6*yakin+0.2*(yakin>0)
    col=np.where((nok&board)[...,None],alb*0.84*(0.75+0.25*LAV/LAV.mean()),col)
    # outline: where height jumps
    outline=((psd<0)&(psd>-2.2))|(flap&(d_fold<2.2))
    col=np.where(outline[...,None],INK,col)
    # outer outline of board
    ol=(bsd<0)&(bsd>-3); col=np.where(ol[...,None],INK,col)
    alpha=np.clip(0.5-bsd,0,1)
    # ground shadow (lavender, flat toon)
    gs=(sh_board>0.35)
    out=np.zeros((H,W,4))
    out[...,:3]=np.where(board[...,None],col,LAV*0.35)
    out[...,3]=np.maximum(alpha,gs*0.38)
    return out

def render_klips(W=320,H=200):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)+0.5
    base=rrect_sdf(H,W,30,70,W-30,H-30,18)          # plate
    ring_c=(W/2,78); 
    ring=np.abs(np.hypot((xx-ring_c[0])/1.0,(yy-ring_c[1])*1.6)-62)-11   # lever loop (ellipse ring)
    ring=np.where(yy<92,ring,99)
    hplate=np.clip(-base/8,0,1)*6
    hring=np.clip(-ring/6,0,1)*9+3
    Hh=np.maximum(hplate,np.where(ring<0,hring,0))
    mask=(base<0)|(ring<0)
    steel=np.array([176,184,198])/255
    alb=np.zeros((H,W,3)); alb[:]=steel
    # rivets
    for rx in (W*0.28,W*0.72):
        r=np.hypot(xx-rx,yy-150)-11; Hh=np.where(r<0,Hh+2*np.clip(-r/11,0,1),Hh); 
        alb=np.where((r<0)[...,None],np.array([150,156,170])/255,alb)
    lam,n=toon_shade(Hh,alb,mask)
    t=np.where(lam>0.9,1.0,np.where(lam>0.6,0.82,0.6))
    col=alb*np.where(t[...,None]<0.99,t[...,None]*(0.75+0.25*LAV/LAV.mean()),1.0)
    # specular band (toon highlight)
    hl=(lam>1.12)&mask; col=np.where(hl[...,None],np.array([236,240,248])/255,col)
    gy,gx=np.gradient(Hh); edge=np.hypot(gx,gy)
    sd=np.minimum(base,ring)
    outline=((sd<0)&(sd>-3))|((edge>1.2)&mask)
    col=np.where(outline[...,None],INK,col)
    out=np.zeros((H,W,4)); out[...,:3]=col; out[...,3]=np.clip(0.5-sd,0,1)
    # small shadow
    sh=np.roll(np.roll(mask.astype(float),8,0),6,1); sh=gauss(sh,2)*(~mask)
    out[...,:3]=np.where((~mask)[...,None],LAV*0.35,out[...,:3]); out[...,3]=np.maximum(out[...,3],(sh>0.4)*0.38)
    return out

def kaydet(a,yol):
    Image.fromarray((np.clip(a,0,1)*255+0.5).astype(np.uint8),'RGBA').save(yol)

if __name__=='__main__':
    kaydet(render_pano(),sys.argv[1]); kaydet(render_klips(),sys.argv[2])
