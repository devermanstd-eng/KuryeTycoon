#!/usr/bin/env python3
"""Saatin katmanları: ham çizimler (ham/*.ham) + burada üretilen güneş, şimşek, yıldız, cam, buz, damla, ışıltı -> Resources/UI/Ikonlar/Krem/Saat/*.png
    python3 paket.py HEDEF_KLASOR     (birim = kadran birimi, 208 x 214; 1 birim = 2,5 piksel)"""
import sys,os,uuid,re
from ton import *
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter as G, map_coordinates, zoom
K=2.5;H=sys.argv[1];os.makedirs(H,exist_ok=True);rng=np.random.default_rng(7)
def yaz(ad,im):
    # 4'ün katı: BC7 sıkıştırması için
    w,h=im.size;W,h2=(w+3)//4*4,(h+3)//4*4
    if (W,h2)!=(w,h):
        y=Image.new('RGBA',(W,h2));y.paste(im,(0,0));im=y
    a=np.asarray(im).copy();
    # saydam yerlerin rengi komşudan: süzgeçte koyu kenar olmasın
    al=a[...,3:4]/255.;r=a[...,:3].astype(float)
    if al.min()<.02:
        n=np.zeros_like(r);d=np.zeros_like(al)
        for s in (1.5,4,10):
            w_=G(al,(s,s,0));c=G(r*al,(s,s,0));k=(d==0)&(w_>1e-3);n=np.where(k,c/np.maximum(w_,1e-6),n);d=np.where(k,1,d)
        a[...,:3]=np.where(al>.02,r,np.where(d>0,n,r.mean((0,1)))).clip(0,255)
    Image.fromarray(a,'RGBA').save(f'{H}/{ad}.png',optimize=True)
def rgba(rgb,a):
    return Image.fromarray((np.dstack([np.broadcast_to(np.asarray(rgb,float),a.shape+(3,)),np.clip(a,0,1)*255])+.5).astype(np.uint8),'RGBA')
def grid(w,h,cx=None,cy=None):
    y,x=np.mgrid[0:round(h*K),0:round(w*K)];return (x+.5)/K-(w/2 if cx is None else cx),(y+.5)/K-(h/2 if cy is None else cy)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def gur(sh,s,o=3):
    v=np.zeros(sh);am=1
    for i in range(o):
        n=G(rng.standard_normal(sh),s/2**i);v+=am*n/n.std();am*=.5
    return v
def ust(alt,u):
    # u, alt'ın üstüne (düz alfa)
    a,b=[np.asarray(q).astype(float)/255 for q in (alt,u)];A=b[...,3:]+a[...,3:]*(1-b[...,3:]);c=(b[...,:3]*b[...,3:]+a[...,:3]*a[...,3:]*(1-b[...,3:]))/np.maximum(A,1e-6)
    return Image.fromarray((np.concatenate([c,A],-1)*255+.5).astype(np.uint8),'RGBA')
YOK=[]
def yum(m):
    # bulut: kumlanmayı alan hafif süzgeç (çarpılmış renkte)
    v=np.asarray(m).astype(float)/255;p=np.concatenate([v[...,:3]*v[...,3:],v[...,3:]],-1);y=G(p,(.85,.85,0));y2=G(p,(2.,2.,0));k=np.exp(-((y-y2)[...,:3]**2).sum(-1,keepdims=True)/.004)*.55;y=y*(1-k)+y2*k;y[...,:3]*=.45+.55*np.clip(y[...,3:],0,1)**1.3
    return Image.fromarray((np.clip(np.concatenate([y[...,:3]/np.maximum(y[...,3:],1e-4),y[...,3:]],-1),0,1)*255+.5).astype(np.uint8),'RGBA')
def ham(ad,*a,**k):
    try:return png(f'ham/{ad}.ham',*a,**k)
    except FileNotFoundError:YOK.append(ad);return None
for a in 'ABCDT':
    for q in ('gunduz','sabah','aksam','gece'):
        m=ham(f'bulut{a}_{q}',{'gunduz':1.0,'sabah':1.05,'aksam':1.05,'gece':1.0}[q],False)
        if m:yaz(f'bulut{a}_{q}',yum(m))
    if a in 'ABT':
        m=ham(f'bulut{a}_x',2.2,False)
        if m:  # içten şimşek: parlaklığı saydamlığa çevir, renk açık kalsın
            v=np.asarray(yum(m)).astype(float)/255;L=v[...,:3].max(-1,keepdims=True);v=np.concatenate([np.clip(v[...,:3]/np.maximum(L,1e-3)*.35+.65,0,1),v[...,3:]*np.clip(L*1.25,0,1)],-1);yaz(f'bulut{a}_x',Image.fromarray((v*255+.5).astype(np.uint8),'RGBA'))
