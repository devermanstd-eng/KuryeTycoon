using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ana menü garajında Blender'da oynatılmış kareleri gösterilen bir eşyanın yerleşimi (garaj_yerlesim.json &gt; canliKare &gt;
    /// kareler; Tools/Blender/ana_menu_garaj.py &gt; "garaj kareleri" yazar). kod: pedal (tur cark: kare + 1 duruş tam tur, durduğu
    /// duruşta kalır), zil (dizi: tekrar kez oynar), canta (anahtar: kapak açılır, yine tıklanınca kapanır). x0..y1: sıcak nokta;
    /// kx0..ky1: Canli/k_&lt;kod&gt;_&lt;i&gt;.png karelerinin yeri (0–1); ana / ikincil: şirket rengine boyanan katmanları var mı;
    /// varyantlar: hangi ışık varyantlarının kareleri var.
    /// </summary>
    [Serializable]
    public class AmkKayit
    {
        public string kod, tur, ses;
        public int kare, tekrar;
        public float fps, x0, y0, x1, y1, kx0, ky0, kx1, ky1;
        public bool ana, ikincil;
        public string[] varyantlar;
    }

    [Serializable]
    public class AmkVeri { public int surum; public AmkKayit[] kareler; }

    [Serializable]
    public class AmkYerlesimSarici { public AmkVeri canliKare; }

    /// <summary>
    /// Ana menü garajının kareli eşyaları (u253): bisikletin pedalı (çevrilince döner, yavaşlar ve durduğu yerde kalır; serbest
    /// makara tıkırtısı), zili (kol ve çan kımıldar, "çın çın") ve teslimat çantasının kapağı (fermuarı açılır / kapanır). Kurulum
    /// ekranındakiyle aynı yöntem: her duruş Blender'da ayrıca çizilmiştir (resim döndürülmez); kare yalnız değişen yerde opak
    /// (çantanın önündeki baskılar ve armalar örtülmez), ışık varyantlarının kareleri o anki yamanın saydamlığıyla üstte.
    /// Dosyaları yoksa o eşya yalnız sesini çalar (zil) ya da tıklanmaz (pedal, çanta).
    /// </summary>
    public partial class GameUI
    {
        class AmkDurum
        {
            public AmkKayit k;
            public VisualElement kok, sicak, vurgu;
            public readonly List<AmoSet> kareler = new List<AmoSet>();
            /// <summary>u259: dizüstünün lamba SÖNÜKKEN kareleri (k_dizustu_&lt;i&gt;_s; yalnız son kare çizilir, diğerleri null).
            /// Kareler lamba yanıkken çizildi: lamba sönükken kapalı dizüstü masayı yeniden lambayla aydınlatıyordu.</summary>
            public readonly List<AmoSet> sonuk = new List<AmoSet>();
            public AmoSet gosterilenSet;
            public readonly List<VisualElement> ana = new List<VisualElement>(), iki = new List<VisualElement>();
            public int gosterilen = -1;
            // durum: anahtar (acik, konum), dizi (oynuyor, bas), çark (aci, hiz)
            public bool acik, oynuyor;
            public float konum, bas = -10f, sonZaman, aci, hiz, sesBas = -10f, ustSev;
            public bool ust;
        }

        readonly List<AmkDurum> amkListe = new List<AmkDurum>();
        /// <summary>Pedalın son açısı: menüye dönülünce bıraktığın yerde durur (oturum boyunca).</summary>
        static float amkPedalAci;

        static AmkVeri AmkVeriYukle()
        {
            var ta = Resources.Load<TextAsset>(AnaMenuGaraj.Onek + "garaj_yerlesim");
            if (ta == null) return null;
            try
            {
                var s = JsonUtility.FromJson<AmkYerlesimSarici>(ta.text);
                return s != null && s.canliKare != null && s.canliKare.kareler != null ? s.canliKare : null;
            }
            catch (Exception ex)
            {
                Debug.LogWarning("Ana menü garajı: kareli eşyalar okunamadı: " + ex.Message);   // dil:yok
                return null;
            }
        }

        /// <summary>Kareli eşyanın zil kaydı var mı (varsa eski sıcak noktalı zil kurulmaz).</summary>
        bool AmkZilVar()
        {
            foreach (var d in amkListe) if (d.k.kod == "zil") return true;   // dil:yok
            return false;
        }

        /// <summary>AmoKur'dan: katmanların yeri 'yer' (tuvaldeki sıra). Döndürür: sonraki yer.</summary>
        int AmkKur(int yer)
        {
            amkListe.Clear();
            var veri = AmkVeriYukle();
            if (veri == null) return yer;
            foreach (var k in veri.kareler)
            {
                if (k == null || k.kare <= 0 || k.kx1 <= k.kx0 || k.ky1 <= k.ky0 || k.x1 <= k.x0 || k.y1 <= k.y0) continue;
                var d = new AmkDurum { k = k };
                d.kok = AmoTam(null);
                amgTuval.Insert(Mathf.Clamp(yer, 0, amgTuval.childCount), d.kok);
                yer = amgTuval.IndexOf(d.kok) + 1;
                bool hepsi = true;
                for (int i = 1; i <= k.kare; i++)
                {
                    string ad = "k_" + k.kod + "_" + i;
                    var t = AmoDoku(ad);
                    if (t == null) { hepsi = false; break; }
                    d.kareler.Add(AmkSetKur(d, k, ad, t));
                    var ts = AmoDoku(ad + "_s");
                    d.sonuk.Add(ts != null ? AmkSetKur(d, k, ad + "_s", ts) : null);
                    d.ana.Add(k.ana ? AmkKatman(d.kok, k, AmoDoku(ad + "_ana")) : null);
                    d.iki.Add(k.ikincil ? AmkKatman(d.kok, k, AmoDoku(ad + "_ikincil")) : null);
                }
                if (!hepsi)
                {
                    // kareler eksik: yalnız zil sesini çalsın (pedal / çanta tıklanmaz)
                    d.kok.RemoveFromHierarchy();
                    d.kareler.Clear(); d.sonuk.Clear(); d.ana.Clear(); d.iki.Clear();
                    if (k.kod != "zil") continue;   // dil:yok
                }
                if (k.kod == "pedal") d.aci = amkPedalAci;   // dil:yok
                // vurgu: zil / pedal ince halka, çanta ince çerçeve (renkleri soldurmaz)
                d.vurgu = U.Gecirgen(amgTuval, k.kod == "canta" ? "am-oy-yedek" : "am-oy-halka");   // dil:yok
                AmgYuzde(d.vurgu, k.x0, k.y0, k.x1, k.y1);
                var dd = d;
                d.sicak = AmoSicakKur(k.kod, k.x0, k.y0, k.x1, k.y1,
                    u => { dd.ust = u; if (dd.vurgu != null && dd.k.kod != "canta") dd.vurgu.EnableInClassList("acik", u); },   // dil:yok
                    (x, y) => AmkTikla(dd));
                amkListe.Add(d);
            }
            return yer;
        }

        static AmoSet AmkSetKur(AmkDurum d, AmkKayit k, string ad, Texture2D t)
        {
            var s = new AmoSet { ad = ad, kap = AmoTam(d.kok) };
            s.taban = U.Gecirgen(s.kap, "am-oy-katman");
            s.taban.style.backgroundImage = new StyleBackground(t);
            AmgYuzde(s.taban, k.kx0, k.ky0, k.kx1, k.ky1);
            s.vKap = AmoTam(s.kap);
            U.Goster(s.kap, false);
            return s;
        }

        static VisualElement AmkKatman(VisualElement ust, AmkKayit k, Texture2D t)
        {
            if (t == null) return null;
            var e = U.Gecirgen(ust, "am-oy-katman");
            e.style.backgroundImage = new StyleBackground(t);
            AmgYuzde(e, k.kx0, k.ky0, k.kx1, k.ky1);
            U.Goster(e, false);
            return e;
        }

        void AmkTikla(AmkDurum d)
        {
            float simdi = Time.unscaledTime;
            var k = d.k;
            switch (k.tur)
            {
                case "cark":
                    // pedal: bulunduğu açıdan itilir; dönerken yine tıklanırsa hızlanır (fizik: kurulumdaki KeCark* ile aynı)
                    if (d.kareler.Count == 0) return;
                    if (simdi - d.sesBas > 0.6f)
                    {
                        d.sesBas = simdi;
                        KurulumSesleri.CalPedal(Mathf.Min(KeCarkEnCokHiz, d.hiz + (KeCarkItme.x + KeCarkItme.y) * 0.5f), KeCarkSurtunme, KeCarkFren, KeCarkDurma);
                    }
                    d.hiz = Mathf.Min(KeCarkEnCokHiz, d.hiz + UnityEngine.Random.Range(KeCarkItme.x, KeCarkItme.y));
                    if (!d.oynuyor) d.sonZaman = simdi;
                    d.oynuyor = true;
                    break;
                case "anahtar":
                    if (d.kareler.Count == 0) return;
                    KurulumSesleri.Cal(d.acik ? k.ses + "_ac" : k.ses);   // kapanış ayrı ses (kurulumdaki gibi)
                    d.acik = !d.acik;
                    d.sonZaman = simdi;
                    break;
                default:   // dizi (zil): baştan oynar
                    if (simdi - d.sesBas < 0.35f) return;   // art arda tıklamada çan üst üste binmesin
                    d.sesBas = simdi;
                    KurulumSesleri.Cal(string.IsNullOrEmpty(k.ses) ? "zil" : k.ses);   // dil:yok
                    d.oynuyor = d.kareler.Count > 0;
                    d.bas = simdi;
                    break;
            }
        }

        /// <summary>AmoCanlandir'dan her kare.</summary>
        void AmkYaz(float simdi)
        {
            if (amkListe.Count == 0) return;
            Color anaR = amgBoyandi ? amgSonAna : AmgVarsayilanAna, ikiR = amgBoyandi ? amgSonIkinci : AmgVarsayilanIkinci;
            Color anaT = AmgTonla(KsTon(anaR), amgKatTon), ikiT = AmgTonla(KsTon(ikiR), amgKatTon);
            foreach (var d in amkListe)
            {
                var k = d.k;
                if (d.vurgu != null && k.kod == "canta")   // dil:yok
                {
                    d.ustSev = Mathf.MoveTowards(d.ustSev, d.ust ? 1f : 0f, 0.033f / 0.16f);
                    d.vurgu.style.opacity = 0.55f * d.ustSev;
                }
                if (d.kareler.Count == 0) continue;
                int n = d.kareler.Count;
                int goster = -1;
                if (k.tur == "anahtar")
                {
                    float dt = Mathf.Clamp(simdi - d.sonZaman, 0f, 0.1f);
                    d.sonZaman = simdi;
                    d.konum = Mathf.MoveTowards(d.konum, d.acik ? n : 0f, dt * Mathf.Max(1f, k.fps));
                    goster = Mathf.Clamp(Mathf.RoundToInt(d.konum) - 1, -1, n - 1);
                }
                else if (k.tur == "cark")
                {
                    int durus = n + 1;
                    float adim = 360f / durus;
                    if (d.oynuyor)
                    {
                        float dt = Mathf.Clamp(simdi - d.sonZaman, 0f, 0.1f);
                        d.sonZaman = simdi;
                        d.aci += d.hiz * dt;
                        d.hiz -= (d.hiz * KeCarkSurtunme + KeCarkFren) * dt;
                        if (d.hiz <= KeCarkDurma)
                        {
                            d.hiz = 0f;
                            d.oynuyor = false;
                            d.aci = Mathf.Ceil(d.aci / adim - 0.001f) * adim;   // ilerideki duruşa oturur
                        }
                        d.aci = Mathf.Repeat(d.aci, 360f);
                        amkPedalAci = d.aci;
                    }
                    goster = (Mathf.RoundToInt(d.aci / adim) % durus) - 1;   // duruş 0: taban (kare gizli)
                }
                else if (d.oynuyor)
                {
                    int tur = Mathf.Max(1, k.tekrar);
                    int donem = tur > 1 ? n + 1 : n;
                    int idx = Mathf.FloorToInt((simdi - d.bas) * Mathf.Max(1f, k.fps));
                    if (idx >= donem * tur) d.oynuyor = false;
                    else { int i = idx % donem; goster = i < n ? i : -1; }
                }
                // lamba sönükse (dizüstünün altındaki lamba karesi) dizüstünün sönük-lambalı karesi (varsa)
                bool lambaSonuk = d.sonuk.Count > 0 && AmkKonum("lamba") >= 0.5f;   // dil:yok
                AmkGoster(d, goster, lambaSonuk);
                if (goster >= 0)
                {
                    AmkSetVaryant(d.gosterilenSet, k);
                    if (d.ana[goster] != null) d.ana[goster].style.unityBackgroundImageTintColor = anaT;
                    if (d.iki[goster] != null) d.iki[goster].style.unityBackgroundImageTintColor = ikiT;
                }
            }
        }

        /// <summary>u254: anahtar türü eşyanın (lamba, dizüstü, çanta) ne kadar "çevrildiği": 0 ilk hali (lamba yanık, dizüstü açık),
        /// 1 öbür hali (lamba sönük, dizüstü kapalı). Eşya yoksa 0. Parıltılar ve telefon bildirimi buna bakar.</summary>
        float AmkKonum(string kod)
        {
            foreach (var d in amkListe)
                if (d.k.kod == kod && d.k.tur == "anahtar" && d.kareler.Count > 0)   // dil:yok
                    return Mathf.Clamp01(d.konum / d.kareler.Count);
            return 0f;
        }

        static void AmkGoster(AmkDurum d, int i, bool lambaSonuk = false)
        {
            var set = i >= 0 ? (lambaSonuk && i < d.sonuk.Count && d.sonuk[i] != null ? d.sonuk[i] : d.kareler[i]) : null;
            if (d.gosterilen == i && d.gosterilenSet == set) return;
            if (d.gosterilenSet != null) U.Goster(d.gosterilenSet.kap, false);
            if (d.gosterilen >= 0)
            {
                if (d.ana[d.gosterilen] != null) U.Goster(d.ana[d.gosterilen], false);
                if (d.iki[d.gosterilen] != null) U.Goster(d.iki[d.gosterilen], false);
            }
            d.gosterilen = i;
            d.gosterilenSet = set;
            if (i < 0) return;
            U.Goster(set.kap, true);
            if (d.ana[i] != null) U.Goster(d.ana[i], true);
            if (d.iki[i] != null) U.Goster(d.iki[i], true);
        }

        /// <summary>AmoSetVaryant'ın kareler için hali: yeri karelerin dikdörtgeni, varyant listesi kaydın kendisi.</summary>
        void AmkSetVaryant(AmoSet s, AmkKayit k)
        {
            if (s == null) return;
            foreach (var kv in s.vel) if (kv.Value != null) U.Goster(kv.Value, false);
            U.Goster(s.taban, true);
            if (k.varyantlar == null || k.varyantlar.Length == 0) return;
            for (int i = 0; i < amoYamaKod.Count; i++)
            {
                string kod = amoYamaKod[i];
                if (Array.IndexOf(k.varyantlar, kod) < 0) continue;
                if (!s.vel.TryGetValue(kod, out var el))
                {
                    var t = AmoDoku(s.ad + "_v_" + kod);
                    el = null;
                    if (t != null)
                    {
                        el = U.Gecirgen(s.vKap, "am-oy-katman");
                        el.style.backgroundImage = new StyleBackground(t);
                        AmgYuzde(el, k.kx0, k.ky0, k.kx1, k.ky1);
                    }
                    s.vel[kod] = el;
                    s.sira = "";
                }
                if (el == null) continue;
                U.Goster(el, true);
                el.style.opacity = amoYamaOp[i];
            }
            if (s.sira != amoYamaSira)
            {
                s.sira = amoYamaSira;
                foreach (var kod in amoYamaKod)
                    if (s.vel.TryGetValue(kod, out var el) && el != null) el.BringToFront();
            }
            AmoSetSizintiKes(s);   // 23.12: gündüz tabanı varyantın saydam kenarından sızmasın (UiAnaMenuEtkilesim.cs)
        }

        void AmkSifirla()
        {
            amkListe.Clear();
        }
    }
}
