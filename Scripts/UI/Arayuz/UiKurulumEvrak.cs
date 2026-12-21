using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurulum (şirket kurma) ekranının sağ sütunu için ALTERNATİF görünüm: klipsli panolar yerine masaya üst üste bırakılmış
    /// resmî evrak (deneme; Erman: "sağdaki UI'ları evrak kâğıdı gibi tasarla"). <see cref="KrlEvrak"/> = true iken:
    /// antetli "Şirket Kuruluş Başvuru Formu" (amblem, form / dosya numarası kutusu, ataş), A ve B bölüm sayfaları (altlarında
    /// eğik karbon nüshalar, dosya delikleri, kat izi, zımbalı kartvizit, kurucu imzası) ve delikli koparma şeritli onay kuponu
    /// (lastik damga kupondaki mühür yerine basılır). Kontroller formun alanları: seçenek sırası basılı tablo + tükenmez kalemle
    /// yuvarlak içine alma, oyun türü işaret kutusu + kalem tiki, renkler mürekkep lekesi kartelası, şirket adı çizgi üstüne
    /// el yazısı, sekmeler dosya ayracı. Basılı yazılar daktilo (Latin Modern Mono; Resources/Fonts), doldurulanlar el yazısı.
    /// İşlev ve ağaç aynı (UiKurulum.cs / UiKurulumSahne.cs kurar); burada yalnız süs elemanları eklenir, görünüm
    /// Resources/UI/Arayuz/KurulumEvrak.uss, resimler Resources/UI/KurulumEvrak (python3 Tools/kurulum_evrak.py).
    /// Klasik ve toon sahnede aynı çalışır (soldaki kutular ve pencereler olduğu gibi kalır). Kayda girecek durum yok.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Kurulum ekranının sağ sütunu evrak görünümünde mi. false: bugünkü görünüm (toon'da klipsli form panoları,
        /// klasikte cam paneller) hiç değişmez; bu dosyanın ve KurulumEvrak.uss'in hiçbir şeyi çalışmaz / yüklenmez.</summary>
        static readonly bool KrlEvrak = true;

        /// <summary>Ekran evrak görünümüyle kuruldu (KrlEvrak ve stil dosyası var). KsKokKur yazar, KsSifirla siler.</summary>
        bool ksEvrak;
        Label ksEvrakImza, ksEvrakDosyaNo;

        static StyleSheet ksEvrakStil;
        static StyleSheet KsEvrakStil
        {
            get
            {
                if (ksEvrakStil == null) ksEvrakStil = Resources.Load<StyleSheet>("UI/Arayuz/KurulumEvrak");
                return ksEvrakStil;
            }
        }

        /// <summary>Evrak görünümü açık ve kurulabilir (statik yerlerden: solma dokusunun rengi).</summary>
        static bool KsEvrakAcik => KrlEvrak && KsEvrakStil != null;

        /// <summary>Kâğıdın ortasının düz rengi (Tools/kurulum_evrak.py > KAGIT ile aynı): kayan içeriğin solma şeridi.</summary>
        static readonly Color KsEvrakKagitRenk = new Color(241f / 255f, 231f / 255f, 205f / 255f);

        const string EvrakResim = "UI/KurulumEvrak/";
        const int EvrakLekeCesit = 4, EvrakPerforeNokta = 72;

        /// <summary>KsKokKur'dan (kök kurulurken): evrak açıksa stilini ve "evrak" sınıfını köke ekler.</summary>
        void KsEvrakKokKur(VisualElement kok)
        {
            ksEvrak = KsEvrakAcik;
            ksEvrakImza = ksEvrakDosyaNo = null;
            if (ksEvrak) kok.styleSheets.Add(KsEvrakStil);   // Kurulum3D.uss ve (varsa) KurulumToon.uss'ten sonra
            kok.EnableInClassList("evrak", ksEvrak);
        }

        /// <summary>
        /// KsKagitKur'dan (ekran panele bağlandıktan sonra, bir kez): sağ sütunu evraka çevirir. Sıra önemli: akıştaki ekler
        /// (imza, dipnot) sayfa içeriği kaydırma alanına taşınmadan ÖNCE, mutlak konumlu süsler (kâğıt, delik, ataş) SONRA.
        /// </summary>
        void KsEvrakKur(VisualElement kok)
        {
            var sag = kok.Q(className: "ks-sag");
            if (sag == null || sag.ClassListContains("ev-kuruldu")) return;
            sag.AddToClassList("ev-kuruldu");
            sag.AddToClassList("ev-sag");
            var baslik = sag.Q(className: "ks-baslik");
            var alt = sag.Q(className: "ks-alt");
            var sayfalar = sag.Query(className: "kurulum-sutun").ToList();

            // toon: soldaki kutular (tecrübe) eskisi gibi klipsli pano
            if (ksToon)
            {
                int i = 0;
                kok.Query(className: "kurulum-kutu").ForEach(e => { if (!sag.Contains(e)) KsKagitTak(e, i++); });
            }

            // 1) akıştaki ekler
            if (baslik != null) KsEvrakAntet(baslik);
            for (int i = 0; i < sayfalar.Count; i++) KsEvrakSayfaSonu(sayfalar[i], i);

            // 2) her sayfanın içeriği kendi kâğıdında kayar (pano görünümüyle ortak; başlık sabit, solma şeridi ve "devamı" oku)
            KsKagitKaydir(kok);

            // 3) kâğıtlar ve kırtasiye
            if (baslik != null)
            {
                int taban = KsEvrakKagit(baslik, "pembe", false, 0.5f);
                baslik.Insert(taban, U.Gecirgen(null, "ev-kahve"));
                U.Gecirgen(baslik, "ev-atas");
            }
            for (int i = 0; i < sayfalar.Count; i++)
            {
                var s = sayfalar[i];
                bool ilk = i == 0;
                int taban = KsEvrakKagit(s, ilk ? "sari" : "mavi", !ilk, ilk ? -0.4f : 0.35f);
                if (ilk)
                {
                    s.Insert(taban, U.Gecirgen(null, "ev-delik", "bir"));
                    s.Insert(taban, U.Gecirgen(null, "ev-delik", "iki"));
                }
                else U.Gecirgen(s, "ev-atas");
                U.Gecirgen(s, "ev-kat");
                var b = s.Q<Label>(className: "kurulum-kutu-baslik");
                if (b != null)
                {
                    U.Kalin(b, ilk ? "A" : "B", "ev-rozet");   // dil:yok
                    U.Kalin(b, ilk ? Dil.L("BÖLÜM A · 1/2") : Dil.L("BÖLÜM B · 2/2"), "ev-bolum");
                }
            }
            if (alt != null)
            {
                int taban = KsEvrakKagit(alt, null, false, -0.25f);
                var perfore = U.Gecirgen(null, "ev-perfore");
                for (int i = 0; i < EvrakPerforeNokta; i++) U.Gecirgen(perfore, "ev-nokta");
                alt.Insert(taban, perfore);
                var yuva = alt.Q(className: "kurulum-yuva");
                var ye = yuva != null ? yuva.Q<Label>(className: "masa-etiket") : null;
                if (ye != null) U.Kalin(ye, "C", "ev-rozet");   // dil:yok
            }
            var kart = sag.Q(className: "kurulum-onizleme");
            if (kart != null) U.Gecirgen(kart, "ev-zimba");

            // 4) kontroller formun alanları
            KsEvrakSecimler(sag);
            KsEvrakLekeler();

            // 5) lastik damga (pano görünümüyle ortak); kutuda sıra: başlık, yuva satırı, altta el yazısı ipucu
            KsDamgaKur(kok);
            if (alt != null)
            {
                var ipucu = alt.Q(className: "ks-damga-ipucu");
                if (ipucu != null) ipucu.BringToFront();
            }

            KsEvrakYazi(kok);
            KsEvrakCanli();
            sag.schedule.Execute(KsEvrakCanli).Every(200);
        }

        /// <summary>Paneli kâğıda çevirir: en alta (varsa) eğik renkli alt nüsha, üstüne kâğıt; panele çok hafif eğiklik.
        /// Döner: içerikten önce duran süs elemanlarının sayısı (kâğıdın hemen üstüne, içeriğin altına eklenecekler buraya).</summary>
        static int KsEvrakKagit(VisualElement panel, string altNusha, bool kivrik, float egik)
        {
            panel.style.rotate = new Rotate(new Angle(egik, AngleUnit.Degree));
            var kagit = U.Gecirgen(null, "ev-kagit", kivrik ? "kivrik" : null);
            panel.Insert(0, kagit);
            if (altNusha == null) return 1;
            panel.Insert(0, U.Gecirgen(null, "ev-alt", altNusha));
            return 2;
        }

        /// <summary>Başlık paneli antetli kâğıt: amblem + kurum satırları, çift çizgi, basılı form başlığı (eski başlık yanında el
        /// yazısı not olarak kalır), sağ üstte form / dosya numarası kutusu.</summary>
        void KsEvrakAntet(VisualElement baslik)
        {
            var yazilar = baslik.Q(className: "kurulum-ust-yazilar");
            if (yazilar == null) return;
            var etiket = yazilar.Q<Label>(className: "kurulum-ust-etiket");
            var eski = yazilar.Q<Label>(className: "kurulum-baslik");

            var antet = U.Gecirgen(null, "ev-antet");
            yazilar.Insert(0, antet);
            U.Gecirgen(antet, "ev-amblem");
            var ay = U.Gecirgen(antet, "ev-antet-yazilar");
            if (etiket != null) ay.Add(etiket);   // "ORDER PLEASE · YENİ OYUN" antetin üst satırı
            U.Kalin(ay, Dil.L("KURYE İŞLETMELERİ SİCİL MÜDÜRLÜĞÜ"), "ev-kurum");
            yazilar.Insert(1, U.Gecirgen(null, "ev-cift-cizgi"));
            var sira = U.Gecirgen(null, "ev-baslik-sira");
            yazilar.Insert(2, sira);
            U.Kalin(sira, Dil.L("ŞİRKET KURULUŞ BAŞVURU FORMU"), "ev-form-baslik");
            if (eski != null) sira.Add(eski);     // "Kurye Şirketini Kur": tükenmez kalemle düşülmüş not

            var no = U.Gecirgen(baslik, "ev-formno");
            var s1 = U.Gecirgen(no, "ev-formno-sira", "ilk");
            U.Kalin(s1, Dil.L("FORM NO"), "ev-formno-ad");
            U.Kalin(s1, "KŞ-1", "ev-formno-deger");   // dil:yok
            var s2 = U.Gecirgen(no, "ev-formno-sira");
            U.Kalin(s2, Dil.L("DOSYA NO"), "ev-formno-ad");
            ksEvrakDosyaNo = U.Kalin(s2, "", "ev-formno-deger", "numarator");
        }

        /// <summary>Sayfanın sonuna (kayan içeriğin içinde): A'da kurucu imzası, B'de formun dipnotu.</summary>
        void KsEvrakSayfaSonu(VisualElement sayfa, int sira)
        {
            if (sira == 0)
            {
                var imza = U.Gecirgen(sayfa, "ev-imza");
                U.Kalin(imza, Dil.L("KURUCU İMZASI"), "masa-etiket", "ev-imza-etiket");
                var cizgi = U.Gecirgen(imza, "ev-imza-cizgi");
                ksEvrakImza = U.Yazi(cizgi, "", "ev-imza-yazi");
            }
            else U.Yazi(sayfa, Dil.L("Form KŞ-1 · İki nüsha düzenlenir; bir nüshası başvuru sahibinde kalır."), "ev-dipnot");
        }

        /// <summary>Seçenek sırası (zorluk, anlatıcı, yuva): her hücreye kalem dairesi (yalnız seçilide görünür; USS). Oyun türü
        /// karoları: basılı işaret kutusu ve kalem tiki. Dairenin yeri ve eni yazıya göre (KsEvrakCanli).</summary>
        readonly List<KeyValuePair<Label, VisualElement>> ksEvrakDaireler = new List<KeyValuePair<Label, VisualElement>>();

        void KsEvrakSecimler(VisualElement sag)
        {
            ksEvrakDaireler.Clear();
            sag.Query<Label>(className: "secenek").ForEach(l =>
            {
                if (l.parent != null && l.parent.ClassListContains("kurulum-sekmeler")) return;   // sekmeler dosya ayracı
                ksEvrakDaireler.Add(new KeyValuePair<Label, VisualElement>(l, U.Gecirgen(l, "ev-daire")));
            });
            sag.Query<Label>(className: "kurulum-karo").ForEach(l =>
            {
                U.Gecirgen(l, "ev-kutu");
                U.Gecirgen(l, "ev-tik");
            });
        }

        /// <summary>Hazır renk kutuları mürekkep lekesi olur: kutunun satır içi zemin rengi silinir, beyaz leke resmi o renge
        /// boyanır; üstüne kontur + ıslak parlama, seçilide kalem halkası (USS). Resimler yoksa kutular olduğu gibi kalır.</summary>
        void KsEvrakLekeler()
        {
            var leke = new Texture2D[EvrakLekeCesit];
            var cizgi = new Texture2D[EvrakLekeCesit];
            for (int k = 0; k < EvrakLekeCesit; k++)
            {
                leke[k] = Resources.Load<Texture2D>(EvrakResim + "leke_" + (k + 1));         // dil:yok
                cizgi[k] = Resources.Load<Texture2D>(EvrakResim + "leke_cizgi_" + (k + 1));  // dil:yok
                if (leke[k] == null || cizgi[k] == null) return;
            }
            for (int h = 0; h < RenkTuru; h++)
            {
                for (int i = 0; i < Presets.Length; i++)
                {
                    var kutu = kurulumRenkler[h * Presets.Length + i];
                    if (kutu == null || kutu.Q(className: "ev-halka") != null) continue;
                    int k = (i * 7 + h * 3) % EvrakLekeCesit;      // komşular farklı leke
                    kutu.style.backgroundColor = Color.clear;
                    kutu.style.backgroundImage = new StyleBackground(leke[k]);
                    kutu.style.unityBackgroundImageTintColor = Presets[i];
                    var ust = U.Gecirgen(kutu, "ev-leke-cizgi");
                    ust.style.backgroundImage = new StyleBackground(cizgi[k]);
                    U.Gecirgen(kutu, "ev-halka");
                }
                var ozel = kurOzelRenk[h];
                if (ozel != null && ozel.Q(className: "ev-halka") == null) U.Gecirgen(ozel, "ev-halka");
            }
        }

        /// <summary>Saniyede 5 kez: imza (şirket adı yazdıkça değişir), dosya numarası (seçili yuvaya göre) ve kalem dairelerinin
        /// yazıya oturması. Değişmeyen değer yeniden yazılmaz.</summary>
        void KsEvrakCanli()
        {
            if (!ksEvrak) return;
            if (ksEvrakImza != null)
            {
                string ad = (companyName ?? "").Trim();
                if (ksEvrakImza.text != ad) ksEvrakImza.text = ad;
            }
            if (ksEvrakDosyaNo != null)
            {
                string no = System.DateTime.Now.Year + "/" + (411 + newGameSlot).ToString("0000");   // dil:yok
                if (ksEvrakDosyaNo.text != no) ksEvrakDosyaNo.text = no;
            }
            foreach (var kv in ksEvrakDaireler)
            {
                var l = kv.Key;
                var d = kv.Value;
                if (l == null || l.panel == null || !l.ClassListContains("secili")) continue;
                float w = l.layout.width;
                if (float.IsNaN(w) || w < 4f) continue;
                Vector2 yazi = l.MeasureTextSize(l.text, 0f, VisualElement.MeasureMode.Undefined, 0f, VisualElement.MeasureMode.Undefined);
                float en = Mathf.Clamp(yazi.x + 28f, 44f, w + 6f);
                float sol = (w - en) * 0.5f;
                if (Mathf.Abs(d.style.width.value.value - en) > 0.5f || d.style.width.keyword != StyleKeyword.Undefined) d.style.width = en;
                if (Mathf.Abs(d.style.left.value.value - sol) > 0.5f || d.style.left.keyword != StyleKeyword.Undefined) d.style.left = sol;
            }
        }

        // ------------------------------------------------------------------ yazı tipleri
        // Basılı yazı daktilo, doldurulan el yazısı. Yazı tipleri satır içi verilir (U.Kalin her yazıya satır içi yazı tipi
        // koyar, USS ezemez). Toon'da ana menüyle ortak el yazısı taraması (AmToonYaziUygula) daktilo yazılarını geri
        // çevireceği için evrakta onun yerine bu tarama çalışır: sağ sütunun dışında aynı kural, içinde sınıfa göre seçim.

        static Font evDaktilo, evDaktiloKalin, evDaktiloSecim;
        static bool evYaziArandi;

        static readonly string[] EvSinifDaktiloKalin =
        {
            "ev-rozet", "ev-bolum", "ev-kurum", "ev-form-baslik", "ev-formno-ad", "ev-formno-deger", "masa-etiket",
            "kurulum-kutu-baslik", "kurulum-gelistirici", "kurulum-renk-arti", "kurulum-kanal-deger",
        };
        static readonly string[] EvSinifDaktiloSecim = { "secenek", "kurulum-karo", "ks-damga-baslik" };
        static readonly string[] EvSinifDaktilo =
        {
            "kurulum-hikaye", "kurulum-aciklama", "kurulum-not", "kurulum-oniz-alt", "ks-damga-yuva", "kurulum-yuva-uyari",
            "ev-dipnot", "kurulum-kanal-ad",
        };
        static readonly string[] EvSinifElKalin = { "kurulum-baslik", "kurulum-oniz-ad", "ks-damga-iz-yazi" };

        static void KsEvrakYaziAra()
        {
            if (evYaziArandi && evDaktilo != null) return;
            evYaziArandi = true;
            evDaktilo = Resources.Load<Font>("Fonts/lmmonoprop10-regular");        // gövde: orantılı daktilo
            evDaktiloKalin = Resources.Load<Font>("Fonts/lmmonolt10-bold");        // başlık, etiket: eş aralıklı kalın
            evDaktiloSecim = Resources.Load<Font>("Fonts/lmmonoproplt10-bold");    // seçenekler: orantılı kalın
            if (evDaktiloKalin == null) evDaktiloKalin = evDaktiloSecim;
            if (evDaktiloSecim == null) evDaktiloSecim = evDaktiloKalin;
            if (evDaktilo == null) evDaktilo = evDaktiloSecim;
        }

        static bool KsEvrakSinifVar(VisualElement e, string[] siniflar)
        {
            foreach (var s in siniflar) if (e.ClassListContains(s)) return true;
            return false;
        }

        /// <summary>KsKokKur'dan: yazı tiplerini uygular ve sonradan kurulan yazılar için saniyede bir yineler.</summary>
        void KsEvrakYaziKur(VisualElement kok)
        {
            KsEvrakYazi(kok);
            kok.schedule.Execute(() => KsEvrakYazi(kok)).Every(1000);
        }

        void KsEvrakYazi(VisualElement kok)
        {
            if (kok == null || UITheme.DilYaziTipi(Dil.Aktif) != null) return;   // dilin kendi (sistem) yazı tipi: dokunma
            KsEvrakYaziAra();
            Font el = AnaMenuGorselleri.ToonYazi, elKalin = AnaMenuGorselleri.ToonYaziKalin;
            if (el == null) return;
            if (elKalin == null) elKalin = el;
            Font interKalin = UITheme.UIFontBold;
            var sag = kok.Q(className: "ev-sag");
            if (ksToon) KsEvrakYaziVer(kok, el);
            if (sag != null)
            {
                KsEvrakYaziVer(sag, el);
                var ad = sag.Q<TextField>(className: "kurulum-ad");   // giriş alanının iç yazısı kökünden miras alır
                if (ad != null) KsEvrakYaziVer(ad, el);
            }
            kok.Query<TextElement>().ForEach(t =>
            {
                bool sagda = sag != null && sag.Contains(t);
                if (!sagda && !ksToon) return;                        // klasik: sağ sütunun dışına dokunma
                Font f = t.style.unityFontDefinition.value.font;
                Font istenen = null;
                if (sagda)
                {
                    if (KsEvrakSinifVar(t, EvSinifDaktiloKalin)) istenen = evDaktiloKalin;
                    else if (KsEvrakSinifVar(t, EvSinifDaktiloSecim)) istenen = evDaktiloSecim;
                    else if (KsEvrakSinifVar(t, EvSinifDaktilo)) istenen = evDaktilo;
                    else if (KsEvrakSinifVar(t, EvSinifElKalin)) istenen = elKalin;
                }
                if (istenen == null)
                {
                    // ana menüdeki kural (AmToonYaziUygula): miras alan ya da zaten el yazısı olan kalır; kalın Inter → kalın el yazısı
                    if (f == null || f == el || f == elKalin) return;
                    istenen = interKalin != null && f == interKalin ? elKalin : el;
                }
                if (f != istenen) KsEvrakYaziVer(t, istenen);
            });
        }

        static void KsEvrakYaziVer(VisualElement e, Font f)
        {
            if (f == null || e.style.unityFontDefinition.value.font == f) return;
            e.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(f));
        }
    }
}
