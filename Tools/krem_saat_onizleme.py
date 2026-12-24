#!/usr/bin/env python3
"""Krem saatin 3B gökyüzünün önizlemesi (Unity gerekmez).

SaatSahnesi.cs'in "sahne" bölümünü JavaScript'e çevirir; Resources/UI/Ikonlar/Krem/Saat'teki katmanları Chrome'da canvas'ta üst üste koyar:
    python3 Tools/krem_saat_onizleme.py CIKTI_KLASORU [RESIM_KLASORU]     (google-chrome ve Pillow gerekir)
Çıktı: gok.jpg (7 hava × 4 saat), gok_yakin.jpg (3 büyük örnek), kadran.png (yağmurlu 16:40, saydam zeminli).
Yer, renk ve hareket oyunla aynı koddan gelir; katman sırası ve yazıların yeri burada elle tekrarlanır (SaatKrem.cs, HudKrem.uss).
"""
import base64, os, re, subprocess, sys, tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESIM = os.path.join(KOK, 'Resources/UI/Ikonlar/Krem/Saat')


def cevir(s):
    s = s[s.index('// <sahne>'):s.index('// </sahne>')]
    s = re.sub(r'//[^\n]*', '', s)
    s = re.sub(r'\b0x([0-9A-F]{6})\b', lambda m: '0x' + m[1], s)
    s = re.sub(r'(?<![\w.])(\d+(?:\.\d+)?)f\b', r'\1', s)
    # diziler
    s = re.sub(r'(?:internal )?static readonly (?:float|int)\[\] ([^;]*);', lambda m: 'let ' + m[1].replace('{', '[').replace('}', ']') + ';', s)
    s = re.sub(r'///[^\n]*', '', s)
    # işlevler
    tur = r'(?:float|int|bool|Color|void)'
    def islev(m):
        par = ', '.join(x.split()[-1] for x in m[2].split(',') if x.strip())
        return f'function {m[1]}({par})'
    s = re.sub(r'(?:internal )?static ' + tur + r' (\w+)\(([^)]*)\)(?=\s*\{)', islev, s)
    s = re.sub(r'(?:internal )?(?:static|const) (?:float|int|bool|Color) ', 'let ', s)
    s = re.sub(r'(?<![\w.])(?:const )?(?:float\[\]|float|int|bool|Color) (?=\w+\s*(?:=|,|;))', 'let ', s)
    return s.replace('.Length', '.length')