for a,p in [('ay',1.1),('yigin',1.)]:
    m=ham(a,p,True)
    if m:yaz(a,m)
# ---- ışıltı: tek beyaz yumuşak daire; renk ve boy oyunda
x,y=grid(40,40);r=np.hypot(x,y)/20;yaz('isilti',rgba((255,255,255),(np.exp(-r*r*5.5)*.9+.1*np.exp(-r*r*40))*ss(1,.75,r)))
# ---- güneş: ortası parlak sarı-beyaz, kenara doğru altın, yumuşak kenarlı ışık küresi (42 birimde yarıçap 17)
x,y=grid(42,42);r=np.hypot(x,y)/17;ro=np.hypot(x+2.2,y+2.6)/17
def renkler(t,ad):
    X=[a for a,_ in ad];C=np.array([[c>>16&255,c>>8&255,c&255] for _,c in ad],float);return np.dstack([np.interp(t,X,C[:,i]) for i in range(3)])
yaz('gunes',rgba(renkler(np.clip(.65*r+.35*ro,0,1.2),[(0,0xFFFEF2),(.30,0xFFF9D6),(.58,0xFFEC9C),(.80,0xFFD862),(.95,0xFFC23C),(1.2,0xFFB52E)]),ss(1.035,.955,r)))
# ---- şimşek: iki dallı, beyaz çekirdekli, altın kenarlı, kendi ışıltısıyla (56 x 72 birim)
from PIL import ImageDraw
def simsek():
    S=8;W,H_=56,72;im=Image.new('L',(W*S,H_*S));d=ImageDraw.Draw(im);P=lambda q:[(a*S,b*S) for a,b in q]
    d.polygon(P([(31,6),(15,37),(25,36),(17,66),(42,29),(31.5,30.5),(41,6)]),fill=255);d.polygon(P([(35,31),(45,45),(42,45.5),(49,60),(37,46.5),(40.5,46),(30,34)]),fill=255)
    im=im.filter(ImageFilter.GaussianBlur(S*.55)).point(lambda v:min(255,max(0,(v-96)*4))).resize((round(W*K),round(H_*K)),Image.LANCZOS);a=np.asarray(im)/255.
    ic=np.clip(G(a,2.2)*1.9-.75,0,1);g1,g2=G(a,3.5),G(a,11);c=np.array([255,196,48.])+(np.array([255,255,240.])-[255,196,48])*np.clip(ic*1.5,0,1)[...,None];is_=np.clip(g1*.75+g2*1.1,0,.85);A=a+is_*(1-a);C=(c*a[...,None]+np.array([255,232,150.])*(is_*(1-a))[...,None])/np.maximum(A,1e-5)[...,None];y,x=np.mgrid[0:a.shape[0],0:a.shape[1]];ke=np.minimum(np.minimum(x,a.shape[1]-1-x),np.minimum(y,a.shape[0]-1-y));return rgba(C,A*ss(0,12,ke))
yaz('simsek',simsek())
# ---- yıldızlar (iki küme: ayrı ayrı göz kırpar)
for g in range(2):
    X,Y=grid(190,88,95,0);a=np.zeros(X.shape);col=np.zeros(X.shape+(3,))
    for i in range(46):
        px,py=rng.uniform(6,184),rng.uniform(3,80);b=rng.uniform(.3,1);s=rng.uniform(.45,1.0)
        d=np.hypot(X-px,Y-py);q=np.exp(-(d/s)**2)*b+np.exp(-d/2.2)*.16*b
        if i<4:q=q*1.1+np.exp(-np.abs(X-px)/2.6)*np.exp(-(np.abs(Y-py)/.38)**1.4)*.7+np.exp(-np.abs(Y-py)/2.6)*np.exp(-(np.abs(X-px)/.38)**1.4)*.7
        c=np.array([[1,.95,.82],[.86,.92,1],[1,1,1]][i%3]);a=a+q;col+=q[...,None]*c
    yaz(f'yildiz{g+1}',rgba(np.clip(col/np.maximum(a,1e-6)[...,None],0,1)*255,a))
