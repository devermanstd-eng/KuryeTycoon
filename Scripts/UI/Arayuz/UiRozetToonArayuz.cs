using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u276: toon rozet panosunun arayüz eşyaları (görünüm RozetToon.uss sonundaki bölüm, resimler Resources/UI/ArayuzToon/:
    /// Tools/Blender/kurulum_form.py, KURYE_FORM_SADECE=esya). Puanın yıldız simgesi yerine altın jeton; "vurgu" düğmesinin satır
    /// içi oyun mavisi (VurguDugme) temizlenir: düğme sarı kargo etiketi (USS). Resimler yoksa hiçbir şey değişmez.
    /// u297: masadaki eşyalar: başlık sarı not bloğu, puan deri para tabağı, "Nasıl çalışır?" uzun termal fiş, Geri ataşlı kart,
    /// "Puanları geri al" silgi (onayda kırmızı kılıf), ana eylem araba anahtarlı sarı etiket (rp-silgi / rp-anahtar sınıfları).
    /// </summary>
    public partial class GameUI
    {
        /// <summary>u299: rozet / geliştirme odağındaki açıklama kartı termal fiş (RozetToon.uss u299). Kodun yazdığı satır içi
        /// renkler (vurgu düğmesinin oyun mavisi, açık yeşil "✓ Alındı", açık kırmızı "… puan daha gerekli") kâğıtta okunmuyordu:
        /// düğmede temizlenir (USS'teki sarı etiket görünür), yazılarda kâğıda uygun koyu tonlar.</summary>
        void RkToonOdakArayuz(VisualElement panel)
        {
            if (panel == null || Resources.Load<Texture2D>("UI/ArayuzToon/termal_fis") == null) return;
            // u307: rozet kartı (lacivert karton, yaldız çerçeve; rozet_kart.png) varsa o, yoksa termal fiş
            bool kart = Resources.Load<Texture2D>("UI/ArayuzToon/rozet_kart") != null;
            panel.AddToClassList(kart ? "rp-kart" : "rp-fis");
            panel.Query<Button>(className: "vurgu").ForEach(b =>
            {
                void Temizle()
                {
                    b.style.backgroundColor = StyleKeyword.Null;
                    b.style.color = StyleKeyword.Null;
                    b.Query<Label>().ForEach(l => l.style.color = StyleKeyword.Null);   // u324: damgada yazılar formun içinde
                }
                Temizle();
                b.RegisterCallback<PointerEnterEvent>(_ => Temizle());
                b.RegisterCallback<PointerLeaveEvent>(_ => Temizle());
            });
            panel.Query<Label>(className: "rk-odak-eksik").ForEach(l => l.style.color = kart ? new Color(1.00f, 0.66f, 0.42f) : new Color(0.70f, 0.16f, 0.12f));
            panel.Query<Label>(className: "rk-odak-durum").ForEach(l => l.style.color = kart ? new Color(0.56f, 0.88f, 0.56f) : new Color(0.14f, 0.46f, 0.18f));
            panel.Query(className: "rk-odak-yildiz").ForEach(e => e.style.unityBackgroundImageTintColor = kart ? new Color(0.96f, 0.78f, 0.36f) : new Color(0.86f, 0.62f, 0.12f));
        }

        /// <summary>u322'nin pirinç isimlik / kurye çantası / pense eşyaları (u323: Erman beğenmedi, kapalı).</summary>
        static readonly bool RpU322Esyalar = false;

        /// <summary>u392 / u393 (Erman: pirinç anahtar + ipli etiket "çok basit ve sahneye uyumsuz"): "Puanları geri al" eşyası.
        /// u393: u392'nin kırmızı düğmeli kutusu ve fiş koçanı beğenilmedi ("çok dandik"); yeni seçenekler (Silgi, KumSaati;
        /// ana eylemde KurulusDosyasi, AracAnahtari) Blender render'ları gelene kadar seçili değil: varsayılanlar eski görünüm.</summary>
        enum RpSifirlaEsya
        {
            /// <summary>Önceki (u323 / u369): kutunun pirinç anahtarı ve sallanan ipli etiketi (kutu_anahtar.png).</summary>
            PirincAnahtar,
            /// <summary>u392 (beğenilmedi): ceviz blokta kırmızı düğme + pirinç levha (sifirla_kutu.png; RpSifirlaKutuKur).</summary>
            SifirlaKutusu,
            /// <summary>u393: büyük iki renkli (kırmızı / mavi) silgi, çevresinde kırıntılar; yazı mavi yüzdeki kabartma çerçevede
            /// (silgi_sifirla.png).</summary>
            Silgi,
            /// <summary>u393: masaya yatmış pirinç kum saati, altına sıkıştırılmış sarı yapışkan not (yazı notta; kum_saati.png).</summary>
            KumSaati
        }
        /// <summary>Seçili sıfırlama eşyası. Görseli eksik olan seçenek PirincAnahtar'a düşer.</summary>
        static readonly RpSifirlaEsya RpSifirlaSecim = RpSifirlaEsya.PirincAnahtar;

        /// <summary>u392 (Erman: sağ taraf çok kalabalık; not, makbuz, kimlik kartı, "Şirketi kurmaya geç" etiketi ve damga üst
        /// üste): ana eylemin ("Şirketi kurmaya geç"; iflastan sonra "Hemen başla") yeri ve biçimi.</summary>
        enum RpKurYeri
        {
            /// <summary>Önceki (u323): sağ altta not kâğıdı + lastik damga + ıstampa.</summary>
            DamgaIstampa,
            /// <summary>(a) Taşıma: rozet kutusunun alt ortasında, kutunun ön kenarına vidalı pirinç levha (kur_plaka.png).</summary>
            AltOrta,
            /// <summary>(b) Aynı yer, tek eşya: antetli onay kâğıdı, damga kâğıdın üstündeki damga yerinde durur (ıstampa yok;
            /// onay_kagidi.png). Tıklanınca damga yerinde basar.</summary>
            OnayKagidi,
            /// <summary>(c) "Nasıl çalışır?" fişinin koparılabilir koçanı (kur_kocan.png): fişin altına bitişik; sağ alttaki kâğıt,
            /// damga ve ıstampa kalkar (masadaki fatura, paralar ve kalem görünür). Tıklanınca koçana "ONAYLANDI" basılır.
            /// u393: beğenilmedi.</summary>
            FisKocani,
            /// <summary>u393: sağ altta tek eşya: kraft "şirket kuruluş dosyası" (kur_dosya.png): sekmeli, ataşlı, ön kapaktaki
            /// etikette başlık ve şirket adı satırı; düğmenin yazıları kapakta. Tıklanınca damga yerine "ONAYLANDI" basılır.</summary>
            KurulusDosyasi,
            /// <summary>u393: sağ altta araç anahtarı + anahtarlık halkası + ipli sarı kargo etiketi (kur_anahtar.png); yazı
            /// etikette.</summary>
            AracAnahtari
        }
        /// <summary>Seçili yerleşim. Görseli eksik olan seçenek DamgaIstampa'ya düşer.</summary>
        static readonly RpKurYeri RpKurSecim = RpKurYeri.DamgaIstampa;

        void RkToonArayuz(VisualElement hap, VisualElement alt, VisualElement bilgi = null, VisualElement kutu = null,
                          VisualElement sahne = null, float kg = 0f, float ky2 = 0f)
        {
            if (Resources.Load<Texture2D>("UI/ArayuzToon/etiket_kraft") == null) return;
            var jeton = Resources.Load<Texture2D>("UI/ArayuzToon/yildiz_jeton");
            if (hap != null && jeton != null && hap.childCount > 0)
            {
                hap[0].style.display = DisplayStyle.None;      // U.Simge (yıldız)
                var j = new VisualElement { pickingMode = PickingMode.Ignore };
                j.AddToClassList("rp-jeton");
                j.style.backgroundImage = new StyleBackground(jeton);
                hap.Insert(0, j);
            }
            // u297: masadaki eşyalar (RozetToon.uss > u297): "Puanları geri al" silgi, ana eylem araba anahtarlı sarı etiket.
            // Resimler yoksa düğmeler eski kargo etiketi kalır.
            bool masaEsya = Resources.Load<Texture2D>("UI/ArayuzToon/silgi_mavi") != null;
            bool zarfVar = Resources.Load<Texture2D>("UI/ArayuzToon/zarf") != null;
            // u322 (Erman: not bloğu, zarf ve silgi "alakasız / dandik"): başlık pirinç masa isimliği, ana eylem kurye çantası,
            // sıfırlama rozet sökme pensesi (RozetToon.uss > u322). Resimler yoksa önceki eşyalar kalır.
            // u323: Erman üçünü de beğenmedi; yenileri hazır olana kadar kapalı (önceki not bloğu, zarf, silgi görünür)
            bool cantaVar = RpU322Esyalar && Resources.Load<Texture2D>("UI/ArayuzToon/kurye_canta") != null;
            bool penseVar = RpU322Esyalar && Resources.Load<Texture2D>("UI/ArayuzToon/pense") != null;
            panoPerde?.EnableInClassList("rp-isimlikli", RpU322Esyalar && Resources.Load<Texture2D>("UI/ArayuzToon/isimlik") != null);
            // u323: ana eylem Kurulum ekranındaki 3B lastik damga + ıstampa, sıfırlama kutunun küçük pirinç anahtarı
            bool damgaVar = Resources.Load<Texture2D>("UI/KurulumToon/form_damga") != null && Resources.Load<Texture2D>("UI/KurulumToon/form_istampa") != null;
            bool kutuAnahtarVar = Resources.Load<Texture2D>("UI/ArayuzToon/kutu_anahtar") != null;
            // u392 / u393: sıfırlama eşyası (RpSifirlaSecim) ve ana eylemin yeri (RpKurSecim); görseli olmayan seçenek öncekine düşer
            var sifirlaEsya = RpSifirlaSecim;
            if (sifirlaEsya == RpSifirlaEsya.SifirlaKutusu && (Resources.Load<Texture2D>("UI/ArayuzToon/sifirla_kutu") == null ||
                                                               Resources.Load<Texture2D>("UI/ArayuzToon/sifirla_dugme") == null)) sifirlaEsya = RpSifirlaEsya.PirincAnahtar;
            if (sifirlaEsya == RpSifirlaEsya.Silgi && Resources.Load<Texture2D>("UI/ArayuzToon/silgi_sifirla") == null) sifirlaEsya = RpSifirlaEsya.PirincAnahtar;
            if (sifirlaEsya == RpSifirlaEsya.KumSaati && Resources.Load<Texture2D>("UI/ArayuzToon/kum_saati") == null) sifirlaEsya = RpSifirlaEsya.PirincAnahtar;
            var kurYeri = RpKurSecim;
            if (kurYeri == RpKurYeri.FisKocani && (bilgi == null || Resources.Load<Texture2D>("UI/ArayuzToon/kur_kocan") == null)) kurYeri = RpKurYeri.DamgaIstampa;
            if (kurYeri == RpKurYeri.AltOrta && Resources.Load<Texture2D>("UI/ArayuzToon/kur_plaka") == null) kurYeri = RpKurYeri.DamgaIstampa;
            if (kurYeri == RpKurYeri.OnayKagidi && (!damgaVar || Resources.Load<Texture2D>("UI/ArayuzToon/onay_kagidi") == null)) kurYeri = RpKurYeri.DamgaIstampa;
            if (kurYeri == RpKurYeri.KurulusDosyasi && Resources.Load<Texture2D>("UI/ArayuzToon/kur_dosya") == null) kurYeri = RpKurYeri.DamgaIstampa;
            if (kurYeri == RpKurYeri.AracAnahtari && Resources.Load<Texture2D>("UI/ArayuzToon/kur_anahtar") == null) kurYeri = RpKurYeri.DamgaIstampa;
            Button kurDugme = null;   // koçan / levha: sorgu bittikten sonra taşınır (gezinirken ağaç değişmesin)
            // u306: "Geri" bardak altında: ok yok (Erman), yazı tam ortada
            if (Resources.Load<Texture2D>("UI/ArayuzToon/bardak_alti") != null)
                panoPerde?.Query<Button>(className: "pano-geri").ForEach(g => g.text = g.text.TrimStart('\u2190', ' ').Trim());
            alt?.Query<Button>(className: "masa-dg").ForEach(b =>
            {
                if (masaEsya)
                {
                    if (b.ClassListContains("ilk"))
                    {
                        if (sifirlaEsya == RpSifirlaEsya.SifirlaKutusu) RpSifirlaKutuKur(b);   // u392: kırmızı düğmeli sıfırlama kutusu
                        else if (sifirlaEsya == RpSifirlaEsya.Silgi)        // u393: iki renkli silgi
                            RpResimDugmeKur(b, "rp-silgi-sifirla", 640f, 190f, new Rect(306f, 54f, 272f, 76f), false)?.b.AddToClassList("rp-kapak-esya");
                        else if (sifirlaEsya == RpSifirlaEsya.KumSaati)     // u393: kum saati + yapışkan not
                            RpResimDugmeKur(b, "rp-kum-saati", 640f, 190f, new Rect(322f, 48f, 276f, 102f), false)?.b.AddToClassList("rp-kapak-esya");
                        else
                        {
                            b.AddToClassList(kutuAnahtarVar ? "rp-anahtar-kutu" : penseVar ? "rp-pense" : "rp-silgi");
                            if (kutuAnahtarVar) RpAnahtarBol(b);   // u369: anahtar + sallanan etiket, yazı etikete sığar
                        }
                    }
                    else if (b.ClassListContains("vurgu"))
                    {
                        if (kurYeri == RpKurYeri.FisKocani) { RpKocanKur(b); kurDugme = b; }      // u392 (c)
                        else if (kurYeri == RpKurYeri.AltOrta) { RpPlakaKur(b); kurDugme = b; }    // u392 (a)
                        else if (kurYeri == RpKurYeri.OnayKagidi) RpDamgaKur(b, true);             // u392 (b)
                        else if (kurYeri == RpKurYeri.KurulusDosyasi) RpDosyaKur(b);               // u393
                        else if (kurYeri == RpKurYeri.AracAnahtari)                                // u393
                            RpResimDugmeKur(b, "rp-arac-anahtar", 640f, 220f, new Rect(352f, 52f, 250f, 116f), true);
                        else if (damgaVar) RpDamgaKur(b);   // u323: Kurulum'daki lastik damga ve ıstampa
                        else b.AddToClassList(cantaVar ? "rp-canta" : zarfVar ? "rp-zarf" : "rp-anahtar");   // u305: mühürlü zarf
                    }
                }
                if (!b.ClassListContains("vurgu")) return;
                void Temizle()
                {
                    b.style.backgroundColor = StyleKeyword.Null;
                    b.style.color = StyleKeyword.Null;
                    foreach (var c in b.Children()) if (c is Label l) l.style.color = StyleKeyword.Null;
                }
                Temizle();
                // VurguDugme'nin üstüne gelme / çıkma geri çağrılarından SONRA çalışır (aynı olay, sonra kaydedildi)
                b.RegisterCallback<PointerEnterEvent>(_ => Temizle());
                b.RegisterCallback<PointerLeaveEvent>(_ => Temizle());
            });
            if (kurDugme != null && kurYeri == RpKurYeri.FisKocani) RpKocanFiseTak(kurDugme, bilgi);
            else if (kurDugme != null && kurYeri == RpKurYeri.AltOrta && kutu != null && sahne != null) RpPlakaKutuyaKoy(kurDugme, kutu, sahne, kg, ky2);
        }

        // ==== u392: "Puanları geri al" sıfırlama kutusu (sifirla_kutu.png 640×190, sifirla_dugme.png 160×160, sifirla_isik.png
        // 220×220; Tools/rozet_sifirla_kutusu.py ya da Blender: kurulum_form.py > esya_sifirla_kutu). Gövde düğmenin zemini (USS);
        // kırmızı düğme ayrı katman: üstüne gelince hafif kalkar, basınca yuvasına gömülür (RozetToon.uss > u392). Yazılar pirinç
        // levhanın vidaları arasındaki alana her dilde sığdırılır (RpAnahtarSigdir). Onayda ("Emin misin?"; düğmede "tehlike"
        // sınıfı, pano yeniden kurulur) düğmenin altındaki kırmızı ışıma yanıp söner. Yeri anahtarınkiyle aynı: kapağın üstündeki
        // boş masa (RpAnahtarKapagaKoy; "rp-anahtar-ust" sınıfı ve 300×89 tasarım boyu ortak).

        /// <summary>sifirla_kutu.png içindeki yerler (resim pikseli): boy, düğme yuvasının ortası, düğme ve ışıma resimlerinin
        /// boyu, yazı alanı (levhanın iki vidasının arası).</summary>
        const float RskG = 640f, RskY = 190f, RskDugmeBoy = 160f, RskIsikBoy = 220f;
        static readonly Vector2 RskDugme = new Vector2(96f, 91f);
        static readonly Rect RskYaziAlani = new Rect(206f, 46f, 368f, 90f);

        void RpSifirlaKutuKur(Button b)
        {
            if (b == null || b.ClassListContains("rp-sifirla-kutu")) return;
            var dugmeDoku = Resources.Load<Texture2D>("UI/ArayuzToon/sifirla_dugme");
            if (dugmeDoku == null) return;
            b.AddToClassList("rp-sifirla-kutu");
            var isik = new VisualElement { pickingMode = PickingMode.Ignore };
            isik.AddToClassList("rp-sk-isik");
            var isikDoku = Resources.Load<Texture2D>("UI/ArayuzToon/sifirla_isik");
            if (isikDoku != null) isik.style.backgroundImage = new StyleBackground(isikDoku);
            var dugme = new VisualElement { pickingMode = PickingMode.Ignore };
            dugme.AddToClassList("rp-sk-dugme");
            dugme.style.backgroundImage = new StyleBackground(dugmeDoku);
            // yazılar (MasaDugme: masa-dg-yazi, masa-dg-alt) levhadaki yazı alanına; sığdırma anahtar etiketininkiyle aynı
            var d = new RpAkDurum { b = b };
            d.yazi = new VisualElement { pickingMode = PickingMode.Ignore };
            d.yazi.AddToClassList("rp-sk-yazi");
            var yazilar = new System.Collections.Generic.List<Label>();
            foreach (var c in b.Children()) if (c is Label l) yazilar.Add(l);
            foreach (var l in yazilar)
            {
                if (l.ClassListContains("masa-dg-yazi") && d.baslik == null) d.baslik = l;
                else if (l.ClassListContains("masa-dg-alt") && d.alt == null) d.alt = l;
                d.yazi.Add(l);
            }
            b.Add(isik);
            b.Add(dugme);
            b.Add(d.yazi);
            b.RegisterCallback<GeometryChangedEvent>(_ => RpSifirlaYerles(b, isik, dugme, d.yazi));
            d.yazi.RegisterCallback<GeometryChangedEvent>(_ => RpAnahtarSigdir(d));
            // onay bekleniyor: ışıma yanıp söner (geçiş USS'te; sınıf ~0,45 sn'de bir değişir)
            if (b.ClassListContains("tehlike")) b.schedule.Execute(() => b.ToggleInClassList("nabiz")).Every(450);
        }

        /// <summary>Düğme, ışıma ve yazı alanının yeri kutunun o anki boyundan (alt şeritte 340×101, kapağın üstünde 300×89).</summary>
        static void RpSifirlaYerles(Button b, VisualElement isik, VisualElement dugme, VisualElement yazi)
        {
            float W = b.layout.width, H = b.layout.height;
            if (float.IsNaN(W) || float.IsNaN(H) || W < 2f || H < 2f) return;
            float fx = W / RskG, fy = H / RskY;
            void Ortala(VisualElement e, float boy)
            {
                e.style.left = (RskDugme.x - boy * 0.5f) * fx;
                e.style.top = (RskDugme.y - boy * 0.5f) * fy;
                e.style.width = boy * fx;
                e.style.height = boy * fy;
            }
            Ortala(isik, RskIsikBoy);
            Ortala(dugme, RskDugmeBoy);
            yazi.style.left = RskYaziAlani.x * fx;
            yazi.style.top = RskYaziAlani.y * fy;
            yazi.style.width = RskYaziAlani.width * fx;
            yazi.style.height = RskYaziAlani.height * fy;
        }

        // ==== u392: ana eylemin ("Şirketi kurmaya geç") üç yerleşimi (RpKurYeri) ====

        /// <summary>(c) Düğme termal fişin koçanı olur (RozetToon.uss > .rp-kocan; kur_kocan.png): sağında kırmızı ok pulu
        /// (kur_ok.png), tıklanınca düşen "ONAYLANDI" izi. Yazılar düğmenin doğrudan çocuğu kalır (VurguDugme'nin satır içi
        /// rengini RkToonArayuz temizler).</summary>
        static void RpKocanKur(Button b)
        {
            if (b == null || b.ClassListContains("rp-kocan")) return;
            b.AddToClassList("rp-kocan");
            var ok = new VisualElement { pickingMode = PickingMode.Ignore };
            ok.AddToClassList("rp-kocan-ok");
            var okDoku = Resources.Load<Texture2D>("UI/ArayuzToon/kur_ok");
            if (okDoku != null) ok.style.backgroundImage = new StyleBackground(okDoku);
            b.Add(ok);
            var iz = new Label(Dil.L("ONAYLANDI")) { pickingMode = PickingMode.Ignore };
            iz.AddToClassList("rp-damga-iz");
            iz.AddToClassList("rp-kocan-iz");
            b.Add(iz);
        }

        /// <summary>(c) Koçan alt şeritten çıkar, "Nasıl çalışır?" fişinin çocuğu olur: fişin alt kenarına bitişik durur (USS:
        /// top 100%), fiş uzayıp kısaldıkça (dil, "En iyi döngü" satırı) onunla birlikte iner / çıkar ve fişle aynı açıda durur.
        /// Çok basık pencerede ekranın altından taşacaksa taştığı kadar yukarı kayar (fişin son satırlarının üstüne biner).</summary>
        void RpKocanFiseTak(Button b, VisualElement bilgi)
        {
            if (b == null || bilgi == null) return;
            bilgi.AddToClassList("rp-kocanli");   // fiş taşanı kırpmasın (modal-kart: overflow hidden); RozetToon.uss
            bilgi.Add(b);
            var perde = panoPerde;
            void Sigdir()
            {
                if (b.panel == null || perde == null || perde.panel == null) return;
                float H = perde.layout.height, h = b.layout.height;
                if (float.IsNaN(H) || float.IsNaN(h) || H < 1f || h < 1f) return;
                var fis = bilgi.worldBound;
                if (float.IsNaN(fis.height) || fis.height < 1f) return;
                // koçanın alt kenarı (kaydırılmamış hâliyle; fişin altına RpKocanBindirme kadar biner)
                float altKenar = perde.WorldToLocal(new Vector2(fis.xMin, fis.yMax)).y - RpKocanBindirme + h;
                float tasma = altKenar - (H - 8f);
                b.style.translate = new Translate(0f, tasma > 0f ? -tasma : 0f);
            }
            bilgi.RegisterCallback<GeometryChangedEvent>(_ => Sigdir());
            b.RegisterCallback<GeometryChangedEvent>(_ => Sigdir());
            b.schedule.Execute(Sigdir);
        }
        /// <summary>Koçanın fişin alt kenarına bindiği pay (RozetToon.uss > .rp-kocan margin-top ile aynı).</summary>
        const float RpKocanBindirme = 9f;

        /// <summary>(c) Koçana "ONAYLANDI" basılır (damga sesi), kısa bir an görünür, sonra son() (kuruluma geçiş).</summary>
        static void RpKocanBas(Button b, Action son)
        {
            if (b.ClassListContains("basiyor")) return;   // ikinci tık yok sayılır
            b.AddToClassList("basiyor");
            b.Q(className: "rp-damga-iz")?.AddToClassList("dustu");
            KurulumSesleri.Cal("damga");   // dil:yok
            b.schedule.Execute(() =>
            {
                b.RemoveFromClassList("basiyor");
                son?.Invoke();
            }).StartingIn(380);
        }

        /// <summary>(a) Düğme kutunun ön kenarına vidalı pirinç levha olur (RozetToon.uss > .rp-kur-plaka; kur_plaka.png: sol
        /// ucunda vida, sağ ucunda kırmızı ok). Yazılar levhaya kazıma (koyu kahve).</summary>
        static void RpPlakaKur(Button b)
        {
            if (b == null) return;
            b.AddToClassList("rp-kur-plaka");
        }

        /// <summary>(a) levhanın tasarım boyu (RozetToon.uss > .rp-kur-plaka ile aynı).</summary>
        const float RpPlakaG = 330f, RpPlakaY = 77f;

        /// <summary>(a) Levha alt şeritten çıkar, rozet kutusunun ALT ORTASINA konur: yatayda kutunun ortasında, dikeyde kutunun
        /// alt kenarının üstünde (çekmecenin ön tahtası; fiyat levhalarının altı), ekranın altından taşmayacak kadar yukarıda.
        /// Yer sahneyle birlikte her boyut değişiminde yeniden hesaplanır (RpAnahtarKapagaKoy'un yöntemi).</summary>
        void RpPlakaKutuyaKoy(Button b, VisualElement kutu, VisualElement sahne, float kg, float ky2)
        {
            if (b == null || kutu == null || sahne == null || panoPerde == null) return;
            var perde = panoPerde;
            b.AddToClassList("rp-kur-plaka-alt");
            perde.Add(b);   // bilgi kutusu ve odak katmanı sonradan eklenir: levhanın üstünde kalırlar
            b.style.visibility = Visibility.Hidden;   // ilk yerleşimden önce sol üstte görünmesin
            void Yerles()
            {
                if (b.panel == null || perde.panel == null) return;
                float W = perde.layout.width, H = perde.layout.height;
                if (float.IsNaN(W) || float.IsNaN(H) || W < 1f || H < 1f) return;
                if (kutu.style.visibility.value != Visibility.Visible) return;   // sahne henüz ölçeklenmedi
                float k = kutu.style.scale.value.value.x;
                if (float.IsNaN(k) || k <= 0f) return;
                float kx = kutu.style.left.value.value, ky = kutu.style.top.value.value;
                float kw = kg * k, kh = ky2 * k;
                float sc = Mathf.Clamp(k * 1.15f, 0.8f, 1f);   // küçük pencerede kutuyla birlikte biraz küçülür
                float w = RpPlakaG * sc, h = RpPlakaY * sc;
                float x = Mathf.Clamp(kx + kw * 0.5f - w * 0.5f, 12f, Mathf.Max(12f, W - 12f - w));
                // kutunun alt kenarına ortalanır (yarısı ön tahtada, yarısı keçede); ekranın altından taşmaz
                float y = Mathf.Min(ky + kh - h * 0.62f, H - h - 6f);
                // ölçek elemanın ortasından: görünen kutu (x, y, w, h) olsun
                b.style.left = x - (RpPlakaG - w) * 0.5f;
                b.style.top = y - (RpPlakaY - h) * 0.5f;
                b.style.scale = new Scale(new Vector3(sc, sc, 1f));
                b.style.visibility = Visibility.Visible;
            }
            sahne.RegisterCallback<GeometryChangedEvent>(_ => Yerles());
            perde.schedule.Execute(Yerles);
        }

        // ==== u393: tek resimli eşya düğmeleri (Blender: kurulum_form.py > esya_silgi_sifirla, esya_kum_saati, esya_kur_dosya,
        // esya_kur_anahtar → ArayuzToon/; Kurye Tycoon > Blender > "Rozet panosu: yeni eşya önizlemeleri"). Resim düğmenin zemini
        // (RozetToon.uss > u393), yazılar resmin içindeki yazı alanına (resim pikseli) oturur ve her dilde sığdırılır.

        /// <summary>Düğmeyi tek resimli eşyaya çevirir: "rp-resim-dg" + sinif (zemin resmi USS'te), yazılar yaziAlani'na (resim
        /// pikseli; resimG × resimY) taşınır ve RpAnahtarSigdir ile sığdırılır. kopya: ana eylemde ("vurgu") yazıların aslı
        /// gizlenir, kopyaları konur (asıllarının rengini VurguDugme satır içi yazar; RpDamgaKur'daki yöntem).</summary>
        static RpAkDurum RpResimDugmeKur(Button b, string sinif, float resimG, float resimY, Rect yaziAlani, bool kopya)
        {
            if (b == null || b.ClassListContains("rp-resim-dg")) return null;
            b.AddToClassList("rp-resim-dg");
            b.AddToClassList(sinif);
            var d = new RpAkDurum { b = b };
            d.yazi = new VisualElement { pickingMode = PickingMode.Ignore };
            d.yazi.AddToClassList("rp-rd-yazi");
            var yazilar = new System.Collections.Generic.List<Label>();
            foreach (var c in b.Children()) if (c is Label l) yazilar.Add(l);
            foreach (var asil in yazilar)
            {
                Label hedef = asil;
                if (kopya)
                {
                    hedef = new Label(asil.text) { pickingMode = PickingMode.Ignore };
                    foreach (var s in asil.GetClasses()) hedef.AddToClassList(s);
                    hedef.style.unityFontStyleAndWeight = asil.style.unityFontStyleAndWeight;   // U.Kalinlastir satır içi
                    hedef.style.unityFontDefinition = asil.style.unityFontDefinition;
                    asil.style.display = DisplayStyle.None;
                }
                if (hedef.ClassListContains("masa-dg-yazi") && d.baslik == null) d.baslik = hedef;
                else if (hedef.ClassListContains("masa-dg-alt") && d.alt == null) d.alt = hedef;
                d.yazi.Add(hedef);
            }
            b.Add(d.yazi);
            b.RegisterCallback<GeometryChangedEvent>(_ =>
            {
                float W = b.layout.width, H = b.layout.height;
                if (float.IsNaN(W) || float.IsNaN(H) || W < 2f || H < 2f) return;
                RpResimeKoy(d.yazi, yaziAlani, W / resimG, H / resimY);
            });
            d.yazi.RegisterCallback<GeometryChangedEvent>(_ => RpAnahtarSigdir(d));
            return d;
        }

        /// <summary>Elemanı resim pikselindeki dörtgene yerleştirir (fx, fy: düğme boyu / resim boyu).</summary>
        static void RpResimeKoy(VisualElement e, Rect r, float fx, float fy)
        {
            e.style.left = r.x * fx;
            e.style.top = r.y * fy;
            e.style.width = r.width * fx;
            e.style.height = r.height * fy;
        }

        /// <summary>kur_dosya.png içindeki yerler (resim pikseli; kurulum_form.py > esya_kur_dosya): boy, etiketteki başlık şeridi,
        /// şirket adı satırı, kapaktaki yazı alanı, damga yerinin ortası.</summary>
        const float RdsG = 640f, RdsY = 340f;
        static readonly Rect RdsBaslik = new Rect(86f, 106f, 318f, 24f), RdsAd = new Rect(86f, 138f, 318f, 38f),
                             RdsYazi = new Rect(60f, 206f, 380f, 90f);
        static readonly Vector2 RdsDamga = new Vector2(520f, 214f);

        /// <summary>u393: ana eylem kraft "şirket kuruluş dosyası": etikette başlık ve şirketin adı (boşsa satır boş kalır),
        /// kapakta düğmenin yazıları (kopya; asılları gizli), damga yerinde tıklanınca düşen "ONAYLANDI" izi (RpKocanBas).</summary>
        void RpDosyaKur(Button b)
        {
            if (b == null || b.ClassListContains("rp-dosya")) return;
            b.AddToClassList("rp-dosya");
            var baslik = new Label(Dil.L("ŞİRKET KURULUŞ DOSYASI")) { pickingMode = PickingMode.Ignore };
            baslik.AddToClassList("rp-dosya-baslik");
            var ad = new Label(companyName ?? "") { pickingMode = PickingMode.Ignore };
            ad.AddToClassList("rp-dosya-ad");
            var yazi = new VisualElement { pickingMode = PickingMode.Ignore };
            yazi.AddToClassList("rp-dosya-yazi");
            var yazilar = new System.Collections.Generic.List<Label>();
            foreach (var c in b.Children()) if (c is Label l) yazilar.Add(l);
            foreach (var asil in yazilar)
            {
                var k = new Label(asil.text) { pickingMode = PickingMode.Ignore };
                foreach (var s in asil.GetClasses()) k.AddToClassList(s);
                k.style.unityFontStyleAndWeight = asil.style.unityFontStyleAndWeight;   // U.Kalinlastir satır içi
                k.style.unityFontDefinition = asil.style.unityFontDefinition;
                yazi.Add(k);
                asil.style.display = DisplayStyle.None;
            }
            var iz = new Label(Dil.L("ONAYLANDI")) { pickingMode = PickingMode.Ignore };
            iz.AddToClassList("rp-damga-iz");
            iz.AddToClassList("rp-dosya-iz");
            b.Add(baslik);
            b.Add(ad);
            b.Add(yazi);
            b.Add(iz);
            b.RegisterCallback<GeometryChangedEvent>(_ =>
            {
                float W = b.layout.width, H = b.layout.height;
                if (float.IsNaN(W) || float.IsNaN(H) || W < 2f || H < 2f) return;
                float fx = W / RdsG, fy = H / RdsY;
                RpResimeKoy(baslik, RdsBaslik, fx, fy);
                RpResimeKoy(ad, RdsAd, fx, fy);
                RpResimeKoy(yazi, RdsYazi, fx, fy);
                // iz damga yerinin ortasında (USS: 92 × 24, ortasından döner)
                iz.style.left = RdsDamga.x * fx - 46f;
                iz.style.top = RdsDamga.y * fy - 12f;
            });
        }

        /// <summary>Ana eylem tıklandı: seçili eşyanın hareketi (damga basar / koçan damgalanır), sonra son(). Düz düğmede ve
        /// pirinç levhada (a) doğrudan son().</summary>
        static void RpKurTikla(Button b, Action son)
        {
            if (b == null) { son?.Invoke(); return; }
            if (b.ClassListContains("rp-onay")) RpDamgaBas(b, son, 0f, 0f);         // (b): damga yerinde basar
            else if (b.ClassListContains("rp-damga")) RpDamgaBas(b, son);
            else if (b.ClassListContains("rp-kocan") || b.ClassListContains("rp-dosya")) RpKocanBas(b, son);   // "ONAYLANDI" izi düşer
            else son?.Invoke();
        }

        /// <summary>u367: kapağın üstüne konan anahtar etiketinin tasarım boyu (RozetToon.uss > .rp-anahtar-ust ile aynı).</summary>
        const float RpAnahtarUstG = 300f, RpAnahtarUstY = 89f;
        /// <summary>u367: anahtar bundan çok küçülecekse (çok basık pencere) kapağın üstüne konmaz, alt şeritteki eski yerinde kalır.</summary>
        const float RpAnahtarEnAzOlcek = 0.72f;

        /// <summary>
        /// u367 (Erman: "Puanları geri al" anahtarı ve ipli etiketi kahve kupasının üstüne binmiş): toon sahnede anahtar alt şeritten
        /// çıkar, kutunun KAPAĞININ ÜSTÜNDEKİ boş masaya (yeşil keçe altlığın üst kenarı; render'da orada eşya yok) konur: yatayda
        /// kutunun ortasında, dikeyde kapağın ucunun hemen üstünde. Yer sahneyle birlikte (RkSahneOlcekle'nin kutuya yazdığı yer ve
        /// ölçekten) her boyut değişiminde yeniden hesaplanır: pencere oranı ne olursa olsun kutuya, Geri'ye, başlığa ve puan
        /// tabağına binmez (çakışırsa yana kayar), ekrandan taşmaz; bant dar kalırsa biraz küçülür, çok darsa (RpAnahtarEnAzOlcek)
        /// alt şeritteki eski yerine döner. Onay akışı ("Emin misin?") ve tıklama aynı düğmede, değişmez.
        /// </summary>
        void RpAnahtarKapagaKoy(Button b, VisualElement kutu, VisualElement sahne, VisualElement ust, VisualElement[] solEngeller,
                                VisualElement sagEngel, VisualElement alt, float kg, float ky2, float kapakUcu)
        {
            if (b == null || kutu == null || sahne == null || alt == null || panoPerde == null) return;
            var perde = panoPerde;
            bool yukarida = false;

            void UsteAl()
            {
                if (yukarida) return;
                yukarida = true;
                b.AddToClassList("rp-anahtar-ust");
                // bilgi kutusu ve odak katmanı (sonradan eklenir) anahtarın üstünde kalsın
                int sira = panoIpucu != null && panoIpucu.parent == perde ? perde.IndexOf(panoIpucu) : -1;
                if (sira >= 0) perde.Insert(sira, b); else perde.Add(b);
            }
            void AltaDon()
            {
                if (!yukarida) return;
                yukarida = false;
                b.RemoveFromClassList("rp-anahtar-ust");
                b.style.left = StyleKeyword.Null;
                b.style.top = StyleKeyword.Null;
                b.style.scale = StyleKeyword.Null;
                alt.Insert(0, b);
                b.style.visibility = StyleKeyword.Null;
            }
            Rect? Engel(VisualElement e)
            {
                if (e == null || e.panel == null || e.resolvedStyle.display == DisplayStyle.None) return null;
                var wb = e.worldBound;
                if (float.IsNaN(wb.width) || float.IsNaN(wb.height) || wb.width < 1f || wb.height < 1f) return null;
                return perde.WorldToLocal(wb);
            }
            void Yerles()
            {
                if (b.panel == null || perde.panel == null) return;
                float W = perde.layout.width, H = perde.layout.height;
                if (float.IsNaN(W) || float.IsNaN(H) || W < 1f || H < 1f) return;
                if (kutu.style.visibility.value != Visibility.Visible) return;   // sahne henüz ölçeklenmedi
                float k = kutu.style.scale.value.value.x;
                if (float.IsNaN(k) || k <= 0f) return;
                float kx = kutu.style.left.value.value, ky = kutu.style.top.value.value;
                float kw = kg * k, kh = ky2 * k;
                // kapağın ucu (ekranda): üstündeki bant boş masa
                float bant = ky + Mathf.Max(0f, kapakUcu) * kh;
                float sc = Mathf.Min(1f, (bant - 8f) / (RpAnahtarUstY + 4f));
                if (sc < RpAnahtarEnAzOlcek) { AltaDon(); return; }
                float w = RpAnahtarUstG * sc, h = RpAnahtarUstY * sc;
                // kapağa yakın dursun: bant genişse kapağın ucunun 14 px üstünde, darsa bandın ortasında
                float bosluk = bant - h;
                float ustY = Mathf.Max(4f, bant - h - Mathf.Min(14f, bosluk * 0.5f));
                float x = kx + kw * 0.5f - w * 0.5f;
                // soldaki (Geri, başlık) ve sağdaki (puan tabağı) eşyalara binmesin
                float solSinir = 12f, sagSinir = W - 12f;
                foreach (var e in solEngeller)
                {
                    var r = Engel(e);
                    if (r.HasValue && r.Value.yMax > ustY && r.Value.yMin < ustY + h) solSinir = Mathf.Max(solSinir, r.Value.xMax + 14f);
                }
                var rs = Engel(sagEngel);
                if (rs.HasValue && rs.Value.yMax > ustY && rs.Value.yMin < ustY + h) sagSinir = Mathf.Min(sagSinir, rs.Value.xMin - 14f);
                if (sagSinir - solSinir < w) { AltaDon(); return; }
                x = Mathf.Clamp(x, solSinir, sagSinir - w);
                UsteAl();
                // ölçek elemanın ortasından (USS'te transform-origin varsayılan): görünen kutu (x, ustY, w, h) olsun
                b.style.left = x - (RpAnahtarUstG - w) * 0.5f;
                b.style.top = ustY - (RpAnahtarUstY - h) * 0.5f;
                b.style.scale = new Scale(new Vector3(sc, sc, 1f));
                b.style.visibility = Visibility.Visible;
            }

            UsteAl();
            b.style.visibility = Visibility.Hidden;   // ilk yerleşimden önce sol üstte görünmesin
            // sahnenin ölçeklenmesinden (RkSahneOlcekle, aynı olaya daha önce kaydedildi) SONRA; başlık / puan satırı değişince de
            sahne.RegisterCallback<GeometryChangedEvent>(_ => Yerles());
            ust?.RegisterCallback<GeometryChangedEvent>(_ => Yerles());
            perde.schedule.Execute(Yerles);   // ilk karede olaylar gelmeden kurulduysa
        }

        // ==== u369: "Puanları geri al" anahtarı iki parça: anahtar (solda) ve ipine bağlı etiket (sağda, yazı onun üstünde) ====
        // Tek resim (kutu_anahtar.png, 640×190) kodda ikiye kesilir (ScKesitYerles'teki gibi background-size / -position ile; yeni
        // resim yok): kesim ipin geçtiği yerde, etiketin delik halkasının hemen solunda. Etiket deliğinden (ipin bağlandığı nokta)
        // dönen sönümlü bir sarkaçtır (UiAyarlarTabela.cs'deki tabela sallanmasının yöntemi): üstüne gelince girdiği yandan itilir,
        // fare üstünde gezindikçe hareketin dikey bileşeniyle hafifçe dürtülür, biraz kalkar (gölgesi yana-aşağı kayar); anahtar
        // yarım dereceyle bir derece arasında döner ve hafifçe parlar. Çıkınca sönüm artar: salınım birkaç kez küçülerek yumuşakça
        // durur, kalkma ve parlama geri iner. Yazılar etiketin kırmızı çerçevesinin İÇİNE sığar (RpAnahtarSigdir).

        /// <summary>kutu_anahtar.png içindeki yerler (resim pikseli): boy, kesim sütunu, anahtar halkasının ortası, etiket deliği,
        /// yazı alanı (kırmızı çerçeve 346–612 × 39–150; içinden birkaç piksel pay).</summary>
        const float RakG = 640f, RakY = 190f, RakKesim = 296f;
        static readonly Vector2 RakHalka = new Vector2(66f, 86f), RakDelik = new Vector2(323f, 95f);
        static readonly Rect RakYaziAlani = new Rect(352f, 44f, 254f, 101f);

        // sarkaç: doğal frekans ~1,1 Hz (k = (2π·1,1)²); üstündeyken az sönüm (birkaç salınım), çıkınca çok (yumuşak duruş)
        const float RakYay = 47.8f, RakSonumUst = 2.0f, RakSonumCik = 6.5f, RakItis = 34f, RakDurtu = 0.9f, RakEnCok = 9f, RakHizEnCok = 70f;

        /// <summary>Bir anahtar düğmesinin parçaları ve sarkaç durumu (pano her kurulduğunda yenisi).</summary>
        sealed class RpAkDurum
        {
            public Button b;
            public VisualElement anahtar, etiket, golge, yazi;
            public Label baslik, alt;
            public float aci, hiz, kalk, anahtarAci, son = -1f, birikenDy;
            public bool ustunde, oncekiUstunde, durgun = true;
            public Vector2 fare;
            public bool fareVar;
            public string sigAnahtar;
        }
        RpAkDurum rpAk;
        VisualElement rpAkFarePerde;

        void RpAnahtarBol(Button b)
        {
            if (b == null || b.ClassListContains("rp-ak-bolu")) return;
            var doku = Resources.Load<Texture2D>("UI/ArayuzToon/kutu_anahtar");
            if (doku == null) return;
            b.AddToClassList("rp-ak-bolu");
            var d = new RpAkDurum { b = b };
            rpAk = d;
            d.anahtar = new VisualElement { pickingMode = PickingMode.Ignore };
            d.anahtar.AddToClassList("rp-ak-anahtar");
            d.golge = new VisualElement { pickingMode = PickingMode.Ignore };
            d.golge.AddToClassList("rp-ak-golge");
            d.etiket = new VisualElement { pickingMode = PickingMode.Ignore };
            d.etiket.AddToClassList("rp-ak-etiket");
            d.yazi = new VisualElement { pickingMode = PickingMode.Ignore };
            d.yazi.AddToClassList("rp-ak-yazi");
            foreach (var e in new[] { d.anahtar, d.golge, d.etiket }) e.style.backgroundImage = new StyleBackground(doku);
            // düğmenin yazıları (MasaDugme: masa-dg-yazi, masa-dg-alt) etiketin yazı alanına taşınır; etiketle birlikte sallanırlar
            var yazilar = new System.Collections.Generic.List<Label>();
            foreach (var c in b.Children()) if (c is Label l) yazilar.Add(l);
            foreach (var l in yazilar)
            {
                if (l.ClassListContains("masa-dg-yazi") && d.baslik == null) d.baslik = l;
                else if (l.ClassListContains("masa-dg-alt") && d.alt == null) d.alt = l;
                d.yazi.Add(l);
            }
            d.etiket.Add(d.yazi);
            // gölge etiketin altında (önce eklenir), ikisi de anahtarın çocuğu: anahtar dönünce ip kopmaz
            d.anahtar.Add(d.golge);
            d.anahtar.Add(d.etiket);
            b.Insert(0, d.anahtar);

            b.RegisterCallback<GeometryChangedEvent>(_ => RpAnahtarYerles(d));
            d.yazi.RegisterCallback<GeometryChangedEvent>(_ => RpAnahtarSigdir(d));
            // basınca: küçük bir dürtü (bırakınca onay akışı / sıfırlama, değişmez)
            b.RegisterCallback<PointerDownEvent>(e =>
            {
                if (e.button != 0) return;
                d.hiz += (d.aci >= 0f ? 1f : -1f) * RakItis * 0.45f;
            }, TrickleDown.TrickleDown);
            RpAnahtarFareKaydet();
            b.schedule.Execute(() => RpAnahtarAdim(d)).Every(16);
        }

        /// <summary>Fare perdenin üstünde izlenir (düğme pasifken, harcanan puan 0, düğmenin kendi olayları gelmez ama etiket yine
        /// sallanmalı): olayın hedefi (en üstteki eleman) anahtar düğmesi ya da çocuğuysa fare üstünde. Odak katmanı ya da bilgi
        /// kutusu üstünü örterse hedef o olur: sallanmaz. Perde kalıcı olduğundan bir kez kaydedilir; o anki düğme rpAk'tan.</summary>
        void RpAnahtarFareKaydet()
        {
            if (panoPerde == null || rpAkFarePerde == panoPerde) return;
            rpAkFarePerde = panoPerde;
            panoPerde.RegisterCallback<PointerMoveEvent>(e =>
            {
                var d = rpAk;
                if (d == null || d.b == null || d.b.panel == null) return;
                Vector2 p = e.position;
                bool ust = false;
                for (var h = e.target as VisualElement; h != null; h = h.parent) if (h == d.b) { ust = true; break; }
                if (ust && d.ustunde && d.fareVar) d.birikenDy += p.y - d.fare.y;
                d.fare = p;
                d.fareVar = true;
                d.ustunde = ust;
            }, TrickleDown.TrickleDown);
            panoPerde.RegisterCallback<PointerLeaveEvent>(_ =>
            {
                var d = rpAk;
                if (d == null) return;
                d.ustunde = false;
                d.fareVar = false;
            });
        }

        /// <summary>Parçaların yeri ve resim kesitleri düğmenin o anki boyundan (alt şeritte 340×101, kapağın üstünde 300×89;
        /// düğmenin scale'i yerleşimi değiştirmez).</summary>
        static void RpAnahtarYerles(RpAkDurum d)
        {
            float W = d.b.layout.width, H = d.b.layout.height;
            if (float.IsNaN(W) || float.IsNaN(H) || W < 2f || H < 2f) return;
            float fx = W / RakG, fy = H / RakY;
            float kes = RakKesim * fx;
            var a = d.anahtar;
            a.style.left = 0f;
            a.style.top = 0f;
            a.style.width = kes;
            a.style.height = H;
            a.style.backgroundSize = new BackgroundSize(W, H);
            a.style.backgroundPositionX = new BackgroundPosition(BackgroundPositionKeyword.Left, 0f);
            a.style.backgroundPositionY = new BackgroundPosition(BackgroundPositionKeyword.Top, 0f);
            a.style.transformOrigin = new TransformOrigin(RakHalka.x * fx, RakHalka.y * fy, 0f);
            foreach (var e in new[] { d.golge, d.etiket })
            {
                e.style.left = kes;
                e.style.top = 0f;
                e.style.width = W - kes;
                e.style.height = H;
                e.style.backgroundSize = new BackgroundSize(W, H);
                e.style.backgroundPositionX = new BackgroundPosition(BackgroundPositionKeyword.Left, -kes);
                e.style.backgroundPositionY = new BackgroundPosition(BackgroundPositionKeyword.Top, 0f);
                e.style.transformOrigin = new TransformOrigin((RakDelik.x - RakKesim) * fx, RakDelik.y * fy, 0f);
            }
            var y = d.yazi;
            y.style.left = (RakYaziAlani.x - RakKesim) * fx;
            y.style.top = RakYaziAlani.y * fy;
            y.style.width = RakYaziAlani.width * fx;
            y.style.height = RakYaziAlani.height * fy;
        }

        /// <summary>~60/sn: sönümlü sarkaç, kalkma, anahtarın dönüşü ve parlaması. Her şey durunca hiçbir şey yazmaz.</summary>
        static void RpAnahtarAdim(RpAkDurum d)
        {
            if (d.b == null || d.b.panel == null) return;
            float simdi = Time.unscaledTime;
            float dt = d.son < 0f ? 0.016f : Mathf.Clamp(simdi - d.son, 0.001f, 0.05f);
            d.son = simdi;
            bool ust = d.ustunde;
            if (ust && !d.oncekiUstunde)
            {
                // girdiği yandan itilir: düğmenin üst yarısından girince etiketin ucu aşağı iner (saat yönü: açı artı)
                float orta = d.b.worldBound.center.y;
                float yon = d.fareVar && d.fare.y > orta ? -1f : 1f;
                d.hiz += yon * RakItis;
                d.birikenDy = 0f;
            }
            d.oncekiUstunde = ust;
            if (ust && d.birikenDy != 0f)
            {
                // üstünde gezinirken: dikey hareket etiketi o yöne hafifçe dürter (aşağı → saat yönü)
                d.hiz += Mathf.Clamp(d.birikenDy * RakDurtu, -14f, 14f);
                d.birikenDy = 0f;
            }
            else d.birikenDy = 0f;

            float hedefKalk = ust ? 1f : 0f;
            bool durdu = !ust && Mathf.Abs(d.aci) < 0.02f && Mathf.Abs(d.hiz) < 0.05f && d.kalk < 0.002f && Mathf.Abs(d.anahtarAci) < 0.01f;
            if (durdu)
            {
                if (!d.durgun) RpAnahtarYaz(d, 0f, 0f, 0f);
                d.aci = d.hiz = d.kalk = d.anahtarAci = 0f;
                d.durgun = true;
                return;
            }
            d.durgun = false;
            float sonum = ust ? RakSonumUst : RakSonumCik;
            // yarı örtük Euler (kararlı): önce hız, sonra açı
            d.hiz = Mathf.Clamp(d.hiz + (-RakYay * d.aci - sonum * d.hiz) * dt, -RakHizEnCok, RakHizEnCok);
            d.aci = Mathf.Clamp(d.aci + d.hiz * dt, -RakEnCok, RakEnCok);
            d.kalk += (hedefKalk - d.kalk) * (1f - Mathf.Exp(-dt * (ust ? 9f : 6f)));
            // anahtar: üstündeyken bir derece döner, etiketin salınımına ters yönde çok az eşlik eder (ip çeker)
            float anahtarHedef = -1.1f * d.kalk - 0.1f * d.aci;
            d.anahtarAci += (anahtarHedef - d.anahtarAci) * (1f - Mathf.Exp(-dt * 8f));
            RpAnahtarYaz(d, d.aci, d.kalk, d.anahtarAci);
        }

        static void RpAnahtarYaz(RpAkDurum d, float aci, float kalk, float anahtarAci)
        {
            var r = new Rotate(new Angle(aci, AngleUnit.Degree));
            float sk = 1f + 0.025f * kalk;
            var olcek = new Scale(new Vector3(sk, sk, 1f));
            d.anahtar.style.rotate = new Rotate(new Angle(anahtarAci, AngleUnit.Degree));
            // parlama: dinlenirken resim %95 parlaklıkta, üstüne gelince tam (pirinç hafifçe ışır)
            float p = Mathf.Lerp(0.95f, 1f, kalk);
            d.anahtar.style.unityBackgroundImageTintColor = new Color(p, p, p, 1f);
            d.etiket.style.rotate = r;
            d.etiket.style.scale = olcek;
            // gölge: etiket kalktıkça sağa-aşağı kayar ve koyulaşır; salınımı biraz geriden izler
            d.golge.style.rotate = new Rotate(new Angle(aci * 0.85f, AngleUnit.Degree));
            d.golge.style.scale = olcek;
            d.golge.style.translate = new Translate(3f * kalk, 4f * kalk);
            d.golge.style.opacity = 0.22f * kalk;
        }

        /// <summary>u369: bir yazının ölçüsü (anahtar etiketi ve ana menünün ipucu notu, UiAnaMenuIpucuNot.cs): belirteçlerin (sözcük; Çince / Japonca'da tek tek karakter) eni, boşluk eni ve satır
        /// yüksekliği yazının o anki boyunda (f0); başka boylar orantıyla bulunur.</summary>
        sealed class SigOlcu { public float[] gen; public bool[] bitisik; public bool[] kirilir; public float bosluk, satirY, f0; }

        static SigOlcu SigOlc(Label l)
        {
            if (l == null || string.IsNullOrEmpty(l.text)) return null;
            float f0 = l.resolvedStyle.fontSize;
            if (float.IsNaN(f0) || f0 <= 0f) return null;
            Vector2 Olc(string s) => l.MeasureTextSize(s, 0f, VisualElement.MeasureMode.Undefined, 0f, VisualElement.MeasureMode.Undefined);
            var gen = new System.Collections.Generic.List<float>();
            var bit = new System.Collections.Generic.List<bool>();
            var kir = new System.Collections.Generic.List<bool>();
            var sozcukler = l.text.Replace('\n', ' ').Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            foreach (var w in sozcukler)
            {
                bool cjk = false;
                foreach (char c in w) if ((c >= 0x2E80 && c < 0xA000) || (c >= 0xF900 && c < 0xFB00) || (c >= 0xFF00 && c < 0xFFF0)) { cjk = true; break; }
                if (cjk)
                {
                    for (int i = 0; i < w.Length; i++)
                    {
                        gen.Add(Olc(w[i].ToString()).x);
                        bit.Add(i > 0);
                        kir.Add(true);
                    }
                }
                else { gen.Add(Olc(w).x); bit.Add(false); kir.Add(false); }
            }
            var ag = Olc("Ag");
            float bosluk = Olc("a a").x - Olc("aa").x;
            if (gen.Count == 0 || float.IsNaN(ag.y) || ag.y < 1f) return null;
            for (int i = 0; i < gen.Count; i++) if (float.IsNaN(gen[i])) return null;
            return new SigOlcu { gen = gen.ToArray(), bitisik = bit.ToArray(), kirilir = kir.ToArray(), bosluk = Mathf.Max(0f, bosluk), satirY = ag.y, f0 = f0 };
        }

        /// <summary>Yazı f boyunda aw enine kaç satıra sarılır (Unity'nin sözcük sarması gibi); bir sözcük tek başına sığmıyorsa -1.</summary>
        static int SigSatir(SigOlcu o, float f, float aw)
        {
            float k = f / o.f0;
            int satir = 1;
            float x = 0f;
            for (int i = 0; i < o.gen.Length; i++)
            {
                float w = o.gen[i] * k;
                if (w > aw && !o.kirilir[i]) return -1;
                float ara = x <= 0f || o.bitisik[i] ? 0f : o.bosluk * k;
                if (x > 0f && x + ara + w > aw) { satir++; x = w; }
                else x += ara + w;
            }
            return satir;
        }

        /// <summary>
        /// u369: etiketin yazıları kırmızı çerçevenin içine TAMAMEN sığsın, her dilde. Önce etiketin alanı kullanılır: başlık tek
        /// satırda olabildiğince büyük (14 → 10,5 px), alt yazı başlığın ~%70–80'i ve en çok üç satır; olmuyorsa başlık da iki
        /// satıra kırılır ve ikisi birlikte 8 / 7 px'e kadar küçülür. Ölçü gerçek yazı tipiyle (MeasureTextSize, sözcük sözcük);
        /// metin, alan ya da yazı tipi değişmedikçe yeniden hesaplanmaz (boy değişince gelen yerleşim olayı döngüye girmez).
        /// </summary>
        static void RpAnahtarSigdir(RpAkDurum d)
        {
            if (d.baslik == null || d.yazi.panel == null) return;
            float aw = d.yazi.layout.width, ah = d.yazi.layout.height;
            if (float.IsNaN(aw) || float.IsNaN(ah) || aw < 8f || ah < 8f) return;
            var fd = d.baslik.resolvedStyle.unityFontDefinition;
            string yaziTipi = (fd.fontAsset != null ? fd.fontAsset.name : "") + "/" + (fd.font != null ? fd.font.name : "");
            string anahtar = d.baslik.text + "|" + (d.alt != null ? d.alt.text : "") + "|" + aw.ToString("F1") + "|" + ah.ToString("F1") + "|" + yaziTipi;
            if (anahtar == d.sigAnahtar) return;
            var ob = SigOlc(d.baslik);
            if (ob == null) return;
            var oa = d.alt != null && d.alt.resolvedStyle.display != DisplayStyle.None ? SigOlc(d.alt) : null;
            d.sigAnahtar = anahtar;
            // ölçü payı: yazı tipinin iç boşlukları ve yuvarlama için %4
            float en = aw * 0.96f, boy = ah * 0.96f;
            const float ara = 2f;
            bool Dene(float t, float s, int baslikEnCok)
            {
                int lb = SigSatir(ob, t, en);
                if (lb < 1 || lb > baslikEnCok) return false;
                float h = lb * ob.satirY * t / ob.f0;
                if (oa != null)
                {
                    int la = SigSatir(oa, s, en);
                    if (la < 1 || la > 3) return false;
                    h += ara + la * oa.satirY * s / oa.f0;
                }
                return h <= boy;
            }
            float bt = 8f, bs = 7f;
            bool bulundu = false;
            for (float t = 14f; t >= 10.5f - 0.01f && !bulundu; t -= 0.5f)
                for (float s = Mathf.Min(11f, Mathf.Round(t * 1.6f) * 0.5f); s >= Mathf.Max(8f, t * 0.68f) - 0.01f; s -= 0.5f)
                    if (Dene(t, s, 1)) { bt = t; bs = s; bulundu = true; break; }
            for (float t = 13f; t >= 8f - 0.01f && !bulundu; t -= 0.5f)
                for (float s = Mathf.Min(10f, Mathf.Round(t * 1.64f) * 0.5f); s >= Mathf.Max(7f, t * 0.68f) - 0.01f; s -= 0.5f)
                    if (Dene(t, s, 2)) { bt = t; bs = s; bulundu = true; break; }
            d.baslik.style.fontSize = bt;
            if (d.alt != null) d.alt.style.fontSize = bs;
        }

        /// <summary>
        /// u323: "Şirketi kurmaya geç" düğmesini Kurulum ekranındaki 3B lastik damga ve ıstampaya çevirir (form_damga.png,
        /// form_istampa.png; aynı render). Solda küçük kuruluş formu (not kâğıdı; düğmenin yazıları bunun üstünde), sağda ıstampanın
        /// üstünde damga. Üstüne gelince damga kalkar; tıklanınca RpDamgaBas forma basar.
        /// </summary>
        static void RpDamgaKur(Button b, bool onay = false)
        {
            if (b == null || b.ClassListContains("rp-damga")) return;
            b.AddToClassList("rp-damga");
            // u392 (b): tek eşya: antetli onay kâğıdı, damga kâğıttaki damga yerinde durur, ıstampa yok (RozetToon.uss > .rp-onay)
            if (onay) b.AddToClassList("rp-onay");
            var kagit = new VisualElement { pickingMode = PickingMode.Ignore };
            kagit.AddToClassList("rp-damga-kagit");
            // başlık ve alt yazı formun üstünde: kopyaları (asıllarının rengini VurguDugme satır içi yazıyor; asıllar gizli kalır)
            foreach (var c in b.Children())
            {
                if (!(c is Label l)) continue;
                var k = new Label(l.text) { pickingMode = PickingMode.Ignore };
                foreach (var sinif in l.GetClasses()) k.AddToClassList(sinif);
                k.style.unityFontStyleAndWeight = l.style.unityFontStyleAndWeight;   // U.Kalinlastir satır içi
                k.style.unityFontDefinition = l.style.unityFontDefinition;
                kagit.Add(k);
                l.style.display = DisplayStyle.None;
            }
            var iz = new Label(Dil.L("ONAYLANDI")) { pickingMode = PickingMode.Ignore };
            iz.AddToClassList("rp-damga-iz");
            kagit.Add(iz);
            b.Add(kagit);
            if (!onay)
            {
                var istampa = new VisualElement { pickingMode = PickingMode.Ignore };
                istampa.AddToClassList("rp-damga-istampa");
                istampa.style.backgroundImage = new StyleBackground(Resources.Load<Texture2D>("UI/KurulumToon/form_istampa"));
                b.Add(istampa);
            }
            var damga = new VisualElement { pickingMode = PickingMode.Ignore };
            damga.AddToClassList("rp-damga-govde");
            damga.style.backgroundImage = new StyleBackground(Resources.Load<Texture2D>("UI/KurulumToon/form_damga"));
            b.Add(damga);
        }

        /// <summary>u323: damga ıstampadan kalkar, formun üstüne gider, basar (iz düşer, KurulumSesleri "damga"), geri döner;
        /// sonra son() (kuruluma geçiş). ~0,75 sn; basarken ikinci tık yok sayılır. dx, dy: damganın ıstampadan formdaki iz yerine
        /// gidişi (u392: onay kâğıdında damga zaten yerinde, 0 / 0: kalkar ve olduğu yere basar).</summary>
        static void RpDamgaBas(Button b, Action son, float dx = -148f, float dy = -8f)
        {
            var damga = b?.Q(className: "rp-damga-govde");
            var iz = b?.Q(className: "rp-damga-iz");
            if (damga == null || b.ClassListContains("basiyor")) { son?.Invoke(); return; }
            b.AddToClassList("basiyor");
            float bas = Time.unscaledTime;
            bool bitti = false, izDustu = false;
            const float git = 0.22f, in_ = 0.08f, dur = 0.10f, don = 0.20f;
            b.schedule.Execute(() =>
            {
                if (bitti) return;
                float t = Time.unscaledTime - bas;
                float x, y, sk = 1f;
                if (t < git) { float u = Mathf.SmoothStep(0f, 1f, t / git); x = dx * u; y = dy * u - 26f * Mathf.Sin(Mathf.PI * u); }
                else if (t < git + in_) { float u = (t - git) / in_; x = dx; y = dy + 10f * u; sk = 1f - 0.06f * u; }
                else if (t < git + in_ + dur)
                {
                    x = dx; y = dy + 10f; sk = 0.94f;
                    if (!izDustu)
                    {
                        izDustu = true;
                        if (iz != null) iz.AddToClassList("dustu");
                        KurulumSesleri.Cal("damga");   // dil:yok
                    }
                }
                else if (t < git + in_ + dur + don) { float u = Mathf.SmoothStep(0f, 1f, (t - git - in_ - dur) / don); x = dx * (1f - u); y = (dy + 10f) * (1f - u) - 20f * Mathf.Sin(Mathf.PI * u); }
                else
                {
                    bitti = true;
                    damga.style.translate = new Translate(0f, 0f);
                    damga.style.scale = new Scale(Vector3.one);
                    b.RemoveFromClassList("basiyor");
                    son?.Invoke();
                    return;
                }
                damga.style.translate = new Translate(x, y);
                damga.style.scale = new Scale(new Vector3(sk, sk, 1f));
            }).Every(16);
        }
    }
}
