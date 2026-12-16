using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesinde delikli panoya asılı, tıklanınca sallanan bir alet (aletler.json; Tools/Blender/ayarlar_sahne.py >
    /// "asılı aletler ve alet kutusu"). dosya: katman (dosya.png: alet ve panoya düşen gölgesi, saydam) ve yama (dosya_yok.png:
    /// aletsiz pano, opak); x0..y1 ikisinin de yeri, tx0..ty1 tıklama alanı, px / py kanca (dönme noktası); hepsi resimde 0–1
    /// (x sağa, y aşağı). boy: aletin kancanın altındaki boyu (metre; sarkacın frekansı), tur: ses (metal / plastik / yumusak),
    /// grup: aynı gruptakiler (anahtar takımı) tıklanınca birbirini hafifçe iter.
    /// </summary>
    [Serializable]
    public class AyhAlet
    {
        public string kod, tur, grup, dosya;
        public float x0, y0, x1, y1, tx0, ty0, tx1, ty1, px, py, boy;
        public bool Gecerli => !string.IsNullOrEmpty(dosya) && x1 > x0 && y1 > y0 && tx1 > tx0 && ty1 > ty0;
    }

    /// <summary>
    /// Tezgâhtaki kırmızı alet çantası: kareler (kutu_&lt;k&gt;.png; kapak acilar[k] derece açık, kare 0 kapalı) x0..y1'de; tx0..ty1
    /// kapalıyken, ax0..ay1 açıkken tıklama alanı.
    /// </summary>
    [Serializable]
    public class AyhKutu
    {
        public float x0, y0, x1, y1, tx0, ty0, tx1, ty1, ax0, ay0, ax1, ay1;
        public int kare;
        public float[] acilar;
        public bool Gecerli => kare >= 2 && x1 > x0 && y1 > y0 && tx1 > tx0 && ty1 > ty0;
    }

    /// <summary>aletler.json (Resources/UI/Ayarlar/ ya da toon render'da UI/AyarlarToon/). genislik / yukseklik: resmin çizildiği boy.</summary>
    [Serializable]
    public class AyhDosya
    {
        public int surum, genislik, yukseklik;
        public AyhAlet[] aletler;
        public AyhKutu kutu;

        /// <summary>Gösterilen render'ın klasöründen okur; dosya yoksa ya da okunamazsa null (aletler sallanmaz, çanta açılmaz).</summary>
        public static AyhDosya Yukle()
        {
            var ta = Resources.Load<TextAsset>(AyarlarSahneGorselleri.Onek + "aletler");
            if (ta == null) return null;
            try { return JsonUtility.FromJson<AyhDosya>(ta.text); }
            catch (Exception) { return null; }
        }
    }

    /// <summary>
    /// Ayarlar sahnesinin (atölye köşesi) tıklanan aletleri (UiAyarlarSahne.cs > AysKur çağırır: AyhKur).
    ///  • Delikli panolardaki asılı aletler (iki pense ve kargaburun, iki anahtar takımı, kablo kangalı, şerit metre, iş
    ///    eldiveni): tıklanınca kancasında sallanır (sönümlü sarkaç; frekans aletin boyundan, tıklanan yanın tersine itilir,
    ///    sallanırken yeniden tıklanırsa üstüne biner). Anahtar takımında komşu anahtarlar da biraz gecikmeyle ve daha az sallanır.
    ///    Ses: metal tıkırtısı ya da panoya hafif vuruş (AyarlarSesleri). Her alet gölgesiyle birlikte ayrı bir saydam katmandır;
    ///    altında aletin sahnedeki yerini kapatan aletsiz pano yaması durur (ikisi de hep görünür: sallanmaya başlarken sıçrama
    ///    olmaz). Önce bütün yamalar, sonra bütün katmanlar: sallanan alet komşusunun yamasının altında kalmaz.
    ///  • Tezgâhtaki kırmızı alet çantası: tıklanınca kapağı açılır (yavaşlayarak, dayanağa vurup biraz geri seker; menteşe
    ///    gıcırtısı + tık), açıkken yine tıklanınca kapanır (hızlanarak düşer, tok "klak" ve küçük sekme). Kareler önceden render
    ///    (kutu_&lt;k&gt;.png); kapalı ve duruyorken kare gösterilmez (sahnenin kendisi).
    /// Resimler ve yerleri aletler.json'dan; dosya yoksa ya da sahnenin boyuyla tutmuyorsa hiçbiri kurulmaz (ekran eskisi gibi).
    /// Katmanlar render'ın kabında (toon'da fırça filtresinin içinde), tıklama alanları tuvalin ilk çocukları: defter, sekme
    /// düğmeleri, nesnelerin tıklama alanları ve üst satır sonra eklenir, onların tıklamasını engellemez. Canlılık katmanları
    /// (UiAyarlarCanli.cs) da sonra kurulur: karartma ve ton aletlerin de üstüne düşer. Grafik kalitesi Düşük'ken adımların yarısı atlanır.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>
        /// Sarkaç: tıklanan aletin ilk genliği (derece; yumuşaklarda daha az), en büyük açı, komşu anahtara geçen pay (her sıra
        /// uzaklıkta çarpılır), komşuya gecikme (sn). Sönüm süresi (genlik bu sürede 1/e'ye iner) alette: sert 0,85, yumuşak 0,55.
        /// </summary>
        const float AyhGenlik = 7f, AyhGenlikYumusak = 4.5f, AyhEnCok = 15f, AyhKomsu = 0.4f, AyhGecikme = 0.08f;

        /// <summary>Bir aletin öğeleri ve sarkacı: aci (derece; artı saat yönü), hiz (derece / sn), bekleyen itiş (itisZamani &lt; 0: yok).</summary>
        class AyhAletEl
        {
            public AyhAlet a;
            public VisualElement yama, katman, tik;
            public float aci, hiz, itisZamani = -1f, itisHiz, frekans, sonum, genlik, yazilan;
            public int grupSira = -1;
        }

        readonly List<AyhAletEl> ayhAletler = new List<AyhAletEl>();
        readonly List<VisualElement> ayhKutuKare = new List<VisualElement>();
        AyhKutu ayhKutu;
        VisualElement ayhKutuTik;
        System.Random ayhRastgele;
        /// <summary>Çanta: hedef durumu (açık mı), son tıklamanın zamanı ve o andaki açıklığı (0 kapalı – 1 açık), gösterilen kare (-1: yok).</summary>
        bool ayhKutuAcik, ayhKutuTikAcik;
        float ayhKutuBas = -10f, ayhKutuBasP, ayhSon;
        int ayhKutuGosterilen = -1;
        bool ayhAcik, ayhAtla;

        /// <summary>
        /// AysKur'dan (ışık yamalarından sonra, canlılık katmanlarından ve defterden önce). resimKap: render'ın kabı (orijinalde
        /// tuval, toon'da fırça filtreli resim öğesi); katmanlar oraya, tıklama alanları tuvale.
        /// </summary>
        void AyhKur(VisualElement resimKap)
        {
            AyhSifirla();
            if (aysKok == null || aysTuval == null || aysYer == null || resimKap == null) return;
            var dosya = AyhDosya.Yukle();
            if (dosya == null) return;
            // resimler başka boyda çizilmiş bir sahneye ait: yerleri tutmaz
            if (dosya.genislik > 0 && aysYer.genislik > 0 && (dosya.genislik != aysYer.genislik || dosya.yukseklik != aysYer.yukseklik)) return;
            ayhRastgele = new System.Random();
            string onek = AyarlarSahneGorselleri.Onek;

            // 1) alet çantasının kareleri (hepsi varsa; hepsi gizli başlar)
            if (dosya.kutu != null && dosya.kutu.Gecerli)
            {
                var kareDokular = new List<Texture2D>();
                for (int k = 0; k < dosya.kutu.kare; k++)
                {
                    var kd = Resources.Load<Texture2D>(onek + "kutu_" + k);
                    if (kd == null) { kareDokular.Clear(); break; }
                    kareDokular.Add(kd);
                }
                if (kareDokular.Count >= 2)
                {
                    ayhKutu = dosya.kutu;
                    foreach (var kd2 in kareDokular)
                    {
                        var ke = U.Gecirgen(resimKap, "ayh-katman");
                        ke.style.backgroundImage = new StyleBackground(kd2);
                        KsYuzdeYer(ke, ayhKutu.x0, ayhKutu.y0, ayhKutu.x1, ayhKutu.y1);
                        ke.style.display = DisplayStyle.None;
                        ayhKutuKare.Add(ke);
                    }
                }
            }

            // 2) asılı aletler: katmanı ve yaması olanlar
            if (dosya.aletler != null)
            {
                var yamaDoku = new List<Texture2D>();
                var katmanDoku = new List<Texture2D>();
                foreach (var a in dosya.aletler)
                {
                    if (a == null || !a.Gecerli) continue;
                    var kt = Resources.Load<Texture2D>(onek + a.dosya);
                    var yt = Resources.Load<Texture2D>(onek + a.dosya + "_yok");
                    if (kt == null || yt == null) continue;
                    bool yumusak = a.tur == "yumusak";
                    // çubuk sarkaç: f = √(3g / 2L) / 2π (L: aletin kancanın altındaki boyu); pense ~1,6 Hz, kablo kangalı ~1,1 Hz
                    float boy = Mathf.Max(0.04f, a.boy);
                    ayhAletler.Add(new AyhAletEl
                    {
                        a = a,
                        frekans = Mathf.Clamp(Mathf.Sqrt(1.5f * 9.81f / boy) / (2f * Mathf.PI), 0.8f, 2.2f),
                        sonum = yumusak ? 0.55f : 0.85f,
                        genlik = yumusak ? AyhGenlikYumusak : AyhGenlik,
                    });
                    yamaDoku.Add(yt);
                    katmanDoku.Add(kt);
                }
                // önce bütün yamalar, sonra bütün katmanlar (sallanan alet komşusunun yamasının altında kalmasın)
                for (int i = 0; i < ayhAletler.Count; i++)
                {
                    var el = ayhAletler[i];
                    el.yama = U.Gecirgen(resimKap, "ayh-katman");
                    el.yama.style.backgroundImage = new StyleBackground(yamaDoku[i]);
                    KsYuzdeYer(el.yama, el.a.x0, el.a.y0, el.a.x1, el.a.y1);
                }
                for (int i = 0; i < ayhAletler.Count; i++)
                {
                    var el = ayhAletler[i];
                    var a = el.a;
                    el.katman = U.Gecirgen(resimKap, "ayh-katman");
                    el.katman.style.backgroundImage = new StyleBackground(katmanDoku[i]);
                    KsYuzdeYer(el.katman, a.x0, a.y0, a.x1, a.y1);
                    // dönme noktası kanca: katmanın içinde yüzdeyle (tuvalle birlikte ölçeklenir)
                    float ox = (a.px - a.x0) / Mathf.Max(1e-5f, a.x1 - a.x0), oy = (a.py - a.y0) / Mathf.Max(1e-5f, a.y1 - a.y0);
                    el.katman.style.transformOrigin = new TransformOrigin(Length.Percent(ox * 100f), Length.Percent(oy * 100f), 0f);
                }
                // anahtar takımında soldan sıra (komşu itişi için)
                foreach (var el in ayhAletler)
                {
                    if (string.IsNullOrEmpty(el.a.grup)) continue;
                    int sira = 0;
                    foreach (var o in ayhAletler)
                        if (o != el && o.a.grup == el.a.grup && o.a.px < el.a.px) sira++;
                    el.grupSira = sira;
                }
            }
            if (ayhAletler.Count == 0 && ayhKutu == null) return;

            // 3) tıklama alanları: tuvalin ilk çocukları (sekme düğmeleri, nesneler, defter ve üst satır sonra eklenir: üstte kalır)
            var imlec = new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });
            for (int i = 0; i < ayhAletler.Count; i++)
            {
                var el = ayhAletler[i];
                var alan = U.El(aysTuval, "ayh-tik");
                KsYuzdeYer(alan, el.a.tx0, el.a.ty0, el.a.tx1, el.a.ty1);
                alan.style.cursor = imlec;
                el.tik = alan;
                int sira = i;
                alan.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0) return;
                    float en = alan.layout.width;
                    AyhAletTikla(sira, en > 1f ? ev.localPosition.x / en : 0.5f);
                    ev.StopPropagation();
                });
            }
            if (ayhKutu != null)
            {
                ayhKutuTik = U.El(aysTuval, "ayh-tik");
                ayhKutuTik.style.cursor = imlec;
                AyhKutuTikYer(false);
                ayhKutuTik.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0) return;
                    AyhKutuTikla();
                    ev.StopPropagation();
                });
            }
            aysKok.schedule.Execute(AyhCanlandir).Every(ScAdimMs);
        }

        /// <summary>AyhKur'un başında: önceki kurulumun öğeleri ekranla birlikte gitti; çanta kapalı başlar.</summary>
        void AyhSifirla()
        {
            ayhAletler.Clear();
            ayhKutuKare.Clear();
            ayhKutu = null;
            ayhKutuTik = null;
            ayhRastgele = null;
            ayhKutuAcik = ayhKutuTikAcik = ayhAcik = ayhAtla = false;
            ayhKutuBas = -10f;
            ayhKutuBasP = ayhSon = 0f;
            ayhKutuGosterilen = -1;
        }

        /// <summary>Her ~33 ms; yalnız Ayarlar ekranı açıkken iş yapar. Duran alet ve kapalı çantada hiçbir şey yazılmaz.</summary>
        void AyhCanlandir()
        {
            if (aysKok == null || (ayhAletler.Count == 0 && ayhKutu == null)) return;
            if (anaEkran != AnaEkran.Ayarlar) { ayhAcik = false; return; }
            float simdi = Time.unscaledTime;
            if (!ayhAcik) { ayhAcik = true; ayhSon = simdi; }
            ayhAtla = !ayhAtla;
            if (ScDusuk && ayhAtla) return;
            float dt = Mathf.Clamp(simdi - ayhSon, 0f, 0.1f);
            ayhSon = simdi;
            AyhAletleriYaz(simdi, dt);
            AyhKutuYaz(simdi);
        }

        /// <summary>
        /// Bir alete tıklandı (yer: tıklamanın alandaki yatay yeri, 0 sol – 1 sağ): alet tıklanan yanın tersine itilir (ortaya
        /// yakınsa rastgele yöne; arayüzde artı açı saat yönü, kanca üstte: soldan itilen alet sağa = eksi açı). İtiş açısal hız
        /// olarak eklenir (ilk genlik ≈ hız / açısal frekans): sallanırken yeniden tıklanırsa üstüne biner. Anahtar takımında
        /// iki sıra komşuya kadar gecikmeyle ve azalarak aynı yöne.
        /// </summary>
        void AyhAletTikla(int sira, float yer)
        {
            if (sira < 0 || sira >= ayhAletler.Count || ayhRastgele == null) return;
            var t = ayhAletler[sira];
            float yon = yer < 0.4f ? -1f : yer > 0.6f ? 1f : (ayhRastgele.NextDouble() < 0.5 ? -1f : 1f);
            float simdi = Time.unscaledTime;
            float guc = 0.85f + 0.3f * (float)ayhRastgele.NextDouble();
            for (int i = 0; i < ayhAletler.Count; i++)
            {
                var o = ayhAletler[i];
                int uzak;
                if (i == sira) uzak = 0;
                else if (!string.IsNullOrEmpty(t.a.grup) && o.a.grup == t.a.grup && t.grupSira >= 0 && o.grupSira >= 0) uzak = Mathf.Abs(o.grupSira - t.grupSira);
                else continue;
                if (uzak > 2) continue;
                float w = 2f * Mathf.PI * o.frekans;
                o.itisHiz = yon * guc * o.genlik * w * Mathf.Pow(AyhKomsu, uzak);
                o.itisZamani = simdi + AyhGecikme * uzak;
            }
            string ses = t.a.tur == "yumusak" ? "alet_yumusak" : t.a.tur == "plastik" ? "alet_plastik" : "alet_metal";
            AyarlarSesleri.Cal(ses, 0.75f + 0.25f * Mathf.InverseLerp(0.85f, 1.15f, guc));
        }

        /// <summary>
        /// Her adımda: aletlerin sönümlü sarkacı (θ'' = −w²θ − (2 / τ)θ'). Bekleyen itiş zamanı gelince hıza eklenir; açı ve hız çok
        /// küçülünce alet tam durur (0: render'daki duruşu). Uzun adım küçük alt adımlara bölünür.
        /// </summary>
        void AyhAletleriYaz(float simdi, float dt)
        {
            foreach (var el in ayhAletler)
            {
                if (el.itisZamani >= 0f && simdi >= el.itisZamani)
                {
                    float sinir = AyhEnCok * 2f * Mathf.PI * el.frekans;
                    el.hiz = Mathf.Clamp(el.hiz + el.itisHiz, -sinir, sinir);
                    el.itisZamani = -1f;
                }
                if (el.hiz == 0f && el.aci == 0f) continue;
                float w = 2f * Mathf.PI * el.frekans;
                float kalan = dt;
                while (kalan > 1e-5f)
                {
                    float h = Mathf.Min(kalan, 0.016f);
                    kalan -= h;
                    el.hiz += (-w * w * el.aci - 2f / el.sonum * el.hiz) * h;
                    el.aci += el.hiz * h;
                }
                el.aci = Mathf.Clamp(el.aci, -AyhEnCok, AyhEnCok);
                if (Mathf.Abs(el.aci) < 0.03f && Mathf.Abs(el.hiz) < 0.6f && el.itisZamani < 0f) { el.aci = 0f; el.hiz = 0f; }
                if (Mathf.Abs(el.aci - el.yazilan) > 0.01f || (el.aci == 0f && el.yazilan != 0f))
                {
                    el.katman.style.rotate = new Rotate(new Angle(el.aci, AngleUnit.Degree));
                    el.yazilan = el.aci;
                }
            }
        }

        /// <summary>
        /// Çantanın o anki açıklığı (0 kapalı – 1 açık; son tıklamadan beri geçen süreden). Açılış (u253): 0,03 + 0,24 sn yavaşlayarak
        /// (kapalıdan 0,27 sn), dayanağa vurup 0,13 sn'de biraz geri seker. Kapanış: hızlanarak düşer (açıktan 0,22 sn), 0,10 sn'lik
        /// küçük sekme. bitti: hareket bitti (kapalıysa kare gösterilmez).
        /// </summary>
        float AyhKutuP(float simdi, out bool bitti)
        {
            float t = simdi - ayhKutuBas, p0 = ayhKutuBasP;
            bitti = false;
            if (ayhKutuAcik)
            {
                float ta = 0.03f + 0.24f * (1f - p0);   // u253: 0,43 → 0,27 sn (yavaştı)
                if (t < ta) { float u = t / ta; return p0 + (1f - p0) * (1f - (1f - u) * (1f - u)); }
                t -= ta;
                if (t < 0.13f) return 1f - 0.10f * Mathf.Sin(Mathf.PI * t / 0.13f);
                bitti = true;
                return 1f;
            }
            float tk = Mathf.Max(0.05f, 0.22f * Mathf.Sqrt(p0));   // u253: 0,30 → 0,22 sn
            if (t < tk) { float u = t / tk; return p0 * (1f - u * u); }
            t -= tk;
            if (t < 0.10f && p0 > 0.3f) return 0.07f * Mathf.Sin(Mathf.PI * t / 0.10f);
            bitti = true;
            return 0f;
        }

        /// <summary>Çantaya tıklandı: hareketin o anki yerinden öbür yöne döner (açılırken tıklanırsa oradan kapanır), sesi çalar.</summary>
        void AyhKutuTikla()
        {
            if (ayhKutu == null) return;
            float simdi = Time.unscaledTime;
            ayhKutuBasP = Mathf.Clamp01(AyhKutuP(simdi, out _));
            ayhKutuAcik = !ayhKutuAcik;
            ayhKutuBas = simdi;
            AyarlarSesleri.Cal(ayhKutuAcik ? "kutu_ac" : "kutu_kapa");
        }

        /// <summary>Çantanın karesi: açıklığa en yakın açıdaki kare görünür (yalnız değişince); kapalı ve duruyorken hiçbiri.</summary>
        void AyhKutuYaz(float simdi)
        {
            if (ayhKutu == null) return;
            float p = AyhKutuP(simdi, out bool bitti);
            int n = ayhKutuKare.Count, k = -1;
            if (ayhKutuAcik || !bitti)
            {
                var ac = ayhKutu.acilar;
                if (ac != null && ac.Length == n && ac[n - 1] > 0f)
                {
                    float hedef = Mathf.Clamp01(p) * ac[n - 1];
                    float enIyi = float.MaxValue;
                    for (int i = 0; i < n; i++)
                    {
                        float fark = Mathf.Abs(ac[i] - hedef);
                        if (fark < enIyi) { enIyi = fark; k = i; }
                    }
                }
                else k = Mathf.Clamp(Mathf.RoundToInt(Mathf.Clamp01(p) * (n - 1)), 0, n - 1);
            }
            if (k != ayhKutuGosterilen)
            {
                if (ayhKutuGosterilen >= 0 && ayhKutuGosterilen < n) ayhKutuKare[ayhKutuGosterilen].style.display = DisplayStyle.None;
                if (k >= 0) ayhKutuKare[k].style.display = DisplayStyle.Flex;
                ayhKutuGosterilen = k;
            }
            if ((k >= 0) != ayhKutuTikAcik) AyhKutuTikYer(k >= 0);
        }

        /// <summary>Çantanın tıklama alanı: kapalıyken çantanın kendisi, açıkken (ya da hareket ederken) kalkan kapakla birlikte.</summary>
        void AyhKutuTikYer(bool acik)
        {
            if (ayhKutuTik == null || ayhKutu == null) return;
            ayhKutuTikAcik = acik;
            var c = ayhKutu;
            if (acik && c.ax1 > c.ax0 && c.ay1 > c.ay0) KsYuzdeYer(ayhKutuTik, c.ax0, c.ay0, c.ax1, c.ay1);
            else KsYuzdeYer(ayhKutuTik, c.tx0, c.ty0, c.tx1, c.ty1);
        }
    }
}