JS = r"""
const Mathf={PI:Math.PI,Sin:Math.sin,Cos:Math.cos,Abs:Math.abs,Floor:Math.floor,Max:Math.max,Min:Math.min,
 Clamp01:x=>Math.min(1,Math.max(0,x)),Clamp:(x,a,b)=>Math.min(b,Math.max(a,x)),MoveTowards:(a,b,d)=>Math.abs(b-a)<=d?b:a+Math.sign(b-a)*d};
const DayNight={Sunrise:6,Sunset:19.6};
const Hx=h=>[(h>>16&255)/255,(h>>8&255)/255,(h&255)/255,1];
const Karis=(a,b,t)=>{t=Mathf.Clamp01(t);return a.map((v,i)=>v+(b[i]-v)*t)};
const css=c=>`rgba(${c[0]*255},${c[1]*255},${c[2]*255},${c[3]})`;
/*KOD*/
let g;const R={};
function tonla(im,c){if(c===BEYAZ)return im;const t=document.createElement('canvas');t.width=im.width;t.height=im.height;const x=t.getContext('2d');x.drawImage(im,0,0);x.globalCompositeOperation='multiply';x.fillStyle=css(c);x.fillRect(0,0,t.width,t.height);x.globalCompositeOperation='destination-in';x.drawImage(im,0,0);return t}
const BEYAZ=[1,1,1,1];
// resim: merkez (x,y), en, boy birim
function kat(ad,op,x,y,en,boy,c=BEYAZ,ol=1,don=0){if(op<=.003)return;g.save();g.globalAlpha=op;g.translate(x,y);g.rotate(don*Math.PI/180);g.scale(ol,ol);g.drawImage(tonla(R[ad],c),-en/2,-boy/2,en,boy);g.restore()}
const E=ad=>[R[ad].width/2.5,R[ad].height/2.5];
function yagis(ad,op,dx,dy,n,s0,s1,yer,c){if(op<=.003)return;const im=tonla(R[ad],c);g.save();g.globalAlpha=op;g.translate(dx,dy);for(let s=s0;s<s1;s++)for(let i=0;i<n;i++){yer(i,s);g.save();g.translate(yX,yY);g.transform(1,0,yEgim,1,0,0);g.drawImage(im,-yEn/2,-yBoy/2,yEn,yBoy);g.restore()}g.restore()}
function Kadran(ctx,st,hv,sure,yazi){g=ctx;g.imageSmoothingQuality='high';zaman=0;HavaKoy(hv);Hesapla(st,hv,0);Hesapla(st,hv,sure);
 g.save();g.beginPath();g.arc(M,M,GokR,0,7);g.clip();
 let gr=g.createLinearGradient(0,M-GokR,0,Ufuk);gr.addColorStop(0,css(gokUst));gr.addColorStop(.5,css(gokOrta));gr.addColorStop(1,css(gokAlt));g.fillStyle=gr;g.fillRect(0,0,208,M+3);
 kat('yildiz1',yildiz1,104,56,190.4,88);kat('yildiz2',yildiz2,104,56,190.4,88);
 kat('isilti',isiltiOp*.75,gunX,gunY,150,150,gunRenk,isiltiBoy);kat('isilti',isiltiOp,gunX,gunY,74,74,Hx(0xFFE9A0),gunOlcek);kat('gunes',gunOp,gunX,gunY,43.2,43.2,BEYAZ,gunOlcek);
 kat('isilti',ayOp*.5,ayX,ayY,92,92,Hx(0xBFCBFF));kat('ay',ayOp,ayX,ayY,36,36);
 const par=parlama*.9,bul=(ad,op,x,y,c,x_=0,ol=1)=>{['_gunduz','_sabah','_aksam','_gece'].forEach((q,i)=>kat(ad+q,op*isik[i],x,y,...E(ad+q),c,ol));if(x_)kat(ad+'_x',op*x_,x,y,...E(ad+'_x'),BEYAZ,ol)};
 bul('bulutC',eOp,eX,38,bulutRenk,0,.72);bul('bulutC',cOp,cX,62,bulutRenk);bul('bulutD',1,denizX,91,denizRenk);bul('bulutT',tavanY>-20?1:0,104,tavanY,tavanRenk,par);
 yagis('kar',karOp*.9,kar2X,kar2Y,KarSayisi,-1,3,(i,s)=>KarYeri(i,s,0),yagisRenk);
 bul('bulutB',bOp,bX,56,bulutRenk,par,.9);bul('bulutA',aOp,aX,66,bulutRenk,par,.9);
 kat('isilti',simsekOp*.6,simsekX,74,150,130,Hx(0xFFF0B0));kat('simsek',simsekOp,simsekX,72,56,72,BEYAZ,.95);
 kat('isilti',altinOp,gunX,60,280,240,Hx(0xFFC24A));
 yagis('damla',yagOp,yagX,yagY,DamlaSayisi,-2,3,(i,s)=>DamlaYeri(i,s,0),yagisRenk);yagis('damla',sagOp,sagX,sagY,DamlaSayisi,-2,3,(i,s)=>DamlaYeri(i,s,1),yagisRenk);
 yagis('kar',karOp,kar1X,kar1Y,KarSayisi,-1,3,(i,s)=>KarYeri(i,s,1),yagisRenk);
 if(yiginY<125.5)kat('yigin',1,104,yiginY,184,28.8,yiginRenk);
 kat('cam_buz',buzOp,104,60,180,92);kat('cam_damla',damlaOp,104,60,180,92);
 g.restore();kat('cerceve',1,104,107,208,214);
 const yz=(t,x,y,c)=>{g.fillStyle='rgba(255,255,255,.85)';g.fillText(t,x,y+1.2);g.fillStyle=c;g.fillText(t,x,y)};
 g.textAlign='center';g.textBaseline='middle';g.font='41px CR';[...yazi.saat].forEach((x,i)=>yz(x,[58.5,84,104,124,149.5][i],130,'rgb(43,29,58)'));
 g.font='14.5px CR';yz(yazi.tarih,104,154,'rgb(102,89,120)');yz(yazi.hava,104,171,'rgb(102,89,120)');
 if(yazi.rozet){let[t,k]=yazi.rozet;g.font='15px CR';let w=g.measureText(t).width+42;g.fillStyle='rgb(43,29,58)';g.beginPath();g.roundRect(104-w/2,189,w,29,14);g.fill();
  g.fillStyle=k?'rgb(200,55,45)':'rgb(255,195,31)';g.beginPath();g.roundRect(104-w/2+2.5,191.5,w-5,21.5,11);g.fill();g.fillStyle=k?'#fff':'rgb(43,29,58)';g.fillText(t,113,202.5);
  g.drawImage(R.k_fis,104-w/2+7,193.5,18,18)}
}
"""

