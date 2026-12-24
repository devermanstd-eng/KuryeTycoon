import numpy as np
from PIL import Image
def oku(ad):
    b=open(ad,'rb').read();W,H=np.frombuffer(b,np.int32,2);d=np.frombuffer(b,np.float32,offset=8);n=W*H
    return d[:n*4].reshape(H,W,4).copy(),d[n*4:n*7].reshape(H,W,3).copy(),d[n*7:n*8].reshape(H,W).copy()
def srgb(c):
    c=np.clip(c,0,1);return np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def diz(c,poz=1.,diz_=.72):
    c=c*poz;m=c.max(-1,keepdims=True);y=np.where(m>diz_,diz_+(1-diz_)*(1-np.exp(-(m-diz_)/(1-diz_))),m);r=c*(y/np.maximum(m,1e-6));
    k=np.clip((m-1.2)/6,0,.35);return r+(y-r)*k
def gurultu(c,al,ln):
    # aydinligi (renk/albedo) kenar gozeten suzgecle yumusat
    a=c[...,3:4];al_=al+.02;I=c[...,:3]/al_;lI=np.log1p(I);out=np.zeros_like(I);wt=np.zeros(a.shape)
    for dy in range(-2,3):
        for dx in range(-2,3):
            s=lambda q:np.roll(q,(dy,dx),(0,1));w=np.exp(-(dx*dx+dy*dy)/3.)*np.exp(-((s(lI)-lI)**2).sum(-1,keepdims=True)/.012)*np.exp(-((s(al)-al)**2).sum(-1,keepdims=True)/.01)*np.exp(-np.abs(s(a)-a)*8);out+=w*s(I);wt+=w
    c=c.copy();c[...,:3]=out/wt*al_*1.0;return c
def png(ad,poz=1.,dn=True,doy=1.):
    c,al,ln=oku(ad)
    if dn:c=gurultu(c,al,ln)
    a=np.clip(c[...,3:4],0,1);r=np.where(a>1e-3,c[...,:3]/np.maximum(a,1e-3),0);r=diz(r,poz);g=(r*[.25,.62,.13]).sum(-1,keepdims=True);r=g+(r-g)*doy;o=np.concatenate([srgb(r),a],-1);return Image.fromarray((o*255+.5).astype(np.uint8),'RGBA')
