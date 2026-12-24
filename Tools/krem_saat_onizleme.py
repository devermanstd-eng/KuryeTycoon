#!/usr/bin/env python3
"""Krem saatin gökyüzü sahnesinin önizlemesi (Unity gerekmez).

SaatSahnesi.cs'in "cizim" bölümünü JavaScript'e çevirir, Chrome'da canvas'a çizer: her hava × 5 saat ve 4 büyük örnek.
    python3 Tools/krem_saat_onizleme.py CIKTI_KLASORU     (google-chrome ve Pillow gerekir)
Geometri, renk ve hareket oyunla aynı koddan gelir; yazıların yeri burada elle tekrarlanır (HudKrem.uss).
"""
import base64, os, re, subprocess, sys, tempfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cevir(s):
    s = s[s.index('// <cizim>'):s.index('// </cizim>')]
    s = re.sub(r'//[^\n]*', '', s)
    s = re.sub(r'\b0x([0-9A-F]{6})\b', lambda m: '0x' + m[1], s)
    s = re.sub(r'(?<![\w.])(\d+(?:\.\d+)?)f\b', r'\1', s)
    # diziler
    s = re.sub(r'static readonly (?:float|int)\[\] ([^;]*);', lambda m: 'let ' + m[1].replace('{', '[').replace('}', ']') + ';', s)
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
const Mathf={PI:Math.PI,Sin:Math.sin,Cos:Math.cos,Abs:Math.abs,Floor:Math.floor,Max:Math.max,Min:Math.min,RoundToInt:Math.round,FloorToInt:Math.floor,
 Clamp01:x=>Math.min(1,Math.max(0,x)),Clamp:(x,a,b)=>Math.min(b,Math.max(a,x)),MoveTowards:(a,b,d)=>Math.abs(b-a)<=d?b:a+Math.sign(b-a)*d};
const DayNight={Sunrise:6,Sunset:19.6},LineCap={Round:'round',Butt:'butt'},LineJoin={Round:'round'};
const V=(x,y)=>[x,y],Hx=h=>[(h>>16&255)/255,(h>>8&255)/255,(h&255)/255,1];
const Karis=(a,b,t)=>{t=Mathf.Clamp01(t);return a.map((v,i)=>v+(b[i]-v)*t)},Saydam=(c,a)=>[c[0],c[1],c[2],a];
const css=c=>`rgba(${c[0]*255},${c[1]*255},${c[2]*255},${c[3]})`;
let g; const p={set fillColor(c){g.fillStyle=css(c)},set strokeColor(c){g.strokeStyle=css(c)},set lineWidth(w){g.lineWidth=w},set lineCap(c){g.lineCap=c},set lineJoin(c){g.lineJoin=c},
 BeginPath(){g.beginPath()},MoveTo(v){g.moveTo(...v)},LineTo(v){g.lineTo(...v)},ClosePath(){g.closePath()},Arc(v,r,a,b){g.arc(v[0],v[1],r,a*Math.PI/180,b*Math.PI/180)},Fill(){g.fill()},Stroke(){g.stroke()}};