# ---- yağmur damlası (3B: koyu kenar, parlak alt), kar tanesi
x,y=grid(4,16);t=(y+8)/16;gen=1.25*np.clip(t,0,1)**.8*np.sqrt(np.clip((1-t)/.09,0,1));u=np.abs(x)/np.maximum(gen,1e-3);a=ss(1.15,.75,u)*ss(.03,.75,t)*(t<1);par=np.exp(-((x+.35)/.42)**2)*ss(.35,.9,t);c=np.array([150,190,232.])+(np.array([255,255,255.])-[150,190,232])*np.clip(.25+par*.95-.35*u,0,1)[...,None];yaz('damla',rgba(c,a*.95))
x,y=grid(8,8);r=np.hypot(x,y)/3.1;is_=np.clip(.62+.42*(-x*.55-y*.72)/3.1,0,1);b=1+.0*np.sin(6*np.arctan2(y,x));c=np.array([176,192,226.])+(np.array([255,255,255.])-[176,192,226])*is_[...,None];yaz('kar',rgba(c,ss(1.12,.80,r/b)))
# ---- camın üstü: iri damlalar (yağmur) ve kırağı (soğuk). Pencere: 180 x 92, merkez altta (90, 90)
def damlalar():
    X,Y=grid(180,92,90,90);h=np.zeros(X.shape);R=[]
    for i in range(900):
        s=rng.choice([1.0,1.5,2.1,3.0],p=[.40,.28,.20,.12])*rng.uniform(1.0,1.35);px,py=rng.uniform(-86,86),rng.uniform(-86,-4)
        if np.hypot(px,py)>86-s or any(np.hypot(px-q[0],(py-q[1])*.8)<(s+q[2])*1.5 for q in R):continue
        R.append((px,py,s))
        if len(R)>46:break
    for px,py,s in R:
        dx=(X-px)/s;dy=(Y-py)/(s*1.22);d=np.hypot(dx*(1+.18*dy),dy);h=np.maximum(h,s*np.sqrt(np.clip(1-d*d,0,1)))
    h=G(h,.55);gy,gx=np.gradient(h*K);n=np.dstack([-gx,-gy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=-1,keepdims=True);m=ss(.12,.45,h)
    kenar=1-n[...,2];koyu=ss(.0,.9,-n[...,1]*1.0+.15)*kenar;acik=ss(.1,.9,n[...,1]*.9+n[...,0]*.35)*kenar;L=np.array([-.5,-.62,.6]);L/=np.linalg.norm(L);sp=np.clip((n*L).sum(-1),0,1)**38
    al=np.clip(koyu*.60+acik*.75+sp*1.0+.05,0,1)*m;c=(np.array([38,48,86.])*(koyu*.6)[...,None]+np.array([236,246,255.])*(acik*.75+sp+.05)[...,None])/np.maximum(koyu*.6+acik*.75+sp+.05,1e-6)[...,None];return rgba(c,al)
yaz('cam_damla',damlalar())
def buz():
    X,Y=grid(180,92,90,90);r=np.hypot(X,Y);sh=X.shape;w1,w2=gur(sh,9),gur(sh,9);n=gur(sh,5,4)
    # kristal damarları: rastgele çekirdeklerden dallanan ince iğneler
    v=np.zeros(sh)
    for i in range(130):
        a=rng.uniform(np.pi,2*np.pi);q=90;px,py=q*np.cos(a),q*np.sin(a);yon=a+np.pi+rng.normal(0,.55);L=rng.uniform(6,25)
        for d_ in range(int(L*1.4)):
            t=d_/1.4;cx,cy=px+np.cos(yon)*t,py+np.sin(yon)*t
            for s_,b_ in ((0,0),(1,1),(-1,1)):
                if b_ and d_%3:continue
                l2=(L-t)*.32 if b_ else .8;y2=yon+s_*1.05
                for e in np.arange(0,max(l2,.4),.4):
                    ix,iy=int((cx+np.cos(y2)*e+90)*K),int((cy+np.sin(y2)*e+90)*K)
                    if 0<=ix<sh[1] and 0<=iy<sh[0]:v[iy,ix]=max(v[iy,ix],1-.6*b_)
    v=G(v,.75);v/=v.max();kal=ss(62,90,r+3.6*n);gy,gx=np.gradient(G(v,.6)*6+G(n,1.5)*1.3);isk=np.clip(.70-(gx+gy)*.9,0,1.15)
    al=np.clip(kal*.62+v*.95*ss(54,80,r+2*w1),0,.94)*ss(90.5,89.5,r);c=np.array([158,192,232.])+(np.array([255,255,255.])-[158,192,232])*np.clip(isk*(.55+.6*v),0,1)[...,None];return rgba(c,al)
yaz('cam_buz',buz())
def halka(f):
    # halka dönel simetrik: kum ve merdiveni yay boyunca süzerek al (ışığın yönü korunur)
    h,w=f.shape[:2];y,x=np.mgrid[0:h,0:w];c=104*K-.5;dx,dy=x-c,y-c;r=np.hypot(dx,dy)/K;p=np.concatenate([f[...,:3]*f[...,3:],f[...,3:]],-1);t=np.zeros_like(p);n=0
    for a in np.linspace(-7,7,57):
        q=np.exp(-(a/3.2)**2);c_,s_=np.cos(np.radians(a)),np.sin(np.radians(a));k=[c+dx*s_+dy*c_,c+dx*c_-dy*s_];t+=q*np.dstack([map_coordinates(p[...,i],k,order=1,mode='constant') for i in range(4)]);n+=q
    t/=n;m=(ss(88.2,89.0,r))[...,None];m=m*np.where((np.abs(dy)/K<6)&(r<92),0,1)[...,None];p=p*(1-m)+t*m;a=p[...,3:];return np.concatenate([np.where(a>1e-3,p[...,:3]/np.maximum(a,1e-3),0),a],-1)
def ilik(f):
    # krem yüzeylerin gri gölgesi: ince ve sıcak kahve
    h,w=f.shape[:2];y,x=np.mgrid[0:h,0:w];r=np.hypot(x-104*K+.5,y-104*K+.5)/K;c=f[...,:3];L=(c*[.25,.62,.13]).sum(-1);mx,mn=c.max(-1),c.min(-1);S=(mx-mn)/np.maximum(mx,1e-3)
    m=ss(.34,.20,S)*(c[...,0]>=c[...,2])*ss(99.9,99.2,r)*ss(.16,.30,L);t=np.clip((.92-L)/.62,0,1)**1.45
    kr=np.array([250,240,221.])/255;gl=np.array([190,138,98.])/255;ac=np.array([255,252,243.])/255;n=kr*(1-t[...,None])+gl*t[...,None];p=ss(.925,.985,L)[...,None]*.6;n=n*(1-p)+ac*p;f=f.copy();f[...,:3]=c*(1-m[...,None])+n*m[...,None];return f
# ---- çerçeve: ışın izlemeli halka + plaka; altında kutu gölgesi, camda iç gölge ve yansıma
m=ham('cerceve',.80,True)
if m:
    f=np.asarray(m).astype(float)/255;f[...,:3]=np.clip(f[...,:3]*[.985,1.0,.985],0,1);f=halka(f);f=ilik(f);m=Image.fromarray((np.clip(f,0,1)*255+.5).astype(np.uint8),'RGBA');h_,w_=f.shape[:2];X,Y=grid(208,214,104,104);X=X[:h_,:w_];Y=Y[:h_,:w_];r=np.hypot(X,Y)
    cam=np.zeros(f.shape);pen=(r<91.5)&(Y<2.5)
    ic=np.hypot(X-3.2,Y-5.0)   # çerçevenin sol üstten düşen gölgesi
    g=np.clip(.40*ss(84.5,92.5,ic)**1.3+.10*ss(74,91,r)**2+.16*ss(-4,1,Y)**2,0,.52)
    # cam: sol üstte pencere biçimli yumuşak yansıma, sağ altta ince kenar ışığı, tepe parlaması
    ang=np.degrees(np.arctan2(-Y,X));yan=ss(79,81,r)*ss(87,85.5,r)*ss(116,120,ang)*ss(160,154,ang);bol=1-ss(.9,.3,np.abs(ang-147)*np.pi/180*75);yan*=np.clip(bol,0,1)
    yan=G(yan,1.8)*(.20+.24*ss(158,116,ang));kn=ss(84.5,87.5,r)*ss(90.2,88.5,r)*(ss(14,34,ang)*ss(74,48,ang))*.50
    genis=ss(-.15,.9,(-X*.55-Y*.83)/88)*ss(88,70,r)*.045*ss(0,24,np.abs(X*.86-Y*.5+36));top=kn*.6
    A=1-(1-g)*(1-np.clip(top,0,1));T=np.clip(top,0,1)
    cam[...,:3]=(np.array([58,34,58.])/255*(g*(1-T))[...,None]+T[...,None]*np.array([1,1,1.]))/np.maximum(A,1e-6)[...,None];cam[...,3]=A*pen
    go=np.zeros(f.shape);go[...,:3]=np.array([43,29,58])/255;d=np.hypot(X,Y-6.0);go[...,3]=.58*ss(102.3,101.3,d)*(~pen)*(r>85)
    U=lambda q:Image.fromarray((np.clip(q,0,1)*255+.5).astype(np.uint8),'RGBA')
    yaz('cerceve',ust(ust(U(go),U(cam)),m))
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Resources/UI/Ikonlar/Krem/ic_kasa_3.png.meta');meta=open(M).read() if os.path.exists(M) else None
if meta:
    for a in sorted(os.listdir(H)):
        if a.endswith('.png') and not os.path.exists(f'{H}/{a}.meta'):
            t=re.sub(r'^guid: \w+','guid: '+uuid.uuid4().hex,meta,flags=re.M);t=t.replace('maxTextureSize: 512','maxTextureSize: 2048');t=re.sub(r'textureCompression: \d','textureCompression: 2',t);open(f'{H}/{a}.meta','w').write(t)
print('eksik:',YOK);print('toplam KB',sum(os.path.getsize(f'{H}/{a}') for a in os.listdir(H) if a.endswith('.png'))//1024)
print('piksel',sum(np.prod(Image.open(f'{H}/{a}').size) for a in os.listdir(H) if a.endswith('.png')))
