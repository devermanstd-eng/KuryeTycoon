using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ana menü garajının "canlılığı": menü sütunu kepenk aralığını örttüğü için hava ve ışık ODANIN TAMAMINDA hareketle
    /// hissedilir (UiAnaMenuGaraj.cs çağırır: AmcKur, AmcYerles, AmcCanlandir, AmcSifirla; her ~33 ms). Yeni render yok: hepsi
    /// arayüz öğesi (havuzlu; her kare yalnız kaydırma / ölçek / saydamlık yazılır, yerleşim değişmez, bellek ayrılmaz).
    /// Odadaki yerler METRE (ana_menu_garaj.py'nin dünya koordinatı: x sağa, y kepenkli duvardan kameraya doğru eksi, z yukarı)
    /// verilir ve sahnenin kamerasıyla (garaj_yerlesim.json > kamera; yoksa varsayılan) resme düşürülür: zemindeki taneler
    /// perspektifle küçülür. Eşyaların yerleri betikteki çizimlerden (kurulum_sahne.py > masa_ciz, ampul_ciz): eşya betikte yer
    /// değiştirirse buradaki sabitler de güncellenmeli. Sol-arka köşedeki küçük ışıkların (e-bisiklet aküsü, şarj aleti, güç
    /// istasyonu, çoklu priz, sayaç) yeri ise yerleşimden okunur (garaj_yerlesim.json > isiklar; ana_menu_garaj.py > ae_isiklar);
    /// eski render'da (isiklar yok) akü ve şarj aleti buradaki eski sabit yerlerinde, yenileri gizli.
    ///  • Hava (odanın tamamı): yavaşça sürüklenen pus (bulut, soğuk, kar, fırtına, sıcak); kuru rüzgârda eşiğin hemen önünde
    ///    sürüklenip takla atan birkaç yaprak / kâğıt; fırtınada şimşek bütün odayı aydınlatır, ardından floresan ve lambalar
    ///    bir an kırpışır. u400: içeride YAĞIŞ YOK: tavandan damlayan su (AmcTavanDamlasi) ve içeri savrulan kar (AmcIceriKar)
    ///    kapalı (kullanıcı: "dışarıda yağmur yağdığında içeride de yağıyor"); yağmur ve kar yalnız kepenk aralığında ve camda.
    ///  • İç hayat (her havada): masa lambasının ve tavandaki ampulün parıltısı nefes alır (ampulün ışık havuzu rüzgârda
    ///    salınır), dizüstü ekranının ışığı değişir, akünün gösterge ışığı yanıp söner (şarj oluyor), şarj aletinin ışığı nefes
    ///    alır, güç istasyonunun düğmesi ve ekranı ışır, çoklu prizin anahtarı yanar, sayacın darbe ışığı çakar, fincandan buhar
    ///    tüter (soğukta daha çok), gece açık havada lambanın çevresinde bir pervane döner.
    /// Işığın kendisi (dışarıdan gelen ışığın kısılıp açılması) UiAnaMenuGaraj.cs > AmgIsikNefes'te.
    /// </summary>
    public partial class GameUI
    {
        // sahnedeki yerler (metre)
        static readonly Vector3 AmcMasaLambasi = new Vector3(2.524f, -1.985f, 1.118f), AmcTavanAmpulu = new Vector3(1.85f, -2.45f, 2.49f);
        static readonly Vector3 AmcDizustu = new Vector3(2.56f, -2.38f, 0.89f), AmcFincan = new Vector3(2.33f, -2.0f, 0.86f);
        static readonly Vector3 AmcAkuIsik = new Vector3(-1.317f, -1.476f, 0.16f), AmcSarjIsik = new Vector3(-0.617f, -1.47f, 0.03f);
        /// <summary>Yağmurda tavandan su damlayan yerler (zemin; menü sütununun solunda, sağında ve altında görünür).</summary>
        static readonly Vector2[] AmcDamlaYer = { new Vector2(-1.7f, -2.3f), new Vector2(0.9f, -3.6f), new Vector2(-0.6f, -3.4f) };
        const float AmcTavan = 2.9f, AmcDusme = 0.77f;   // damlanın düştüğü yükseklik (m) ve süresi (sn)
        const int AmcPusAdet = 3, AmcKarAdet = 24, AmcYaprakAdet = 7, AmcBuharAdet = 3;
        // u400 (kullanıcı: "dışarıda yağmur yağdığında içeride de yağıyor; bu tür hataları düzelt"). Kod duruyor, bayraklar kapalı:
        /// <summary>Yağmurda tavandan damlayan su (damla, zeminde halka, ıslak leke): odanın ortasına yağmur yağıyor gibi
        /// görünüyordu (çatı akıtmıyor). KAPALI.</summary>
        static readonly bool AmcTavanDamlasi = false;
        /// <summary>Karda kepenkten içeri savrulup odanın içine (5,6 m'ye kadar) konan taneler: içeride kar yağıyor gibi
        /// görünüyordu. KAPALI: kar yalnız dışarıda (kepenk aralığında) ve camda.</summary>
        static readonly bool AmcIceriKar = false;
        /// <summary>Rüzgârda içeri giren yaprak / kâğıt: en çok bu kadar tane, eşikten en çok ~1,25 m içeri (eskiden 7 tane,
        /// 5,6 m); yağmur ya da kar varken hiç (ıslak yaprak savrulmaz, içeri su taşınmaz).</summary>
        const int AmcYaprakEnCok = 3;

        float amcKx, amcKy, amcKz, amcSin, amcCos, amcTw, amcTh, amcUst;
        VisualElement amcKap, amcFlas, amcLamba, amcAmpul, amcHavuz, amcEkran, amcAku, amcSarj, amcPervane;
        /// <summary>Ayrıntı turu 2: güç istasyonunun düğmesi ve LCD'si, çoklu prizin anahtarı, sayacın darbe ışığı (yerleri yerleşimden).</summary>
        VisualElement amcIstasyon, amcLcd, amcPriz, amcSayac;
        /// <summary>Yerleşimde isiklar var mı (yeni render): akü tek gösterge ışığı olarak yanıp söner, yeni parıltılar görünür.</summary>
        bool amcYeniIsiklar;
        readonly List<VisualElement> amcPus = new List<VisualElement>(), amcKar = new List<VisualElement>(), amcYaprak = new List<VisualElement>();
        readonly List<VisualElement> amcDamla = new List<VisualElement>(), amcHalka = new List<VisualElement>(), amcLeke = new List<VisualElement>();
        readonly List<VisualElement> amcBuhar = new List<VisualElement>();
        float amcPusYol, amcEkranSev = 1f, amcEkranHedef = 1f, amcEkranSonraki, amcKesintiBas = -10f, amcPervaneSev, amcFlasYazilan = -1f;
        float amcAmpulPm, amcPusEn;
        bool amcSimsekVardi;

        /// <summary>Odadaki nokta (metre) → resim (0–1; u sağa, v aşağı) ve kameraya uzaklığı t (m). Kameranın arkasındaysa false.</summary>
        bool AmcIzdusum(float x, float y, float z, out float u, out float v, out float t)
        {
            float dx = x - amcKx, dy = y - amcKy;
            t = dx * amcSin + dy * amcCos;
            if (t < 0.4f) { u = v = 0f; return false; }
            u = 0.5f + (dx * amcCos - dy * amcSin) / (amcTw * t);
            v = (amcUst - (z - amcKz) / t) / amcTh;
            return true;
        }

        /// <summary>Yumuşak leke (doku: beyaz Pus ya da sıcak Parilti), verilen renge boyalı; saydamlığı koddan.</summary>
        VisualElement AmcLekeKur(Texture2D doku, Color renk)
        {
            var e = U.Gecirgen(amcKap, "am-canli-leke");
            e.style.backgroundImage = new StyleBackground(doku);
            e.style.unityBackgroundImageTintColor = renk;
            return e;
        }

        /// <summary>AmgKur'un sonunda: öğeler (çizim sırası: pus, ıslak lekeler, halkalar, taneler, damlalar, parıltılar, şimşek).</summary>
        void AmcKur()
        {
            AmcListeleriBosalt();
            var k = amgYer.kamera;
            float a = k.yaw * Mathf.Deg2Rad;
            amcKx = k.x; amcKy = k.y; amcKz = k.z;
            amcSin = Mathf.Sin(a); amcCos = Mathf.Cos(a);
            amcTw = Mathf.Max(0.05f, k.tw);
            amcUst = k.ust;
            amcTh = amcTw * amgYer.yukseklik / Mathf.Max(1, amgYer.genislik);
            amcEkranSev = amcEkranHedef = 1f;
            amcEkranSonraki = 0f;
            amcKesintiBas = -10f;
            amcPervaneSev = 0f;
            amcFlasYazilan = -1f;
            amcSimsekVardi = false;

            amcKap = U.Gecirgen(amgTuval, "am-canli-kap");
            var pus = AnaMenuGaraj.Pus;
            var sicak = AnaMenuGorselleri.Parilti;
            for (int i = 0; i < AmcPusAdet; i++) amcPus.Add(AmcLekeKur(pus, Color.white));
            for (int i = 0; i < AmcDamlaYer.Length; i++) amcLeke.Add(AmcLekeKur(pus, new Color(0.04f, 0.05f, 0.07f)));
            for (int i = 0; i < AmcDamlaYer.Length; i++) amcHalka.Add(U.Gecirgen(amcKap, "am-canli-halka"));
            for (int i = 0; i < AmcKarAdet; i++) amcKar.Add(U.Gecirgen(amcKap, "am-garaj-kar-tane"));
            for (int i = 0; i < AmcYaprakAdet; i++) amcYaprak.Add(U.Gecirgen(amcKap, "am-garaj-savrulan", amgSavrulanTur[i % amgSavrulanTur.Length]));
            for (int i = 0; i < AmcDamlaYer.Length; i++) amcDamla.Add(U.Gecirgen(amcKap, "am-canli-damla"));
            amcHavuz = AmcLekeKur(sicak, Color.white);
            amcAmpul = AmcLekeKur(sicak, Color.white);
            amcLamba = AmcLekeKur(sicak, Color.white);
            amcEkran = AmcLekeKur(pus, new Color(0.50f, 0.68f, 1f));
            amcAku = AmcLekeKur(pus, new Color(0.30f, 1f, 0.45f));
            amcSarj = AmcLekeKur(pus, new Color(0.30f, 1f, 0.45f));
            amcIstasyon = AmcLekeKur(pus, new Color(0.30f, 1f, 0.45f));
            amcLcd = AmcLekeKur(pus, new Color(0.45f, 0.85f, 1f));
            amcPriz = AmcLekeKur(pus, new Color(1f, 0.25f, 0.12f));
            amcSayac = AmcLekeKur(pus, new Color(1f, 0.22f, 0.10f));
            amcYeniIsiklar = AmcIsikBul("lcd") != null;   // dil:yok
            for (int i = 0; i < AmcBuharAdet; i++)
            {
                var b = AmcLekeKur(pus, new Color(0.95f, 0.95f, 0.95f));
                b.style.width = 16f;    // boyu ölçekle (AmcIcYaz)
                b.style.height = 16f;
                amcBuhar.Add(b);
            }
            amcPervane = U.Gecirgen(amcKap, "am-canli-pervane");
            amcFlas = U.Gecirgen(amcKap, "am-canli-flas");
        }

        void AmcListeleriBosalt()
        {
            amcPus.Clear(); amcKar.Clear(); amcYaprak.Clear(); amcDamla.Clear(); amcHalka.Clear(); amcLeke.Clear(); amcBuhar.Clear();
        }

        /// <summary>AmgSifirla'dan: öğeler ekranla birlikte gitti.</summary>
        void AmcSifirla()
        {
            amcKap = amcFlas = amcLamba = amcAmpul = amcHavuz = amcEkran = amcAku = amcSarj = amcPervane = null;
            amcIstasyon = amcLcd = amcPriz = amcSayac = null;
            AmcListeleriBosalt();
        }

        /// <summary>Öğeyi odadaki noktanın çevresine yerleştirir (eni / boyu metre; o uzaklıktaki piksele çevrilir). Döner: 1 m kaç piksel.</summary>
        float AmcKoy(VisualElement e, Vector3 w, float enM, float boyM)
        {
            if (e == null) return 0f;
            if (!AmcIzdusum(w.x, w.y, w.z, out float u, out float v, out float t)) { U.Goster(e, false); return 0f; }
            float pm = amgDg / (amcTw * t);
            e.style.left = u * amgDg - enM * pm * 0.5f;
            e.style.top = v * amgDy - boyM * pm * 0.5f;
            e.style.width = enM * pm;
            e.style.height = boyM * pm;
            return pm;
        }

        /// <summary>Yerleşimdeki küçük ışık (garaj_yerlesim.json > isiklar); yoksa null.</summary>
        AmgIsikNokta AmcIsikBul(string kod)
        {
            if (amgYer == null || amgYer.isiklar == null) return null;
            foreach (var n in amgYer.isiklar)
                if (n != null && n.kod == kod && n.en > 0.001f && n.boy > 0.001f) return n;
            return null;
        }

        /// <summary>Parıltıyı yerleşimdeki ışığın yerine koyar; yerleşimde yoksa verilen eski yere (o da yoksa gizler).</summary>
        void AmcKoyIsik(VisualElement e, string kod, Vector3? eskiYer, float eskiEn, float eskiBoy)
        {
            if (e == null) return;
            var n = AmcIsikBul(kod);
            if (n != null) { U.Goster(e, true); AmcKoy(e, new Vector3(n.x, n.y, n.z), n.en, n.boy); }
            else if (eskiYer.HasValue) { U.Goster(e, true); AmcKoy(e, eskiYer.Value, eskiEn, eskiBoy); }
            else U.Goster(e, false);
        }

        /// <summary>AmgOlcekle'den (ekran boyu değişince): yeri sabit öğeler (parıltılar, ıslak lekeler, pus lekelerinin boyu).</summary>
        void AmcYerles()
        {
            if (amcKap == null || amgDg < 2f || amgDy < 2f) return;
            AmcKoy(amcLamba, AmcMasaLambasi, 0.55f, 0.55f);
            amcAmpulPm = AmcKoy(amcAmpul, AmcTavanAmpulu, 0.6f, 0.6f);
            AmcKoy(amcHavuz, new Vector3(AmcTavanAmpulu.x, AmcTavanAmpulu.y, 1.25f), 2.6f, 1.9f);
            AmcKoy(amcEkran, AmcDizustu, 0.62f, 0.5f);
            AmcKoyIsik(amcAku, "aku", AmcAkuIsik, 0.16f, 0.12f);          // dil:yok
            AmcKoyIsik(amcSarj, "sarj", AmcSarjIsik, 0.10f, 0.08f);       // dil:yok
            AmcKoyIsik(amcIstasyon, "istasyon", null, 0f, 0f);            // dil:yok
            AmcKoyIsik(amcLcd, "lcd", null, 0f, 0f);                      // dil:yok
            AmcKoyIsik(amcPriz, "priz", null, 0f, 0f);                    // dil:yok
            AmcKoyIsik(amcSayac, "sayac", null, 0f, 0f);                  // dil:yok
            for (int i = 0; i < amcLeke.Count; i++)
            {
                var y = AmcDamlaYer[i];
                // zemindeki daire resimde basık bir elips: boyu / eni = kamera yüksekliği / uzaklık
                if (AmcIzdusum(y.x, y.y, 0f, out _, out _, out float t)) AmcKoy(amcLeke[i], new Vector3(y.x, y.y, 0f), 0.9f, 0.9f * amcKz / t);
            }
            amcPusEn = amgDg * 0.55f;
            for (int i = 0; i < amcPus.Count; i++)
            {
                amcPus[i].style.width = amcPusEn;
                amcPus[i].style.height = amgDy * (0.34f + 0.06f * i);
                amcPus[i].style.top = amgDy * (0.40f + 0.17f * i);
            }
        }

        static void AmcGizle(VisualElement e) { if (e.style.opacity.value != 0f) e.style.opacity = 0f; }

        /// <summary>AmgIsikCanlandir'ın sonunda. esinti: rüzgârın o anki dalgası (0–1), simsek: şimşeğin parlaklığı (0–1).</summary>
        void AmcCanlandir(float simdi, float dt, float esinti, float simsek)
        {
            if (amcKap == null || amgDg < 2f || amgDy < 2f) return;
            // şimşek: bütün oda bir an aydınlanır; hemen ardından floresan ve lambalar kırpışır (gerilim düşer)
            if (simsek > 0.5f && !amcSimsekVardi)
            {
                amcKesintiBas = simdi + 0.22f;
                amgDipBas = simdi + 0.3f;
            }
            amcSimsekVardi = simsek > 0.5f;
            float flas = 0.15f * simsek;
            if (Mathf.Abs(flas - amcFlasYazilan) > 0.002f) { amcFlasYazilan = flas; amcFlas.style.opacity = flas; }
            float kesinti = AmgDip(simdi - amcKesintiBas);

            AmcPusYaz(simdi, dt);
            AmcSavur(amcKar, amcKar.Count, simdi, AmcIceriKar ? amgKarSev * 0.9f : 0f, 17, false, 0.014f);   // u400: içeride kar yok
            float ruzgar = amgRuzgarSev < 0.3f ? 0f : esinti * Mathf.InverseLerp(0.25f, 0.8f, amgRuzgarSev);
            // u400: yağışta içeri bir şey savrulmaz; kuru rüzgârda en çok AmcYaprakEnCok yaprak / kâğıt, eşiğin hemen önünde
            ruzgar *= 1f - Mathf.Clamp01(Mathf.Max(amgYagmurSev, amgKarSev) / 0.15f);
            int yaprak = Mathf.Min(AmcYaprakEnCok, Mathf.CeilToInt(amcYaprak.Count * Mathf.InverseLerp(0.25f, 0.9f, amgRuzgarSev)));
            AmcSavur(amcYaprak, yaprak, simdi, ruzgar * 0.95f, 41, true, 0.06f);
            AmcDamlaYaz(simdi);
            AmcIcYaz(simdi, dt, kesinti);
        }

        /// <summary>Pus: üç büyük yumuşak leke odanın alt yarısında rüzgâr yönünde (sola) ağır ağır sürüklenir; rengi ve gücü havadan.</summary>
        void AmcPusYaz(float simdi, float dt)
        {
            amcPusYol += dt * (0.006f + 0.035f * amgRuzgarSev);
            bool gorunur = amgSisSev > 0.004f;
            for (int i = 0; i < amcPus.Count; i++)
            {
                var e = amcPus[i];
                if (!gorunur) { AmcGizle(e); continue; }
                float f = AmgKarma(i + 5, 12.9898f);
                float x = Mathf.Repeat(f + 0.37f * i - amcPusYol * (0.7f + 0.6f * f), 1f);
                e.style.translate = new Translate(x * (amgDg + amcPusEn) - amcPusEn, amgDy * 0.02f * Mathf.Sin(simdi * 0.11f + i * 2.1f));
                e.style.unityBackgroundImageTintColor = amgSisRenk;
                // kenarlarda (girerken / çıkarken) söner; ortada menü sütununun arkasında zaten kısık
                e.style.opacity = amgSisSev * 0.30f * Mathf.Clamp01(Mathf.Min(x, 1f - x) * 5f) * (0.8f + 0.2f * Mathf.Sin(simdi * 0.23f + i));
            }
        }

        /// <summary>
        /// Kepenk aralığından içeri savrulanlar (kar tanesi ya da yaprak / kâğıt): eşikten girer, rüzgârla sola ve kameraya doğru
        /// odanın içine uçar, yavaşlar, zemine konar ve söner. Yol zamandan hesaplanır (durum yok). boyM: tanenin boyu (m).
        /// </summary>
        void AmcSavur(List<VisualElement> liste, int gorunen, float simdi, float guc, int tohum, bool takla, float boyM)
        {
            for (int i = 0; i < liste.Count; i++)
            {
                var e = liste[i];
                if (guc <= 0.001f || i >= gorunen) { AmcGizle(e); continue; }
                float fx = AmgKarma(i + tohum, 12.9898f), fy = AmgKarma(i + tohum, 78.233f), fz = AmgKarma(i + tohum, 37.719f);
                float sure = takla ? 3.2f + 3.2f * fz : 5f + 4f * fz;
                float u = Mathf.Repeat(simdi / sure + fy * 3.7f, 1f);
                float yol = 1f - (1f - u) * (1f - u);                  // hızlı girer, yavaşlar
                // odanın içine kaç metre. u400: yaprak / kâğıt eşiğin hemen önünde kalır (0,35–1,25 m; eskiden 1,2–5,6 m)
                float uzak = takla ? 0.35f + 0.9f * fx : 1.2f + 4.4f * fx;
                float wx = Mathf.Lerp(0.4f, 2.05f, fy) - (0.25f + 0.55f * fz) * uzak * yol + 0.12f * Mathf.Sin(simdi * 1.1f + i);
                float wy = -0.1f - uzak * yol;
                float wz = takla
                    ? 0.02f + 0.09f * Mathf.Abs(Mathf.Sin(u * 13f + i)) * (1f - u)             // zeminde seker
                    : 0.015f + (0.15f + 0.7f * fz) * (1f - u) * (1f - u) + 0.03f * Mathf.Sin(u * 9f + i) * (1f - u);   // süzülerek iner
                if (!AmcIzdusum(wx, wy, wz, out float iu, out float iv, out float t)) { AmcGizle(e); continue; }
                float olcek = Mathf.Clamp(boyM * amgDg / (amcTw * t) / (takla ? 8f : 3f), 0.5f, 4f);
                e.style.translate = new Translate(iu * amgDg, iv * amgDy);
                e.style.scale = new Scale(new Vector3(olcek, olcek, 1f));
                if (takla) e.style.rotate = new Rotate(new Angle(simdi * (150f + 220f * fx) * (1f - 0.7f * u) + i * 55f, AngleUnit.Degree));
                e.style.opacity = guc * Mathf.Clamp01(u * 6f) * (1f - Mathf.SmoothStep(0.7f, 1f, u)) * (takla ? 1f : 0.55f + 0.45f * fx);
            }
        }

        /// <summary>Yağmur: tavandan damlayan su. Damla hızlanarak düşer, zeminde halka açılır; altında ıslak leke durur (parlar).</summary>
        void AmcDamlaYaz(float simdi)
        {
            // u400: kapalı (AmcTavanDamlasi). Öğeler saydam kurulur (USS: opacity 0) ve hiç yazılmaz.
            if (!AmcTavanDamlasi) return;
            int gorunen = amgYagmurSev < 0.3f ? 0 : (amgYagmurSev > 0.8f ? amcDamla.Count : amcDamla.Count - 1);
            float guc = Mathf.Clamp01(amgYagmurSev / 0.5f);
            for (int i = 0; i < amcDamla.Count; i++)
            {
                var d = amcDamla[i];
                var h = amcHalka[i];
                var l = amcLeke[i];
                if (i >= gorunen) { AmcGizle(d); AmcGizle(h); AmcGizle(l); continue; }
                var yer = AmcDamlaYer[i];
                l.style.opacity = guc * (0.30f + 0.06f * Mathf.Sin(simdi * 1.7f + i * 2f));
                float sure = 2.3f + 1.5f * AmgKarma(i + 9, 12.9898f);
                float faz = Mathf.Repeat(simdi / sure + 0.37f * i, 1f) * sure;   // sn
                if (faz < AmcDusme)
                {
                    AmcGizle(h);
                    float z = AmcTavan - 0.5f * 9.8f * faz * faz;
                    if (!AmcIzdusum(yer.x, yer.y, Mathf.Max(0f, z), out float u, out float v, out float t)) { AmcGizle(d); continue; }
                    float olcek = Mathf.Clamp(0.012f * amgDg / (amcTw * t) / 2f, 0.6f, 3f);
                    d.style.translate = new Translate(u * amgDg - 1f, v * amgDy - 5f - 5f * olcek);   // alt ucu noktada (ölçek ortadan)
                    d.style.scale = new Scale(new Vector3(olcek, olcek, 1f));
                    d.style.opacity = guc * 0.75f;
                }
                else
                {
                    AmcGizle(d);
                    float q = (faz - AmcDusme) / 0.75f;
                    if (q >= 1f || !AmcIzdusum(yer.x, yer.y, 0f, out float u, out float v, out float t)) { AmcGizle(h); continue; }
                    float en = (0.06f + 0.34f * q) * amgDg / (amcTw * t);   // halkanın çapı (px)
                    h.style.translate = new Translate(u * amgDg - 10f, v * amgDy - 10f);
                    h.style.scale = new Scale(new Vector3(en / 20f, en / 20f * amcKz / t, 1f));
                    h.style.opacity = guc * 0.6f * (1f - q) * (1f - q);
                }
            }
        }

        /// <summary>İç hayat: lamba ve ampul parıltıları, dizüstü, akü / şarj ışıkları, fincanın buharı, pervane.</summary>
        void AmcIcYaz(float simdi, float dt, float kesinti)
        {
            // masa lambası: yavaş nefes ve çok hafif titreme; şimşekten sonra bir an kırpışır
            // u254: lamba tıklanıp söndürülünce parıltısı da söner; yanıkken biraz daha belirgin (ışığı daha etkili)
            float lambaYanik = 1f - AmkKonum("lamba");   // dil:yok
            amcLamba.style.opacity = (0.22f + 0.04f * Mathf.Sin(simdi * 0.8f) + 0.03f * (Mathf.PerlinNoise(simdi * 6f, 1.3f) - 0.5f)) * kesinti * lambaYanik;
            // tavandaki ampul: rüzgârda salınır; duvardaki / masadaki ışık havuzu ters yöne kayar
            float genlik = amcAmpulPm * (0.006f + 0.05f * amgRuzgarSev);
            float salinim = Mathf.Sin(simdi * 1.25f) * genlik + Mathf.Sin(simdi * 2.9f + 1f) * genlik * 0.25f;
            amcAmpul.style.translate = new Translate(salinim, 0f);
            amcAmpul.style.opacity = 0.16f * kesinti;
            amcHavuz.style.translate = new Translate(-salinim * 3f, 0f);
            amcHavuz.style.opacity = (0.055f + 0.012f * Mathf.Sin(simdi * 0.6f + 1f)) * kesinti;
            // dizüstü: ekrandaki sayfa değiştikçe ışığı değişir
            if (simdi >= amcEkranSonraki)
            {
                amcEkranSonraki = simdi + 2.5f + (float)amgRastgele.NextDouble() * 4f;
                amcEkranHedef = 0.55f + (float)amgRastgele.NextDouble() * 0.7f;
            }
            amcEkranSev = Mathf.MoveTowards(amcEkranSev, amcEkranHedef, dt * 2.5f);
            // u254: dizüstü kapanınca ekranın ışığı da söner
            amcEkran.style.opacity = Mathf.Max(0f, 0.11f * amcEkranSev + 0.015f * Mathf.Sin(simdi * 7f)) * (1f - AmkKonum("dizustu"));   // dil:yok
            // akü şarjda: ışıkları yanıp söner (1,6 sn); şarj aleti yavaşça nefes alır. Yeni render'da akünün yalnız dördüncü
            // gösterge ışığı yanıp söner (LCD'deki sıradaki hücreyle aynı tempo: 1,2 sn; UiAnaMenuEsya.cs)
            // Şarj dolunca (AnaMenuDetay.SarjDolu; UiAnaMenuDetay.cs) yanıp sönme ve nefes durur: yeşil ışıklar sabit yanar.
            bool dolu = AnaMenuDetay.SarjDolu;
            amcAku.style.opacity = amcYeniIsiklar ? (dolu || Mathf.Repeat(simdi, 1.2f) < 0.6f ? 0.85f : 0f) : (dolu || Mathf.Repeat(simdi, 1.6f) < 0.8f ? 0.42f : 0.08f);
            amcSarj.style.opacity = dolu ? 0.30f : 0.14f + 0.22f * (0.5f + 0.5f * Mathf.Sin(simdi * 2.1f));
            if (amcYeniIsiklar)
            {
                // güç istasyonu: düğmenin yeşil ışığı (şarj olurken ağır ağır nefes alır, dolunca sabit) ve ekranın serin ışıması;
                // çoklu prizin anahtarı (şimşekten sonra kırpışır); sayacın darbe ışığı 1,5 sn'de bir kısa çakar
                amcIstasyon.style.opacity = dolu ? 0.36f : 0.27f + 0.11f * Mathf.Sin(simdi * 2.6f);
                amcLcd.style.opacity = 0.10f + 0.02f * Mathf.Sin(simdi * 0.9f + 1f);
                amcPriz.style.opacity = 0.30f * kesinti;
                amcSayac.style.opacity = Mathf.Repeat(simdi, 1.5f) < 0.12f ? 0.9f : 0f;
            }
            // fincandan buhar: küçük lekeler yükselir, büyür, söner (soğukta ve karda daha belirgin)
            float buhar = amgHava == WeatherKind.Soguk || amgHava == WeatherKind.Karli ? 0.22f : 0.13f;
            for (int i = 0; i < amcBuhar.Count; i++)
            {
                var e = amcBuhar[i];
                float u = Mathf.Repeat(simdi / 3.4f + i / (float)amcBuhar.Count, 1f);
                if (!AmcIzdusum(AmcFincan.x + 0.012f * Mathf.Sin(u * 5f + i * 2f), AmcFincan.y, AmcFincan.z + 0.03f + 0.17f * u, out float iu, out float iv, out float t))
                { AmcGizle(e); continue; }
                float boy = (0.035f + 0.05f * u) * amgDg / (amcTw * t);   // px
                e.style.translate = new Translate(iu * amgDg - 8f, iv * amgDy - 8f);
                e.style.scale = new Scale(new Vector3(boy / 16f, boy / 16f, 1f));
                e.style.opacity = buhar * Mathf.Sin(Mathf.PI * u);
            }
            // pervane: karanlıkta, yağışsız ve ılık havada masa lambasının çevresinde düzensiz döner
            bool karanlik = amgDonem == AnaMenuIsik.Donem.Aksam || amgDonem == AnaMenuIsik.Donem.Gece;
            bool ilik = amgHava == WeatherKind.Gunesli || amgHava == WeatherKind.Sicak || amgHava == WeatherKind.Bulutlu;
            amcPervaneSev = Mathf.MoveTowards(amcPervaneSev, karanlik && ilik ? 1f : 0f, dt * 0.5f);
            if (amcPervaneSev <= 0.001f) { AmcGizle(amcPervane); return; }
            float px = AmcMasaLambasi.x + 0.10f * Mathf.Sin(simdi * 2.3f) + 0.05f * Mathf.Sin(simdi * 5.1f + 1f);
            float py = AmcMasaLambasi.y + 0.08f * Mathf.Cos(simdi * 1.7f);
            float pz = AmcMasaLambasi.z + 0.02f + 0.07f * Mathf.Sin(simdi * 3.1f + 2f) + 0.03f * Mathf.Sin(simdi * 7.3f);
            if (!AmcIzdusum(px, py, pz, out float mu, out float mv, out _)) { AmcGizle(amcPervane); return; }
            amcPervane.style.translate = new Translate(mu * amgDg, mv * amgDy);
            amcPervane.style.opacity = amcPervaneSev * (0.45f + 0.35f * Mathf.Sin(simdi * 23f));
        }
    }
}