/*KOD*/
function kat(op,x,y,ol,don,f){if(op<=.003||ol<=.003)return;g.save();g.globalAlpha=op;g.translate(x,y);g.rotate(don*Math.PI/180);g.scale(ol,ol);f();g.restore()}
function Kadran(ctx,st,hv,sure,yazi){g=ctx;zaman=0;HavaKoy(hv);Hesapla(st,hv,0);Hesapla(st,hv,sure);
 ZeminCiz();g.save();g.beginPath();g.arc(M,M,GokR,0,7);g.clip();
 let gr=g.createLinearGradient(0,M-GokR,0,Ufuk);gr.addColorStop(0,css(gokUst));gr.addColorStop(.5,css(gokOrta));gr.addColorStop(1,css(gokAlt));g.fillStyle=gr;g.fillRect(0,0,208,M);
 kat(yildiz1,0,0,1,0,()=>YildizCiz(0));kat(yildiz2,0,0,1,0,()=>YildizCiz(1));
 kat(1,gunX,gunY,gunOlcek,isinDon,IsinCiz);kat(1,gunX,gunY,gunOlcek,0,GunesCiz);kat(1,ayX,ayY,ayOlcek,0,AyCiz);
 kat(1,0,0,1,0,UzakCiz);kat(titremeOp,0,titremeY,1,0,TitremeCiz);kat(1,0,0,1,0,SehirCiz);kat(catiKar,0,0,1,0,CatiKarCiz);
 kat(pencere1,0,0,1,0,()=>IsiklarCiz(1));kat(pencere2,0,0,1,0,()=>IsiklarCiz(2));
 kat(yagOp,yagX,yagY,1,0,()=>YagmurCiz(0));kat(sagOp,sagX,sagY,1,0,()=>YagmurCiz(1));kat(karOp,kar2X,kar2Y,1,0,()=>KarCiz(0));kat(1,0,tavanY,1,0,TavanCiz);kat(simsekOp,simsekX,56,1,0,SimsekCiz);
 kat(1,cX,cY,1,0,()=>BulutCiz(2));kat(1,bX,bY,1,0,()=>BulutCiz(1));kat(1,aX,aY,1,0,()=>BulutCiz(0));
 kat(karOp,kar1X,kar1Y,1,0,()=>KarCiz(1));kat(buzOp,0,buzY,1,0,BuzCiz);kat(ruzgarOp,ruzgarX,0,1,0,RuzgarCiz);
 g.fillStyle=`rgba(255,255,255,${parlama})`;g.fillRect(0,0,208,M);
 g.restore();CerceveCiz();
 g.textAlign='center';g.textBaseline='middle';g.fillStyle='rgb(43,29,58)';g.font='47px CR';
 [...yazi.saat].forEach((x,i)=>g.fillText(x,[52,81,104,127,156][i],133));
 g.font='15.5px CR';g.fillStyle='rgb(102,89,120)';g.fillText(yazi.tarih,104,158);g.fillText(yazi.hava,104,176);
 if(yazi.rozet){let[t,k]=yazi.rozet;g.font='15px CR';let w=g.measureText(t).width+42;g.fillStyle='rgb(43,29,58)';g.beginPath();g.roundRect(104-w/2,188,w,29,14);g.fill();
  g.fillStyle=k?'rgb(200,55,45)':'rgb(255,195,31)';g.beginPath();g.roundRect(104-w/2+2.5,190.5,w-5,21.5,11);g.fill();g.fillStyle=k?'#fff':'rgb(43,29,58)';g.fillText(t,113,201.5);
  g.fillStyle='rgb(255,250,240)';g.fillRect(104-w/2+11,195,10,13)}
}
"""

HAVA = ['Güneşli', 'Sıcak', 'Bulutlu', 'Yağmurlu', 'Soğuk', 'Karlı', 'Fırtına']


def ciz(klasor):
    kaynak = open(os.path.join(KOK, 'Scripts/UI/Arayuz/Krem/SaatSahnesi.cs'), encoding='utf-8').read()
    kod = JS.replace('/*KOD*/', cevir(kaynak))
    yt = base64.b64encode(open(os.path.join(KOK, 'Resources/Fonts/ComicRelief-Bold.ttf'), 'rb').read()).decode()
    isler = {
        'kontak': (5 * 330 + 20, 7 * 350 + 20, """for(let h=0;h<7;h++)[5,8,13,19,23].forEach((s,i)=>{c.save();c.translate(20+i*330,14+h*350);c.scale(1.45,1.45);
          Kadran(c,s,h,h==6?[1.62,3,4.2,8.05,14.4][i]:4.3+h*.37,{saat:String(s).padStart(2,'0')+':00',tarih:'3 Mart · Çar',hava:HAVA[h],rozet:i==1&&h%3==0?['1 gün gecikti',1]:i==3&&h%3==1?['2 gün',0]:null});c.restore()})"""),
        'buyuk': (1720, 1760, """[[6.3,0],[18.9,2],[13,3],[21.5,6]].forEach((q,i)=>{c.save();c.translate(10+(i%2)*860,10+(i>>1)*875);c.scale(4,4);
          let m=Math.round(q[0]%1*60);Kadran(c,q[0],q[1],i==3?8.02:5.1,{saat:String(Math.floor(q[0])).padStart(2,'0')+':'+String(m).padStart(2,'0'),tarih:'3 Mart · Çar',hava:HAVA[q[1]],rozet:i==1?['1 gün gecikti',1]:null});c.restore()})"""),
    }
    from PIL import Image
    for ad, (en, boy, is_) in isler.items():
        html = f"""<meta charset=utf-8><style>@font-face{{font-family:CR;src:url(data:font/ttf;base64,{yt})}}body{{margin:0;font-family:CR}}</style><canvas id=c width={en} height={boy}></canvas>
<script>const HAVA={HAVA};{kod}
document.fonts.load('20px CR').then(()=>{{const c=document.getElementById('c').getContext('2d');c.fillStyle='rgb(126,140,110)';c.fillRect(0,0,{en},{boy});{is_}}})</script>"""
        with tempfile.TemporaryDirectory() as t:
            yol = os.path.join(t, 'a.html')
            open(yol, 'w', encoding='utf-8').write(html)
            png = os.path.join(t, 'a.png')
            r = subprocess.run(['google-chrome', '--headless', '--no-sandbox', '--disable-gpu', '--disable-background-networking', '--disable-component-update', '--hide-scrollbars', '--enable-logging=stderr', f'--window-size={en},{boy}',
                                '--virtual-time-budget=3000', f'--screenshot={png}', 'file://' + yol], capture_output=True, text=True)
            for l in r.stderr.split('\n'):
                if 'CONSOLE' in l: print(l)
            Image.open(png).convert('RGB').save(os.path.join(klasor, ad + '.jpg'), quality=92)
            print(os.path.join(klasor, ad + '.jpg'))


if __name__ == '__main__':
    k = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(k, exist_ok=True)
    ciz(k)