HAVA = ['Güneşli', 'Sıcak', 'Bulutlu', 'Yağmurlu', 'Soğuk', 'Karlı', 'Fırtına']


def ciz(klasor, resim):
    kaynak = open(os.path.join(KOK, 'Scripts/UI/Arayuz/Krem/SaatSahnesi.cs'), encoding='utf-8').read()
    kod = JS.replace('/*KOD*/', cevir(kaynak))
    b64 = lambda yol: base64.b64encode(open(yol, 'rb').read()).decode()
    yt = b64(os.path.join(KOK, 'Resources/Fonts/ComicRelief-Bold.ttf'))
    res = {a[:-4]: b64(os.path.join(resim, a)) for a in sorted(os.listdir(resim)) if a.endswith('.png')}
    res['k_fis'] = b64(os.path.join(KOK, 'Resources/UI/Ikonlar/Krem/k_fis.png'))
    isler = {
        'gok.jpg': (4 * 420 + 20, 7 * 440 + 20, """for(let h=0;h<7;h++)[6.7,13,19,22.5].forEach((s,i)=>{c.save();c.translate(16+i*420,10+h*440);c.scale(1.95,1.95);
          Kadran(c,s,h,h==6?[4,1.62,3,8.02][i]:4.3+h*.37,{saat:String(Math.floor(s)).padStart(2,'0')+':'+String(Math.round(s%1*60)).padStart(2,'0'),tarih:'3 Mart · Çar',hava:h==0&&(s<6||s>=19.6)?'Açık':HAVA[h],rozet:i==1&&h%3==0?['1 gün gecikti',1]:i==2&&h%3==1?['2 gün',0]:null});c.restore()})"""),
        'gok_yakin.jpg': (2560, 890, """[[12.5,0],[22.5,0],[15,3]].forEach((q,i)=>{c.save();c.translate(10+i*852,10);c.scale(4,4);
          let m=Math.round(q[0]%1*60);Kadran(c,q[0],q[1],[4,4,6][i],{saat:String(Math.floor(q[0])).padStart(2,'0')+':'+String(m).padStart(2,'0'),tarih:'3 Mart · Çar',hava:i==1?'Açık':HAVA[q[1]],rozet:null});c.restore()})"""),
        'kadran.png': (520, 550, """c.scale(2.5,2.5);Kadran(c,16.67,3,6,{saat:'16:40',tarih:'5 Mart · Cum',hava:HAVA[3]})"""),
    }
    from PIL import Image
    for ad, (en, boy, is_) in isler.items():
        saydam = ad.endswith('.png')
        html = f"""<meta charset=utf-8><style>@font-face{{font-family:CR;src:url(data:font/ttf;base64,{yt})}}body{{margin:0;font-family:CR}}</style><canvas id=c width={en} height={boy}></canvas>
<script>const HAVA={HAVA},VERI={res};{kod}
Promise.all([document.fonts.load('20px CR'),...Object.keys(VERI).map(k=>new Promise(t=>{{const m=new Image();m.onload=t;m.src='data:image/png;base64,'+VERI[k];R[k]=m}}))]).then(()=>{{const c=document.getElementById('c').getContext('2d');if({str(not saydam).lower()}){{c.fillStyle='rgb(126,140,110)';c.fillRect(0,0,{en},{boy})}}{is_}}})</script>"""
        with tempfile.TemporaryDirectory() as t:
            yol = os.path.join(t, 'a.html')
            open(yol, 'w', encoding='utf-8').write(html)
            png = os.path.join(t, 'a.png')
            r = subprocess.run(['google-chrome', '--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--enable-logging=stderr', '--disable-background-networking', '--disable-component-update',
                                '--default-background-color=00000000', f'--window-size={en},{boy}', '--virtual-time-budget=8000', f'--screenshot={png}', 'file://' + yol], capture_output=True, text=True, timeout=90)
            for l in r.stderr.split('\n'):
                if 'CONSOLE' in l: print(l[:300])
            im = Image.open(png)
            if saydam: im.save(os.path.join(klasor, ad))
            else: im.convert('RGB').save(os.path.join(klasor, ad), quality=93)
            print(os.path.join(klasor, ad))


if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(k, exist_ok=True)
    ciz(k, sys.argv[2] if len(sys.argv) > 2 else RESIM)
