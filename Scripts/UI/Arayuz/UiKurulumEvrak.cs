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
    /// Klasik ve toon sahnede aynı çalışır (soldaki kutular ve geliştirici testi penceresi olduğu gibi kalır).
    /// "Nasıl oynanır?" penceresi de aynı dilde bir bilgilendirme yazısı (KsEvrakNasilKur): antet, form no KŞ-0, numaralı
    /// talimat listesi, altta delikli koparma şeritli "EK · KISAYOLLAR", ataş, zımba, köşede "× KAPAT" etiketi.
    /// Kâğıtlar ve kırtasiye 3B modelden çizilir (Tools/Blender/kurulum_evrak_3b.py; klasik set Resources/UI/KurulumEvrak,
    /// toon set .../KurulumEvrak/Toon; USS kökteki "toon" sınıfına göre seçer); kalem / mürekkep işaretleri 2B kalır.
    /// Kayda girecek durum yok.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Kurulum ekranının sağ sütunu evrak görünümünde mi. false: bugünkü görünüm (toon'da klipsli form panoları,
        /// klasikte cam paneller) hiç değişmez; bu dosyanın ve KurulumEvrak.uss'in hiçbir şeyi çalışmaz / yüklenmez.</summary>
        static readonly bool KrlEvrak = true;

        /// <summary>Ekran evrak görünümüyle kuruldu (KrlEvrak ve stil dosyası var). KsKokKur yazar, KsSifirla siler.</summary>
        bool ksEvrak;
        Label ksEvrakImza, ksEvrakDosyaNo;
        /// <summary>"Nasıl oynanır?" kâğıdı (KsEvrakNasilKur): yazı tipi taraması sağ sütun gibi buna da bakar.</summary>
        VisualElement ksEvrakNasil;
        /// <summary>u395: geliştirici testi penceresinin evrak kâğıdı (yazı tipi taraması için; yoksa null).</summary>
        VisualElement ksEvrakTest;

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
            ksEvrakNasil = null;
            ksEvrakTest = null;
            ksEvrakKarolar.Clear();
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
                U.Gecirgen(baslik, "ev-lif");
                U.Gecirgen(baslik, "ev-atas");
            }
            for (int i = 0; i < sayfalar.Count; i++)
            {
                var s = sayfalar[i];
                bool ilk = i == 0;
                int taban = KsEvrakKagit(s, ilk ? "sari" : "mavi", !ilk, ilk ? -0.4f : 0.35f, ilk ? "v2" : null);
                U.Gecirgen(s, "ev-lif");
                if (ilk)
                {
                    // delikler lifin üstünde (delikten arkadaki masa görünür)
                    U.Gecirgen(s, "ev-delik", "bir");
                    U.Gecirgen(s, "ev-delik", "iki");
                }
                else U.Gecirgen(s, "ev-atas");
                var b = s.Q<Label>(className: "kurulum-kutu-baslik");
                if (b != null)
                {
                    U.Kalin(b, ilk ? "A" : "B", "ev-rozet");   // dil:yok
                    U.Kalin(b, ilk ? Dil.L("BÖLÜM A · 1/2") : Dil.L("BÖLÜM B · 2/2"), "ev-bolum");
                }
            }
            if (alt != null)
            {
                int taban = KsEvrakKagit(alt, null, false, -0.25f, "v3");
                var perfore = U.Gecirgen(null, "ev-perfore");
                for (int i = 0; i < EvrakPerforeNokta; i++) U.Gecirgen(perfore, "ev-nokta");
                alt.Insert(taban, perfore);
                U.Gecirgen(alt, "ev-lif");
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
        /// cesit: kâğıdın 3B çiziminin çeşidi ("v2", "v3": köşeleri başka başka kalkmış yapraklar; null = ilki); kıvrık köşeli
        /// sayfanın tek çeşidi var. Kâğıt lifi ayrı, döşenen bir katman (.ev-lif): içerik kurulduktan SONRA eklenir (solma
        /// şeridinin de üstünde kalsın; kâğıdın ortası dokuda düz renk).
        /// Döner: içerikten önce duran süs elemanlarının sayısı (kâğıdın hemen üstüne, içeriğin altına eklenecekler buraya).</summary>
        static int KsEvrakKagit(VisualElement panel, string altNusha, bool kivrik, float egik, string cesit = null)
        {
            panel.style.rotate = new Rotate(new Angle(egik, AngleUnit.Degree));
            var kagit = U.Gecirgen(null, "ev-kagit", kivrik ? "kivrik" : cesit);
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
            // u395: amblem ve "KURYE İŞLETMELERİ SİCİL MÜDÜRLÜĞÜ" satırı yok (kullanıcı isteği); antette yalnız üst satır
            var ay = U.Gecirgen(antet, "ev-antet-yazilar");
            if (etiket != null) ay.Add(etiket);   // "ORDER PLEASE · YENİ OYUN" antetin üst satırı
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
            ksEvrakKarolar.Clear();
            sag.Query<Label>(className: "kurulum-karo").ForEach(l =>
            {
                U.Gecirgen(l, "ev-kutu");
                U.Gecirgen(l, "ev-tik");
                ksEvrakKarolar.Add(new EvKaro { yazi = l });
            });
        }

        // Oyun türü kutuları (iki sütun): adlar dile göre çok değişir ("Klasik" … "Tägliche Herausforderung"). Düzen yazının
        // sarılınca uzamasına güvenmez (u390'da üç satıra taşan ad satırın dışına çıkıp üsttekinin üstüne biniyordu): her
        // kutunun yazısı kendi eninde ölçülür; iki satırı aşıyorsa ya da en uzun sözcük sığmıyorsa yazı boyu yarım yarım küçülür
        // (en az EvKaroEnAz), satırın boyu en uzun kutusuna göre KODDAN verilir.
        sealed class EvKaro { public Label yazi; public float en = -1f, boy; public int tur; }
        readonly List<EvKaro> ksEvrakKarolar = new List<EvKaro>();
        const float EvKaroEnAz = 9f, EvKaroSatirEnAz = 26f, EvKaroDikeyPay = 8f;
        const int EvKaroSatir = 2;

        static bool EvBoslukYok(string s)
        {
            foreach (char c in s) if (c >= 0x2E80) return true;   // Çince / Japonca / Korece: sözcük arası yok, her yerden bölünür
            return false;
        }

        void KsEvrakKaroSigdir()
        {
            for (int i = 0; i < ksEvrakKarolar.Count; i++)
            {
                var k = ksEvrakKarolar[i];
                var l = k.yazi;
                if (l == null || l.panel == null) continue;
                float w = l.contentRect.width;
                if (float.IsNaN(w) || w < 8f) continue;
                if (k.en >= 0f && w > k.en + 2f && l.style.fontSize.keyword != StyleKeyword.Null)
                {
                    // kutu genişledi (pencere büyüdü): yazı boyu USS'tekine döner, bir sonraki turda yeniden sığdırılır
                    l.style.fontSize = StyleKeyword.Null;
                    k.en = w;
                    k.tur = 0;
                    continue;
                }
                k.en = w;
                string m = l.text ?? "";
                float tekSatir = l.MeasureTextSize("Ağ", 0f, VisualElement.MeasureMode.Undefined, 0f, VisualElement.MeasureMode.Undefined).y;   // dil:yok
                if (tekSatir < 1f) continue;
                Vector2 sarili = l.MeasureTextSize(m, w, VisualElement.MeasureMode.AtMost, 0f, VisualElement.MeasureMode.Undefined);
                int satir = Mathf.Max(1, Mathf.RoundToInt(sarili.y / tekSatir));
                float sozcuk = 0f;
                if (!EvBoslukYok(m))
                    foreach (var s in m.Split(' '))
                        if (s.Length > 0) sozcuk = Mathf.Max(sozcuk, l.MeasureTextSize(s, 0f, VisualElement.MeasureMode.Undefined, 0f, VisualElement.MeasureMode.Undefined).x);
                float yaziBoy = l.resolvedStyle.fontSize;
                if ((satir > EvKaroSatir || sozcuk > w + 0.5f) && yaziBoy > EvKaroEnAz + 0.01f && k.tur < 12)
                {
                    l.style.fontSize = Mathf.Max(EvKaroEnAz, yaziBoy - 0.5f);   // ölçüm bir sonraki turda yeni boyla yinelenir
                    k.tur++;
                }
                k.boy = sarili.y;
            }
            // satır boyu: satırdaki en uzun yazı + pay (kutucuk yazı bloğunun dikey ortasında: .ev-kutu top 50%)
            for (int i = 0; i < ksEvrakKarolar.Count; i++)
            {
                var sira = ksEvrakKarolar[i].yazi != null ? ksEvrakKarolar[i].yazi.parent : null;
                if (sira == null || (i > 0 && ksEvrakKarolar[i - 1].yazi != null && ksEvrakKarolar[i - 1].yazi.parent == sira)) continue;
                float boy = EvKaroSatirEnAz;
                for (int j = i; j < ksEvrakKarolar.Count && ksEvrakKarolar[j].yazi != null && ksEvrakKarolar[j].yazi.parent == sira; j++)
                    boy = Mathf.Max(boy, Mathf.Ceil(ksEvrakKarolar[j].boy + EvKaroDikeyPay));
                if (sira.style.minHeight.keyword != StyleKeyword.Undefined || Mathf.Abs(sira.style.minHeight.value.value - boy) > 0.5f)
                    sira.style.minHeight = boy;
            }
        }

        // ------------------------------------------------------------------ "Nasıl oynanır?": bilgilendirme yazısı

        /// <summary>
        /// "Nasıl oynanır?" penceresinin evrak görünümü (UiKurulum.cs > NasilPenceresiKur, ksEvrak iken). Perde (karartma), aç / kapa
        /// (kurNasilAcik; Esc: UiAnaMenu.cs) ve içerik (NasilMaddeleri, kısayol satırı) aynı; kart ahşap pano yerine kıvrık köşeli
        /// bir bilgilendirme yazısı: antet + form no KŞ-0, daktilo başlık (eski alt başlık yanında kalem notu), numaralı talimat
        /// listesi (kayar), altta delikli koparma şeridiyle "EK · KISAYOLLAR", sol üstte zımba, üstte ataş, sağ üst köşede
        /// iliştirilmiş "× KAPAT" etiketi. modal-kart / kurulum-pencere sınıfları YOK: pano kuralları (Kurulum3D.uss,
        /// KurulumToon.uss) buna dokunmaz; görünüm KurulumEvrak.uss > ".ev-pencere". Kapalı kurulur.
        /// </summary>
        VisualElement KsEvrakNasilKur(VisualElement ust)
        {
            var perde = U.El(ust, "kurulum-perde", "ev-perde");
            perde.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            var kart = U.El(perde, "ev-pencere");
            ksEvrakNasil = kart;
            KsEvrakKagit(kart, "sari", true, -0.5f);

            KsEvrakPencereBas(kart, Dil.L("ORDER PLEASE · BİLGİLENDİRME"), "KŞ-0", Dil.L("Bu oyunda ne yapacaksın?"), Dil.L("Kısa rehber"));   // dil:yok

            var govde = KurKaydir(kart, "ev-pencere-govde");
            var maddeler = NasilMaddeleri;
            for (int i = 0; i < maddeler.Length; i++)
            {
                var s = U.Gecirgen(govde, "ev-madde");
                U.Kalin(s, (i + 1) + ".", "ev-madde-no");   // dil:yok
                U.Yazi(s, maddeler[i], "ev-madde-yazi");
            }

            // ek: delikli şeritle ayrılmış koparma kuponu (kaymaz, hep görünür)
            var ek = U.Gecirgen(kart, "ev-ek");
            var perfore = U.Gecirgen(ek, "ev-perfore");
            for (int i = 0; i < EvrakPerforeNokta; i++) U.Gecirgen(perfore, "ev-nokta");
            U.Kalin(ek, Dil.L("EK · KISAYOLLAR"), "ev-ek-baslik");
            U.Yazi(ek, Dil.L("Boşluk: duraklat · 1–8: hız · H: sipariş yoğunluğu · F10: fotoğraf modu · Esc: menü. Oyun her gece kendini kaydeder."),
                   "ev-ek-yazi");

            U.Gecirgen(kart, "ev-lif");
            U.Gecirgen(kart, "ev-zimba");
            U.Gecirgen(kart, "ev-atas");
            // Kapat: kâğıdın sağ üst köşesine iliştirilmiş küçük kırmızı çerçeveli etiket
            string kapatYazi = Dil.L("KAPAT");
            var kapat = U.Kalin(kart, "× " + kapatYazi, "ev-kapat");   // dil:yok
            U.Tikla(kapat, () => kurNasilAcik = false);

            U.Goster(perde, false);
            return perde;
        }

        /// <summary>Evrak pencerelerinin (Nasıl oynanır?, geliştirici testi) başı: antetin üst satırı, sağ üstte form no kutusu
        /// (FORM NO / SAYFA 1/1), çift çizgi, daktilo başlık ve yanında tükenmez kalem notu.</summary>
        static void KsEvrakPencereBas(VisualElement kart, string ustEtiket, string formNo, string baslik, string elNot)
        {
            var antet = U.Gecirgen(kart, "ev-antet");
            var ay = U.Gecirgen(antet, "ev-antet-yazilar");
            U.Kalin(ay, ustEtiket, "ev-ust-etiket");
            var no = U.Gecirgen(kart, "ev-formno");
            var s1 = U.Gecirgen(no, "ev-formno-sira", "ilk");
            U.Kalin(s1, Dil.L("FORM NO"), "ev-formno-ad");
            U.Kalin(s1, formNo, "ev-formno-deger");
            var s2 = U.Gecirgen(no, "ev-formno-sira");
            U.Kalin(s2, Dil.L("SAYFA"), "ev-formno-ad");
            U.Kalin(s2, "1/1", "ev-formno-deger");    // dil:yok
            U.Gecirgen(kart, "ev-cift-cizgi");
            var sira = U.Gecirgen(kart, "ev-baslik-sira");
            U.Kalin(sira, baslik, "ev-form-baslik");
            if (!string.IsNullOrEmpty(elNot)) U.Kalin(sira, elNot, "ev-el-not");
        }

        /// <summary>
        /// u395: "Geliştirici: otomatik test" penceresinin evrak görünümü (UiKurulum.cs > TestPenceresiKur, ksEvrak iken): "Nasıl
        /// oynanır?" ile aynı kıvrık köşeli kâğıt (mavi alt nüsha), form no KŞ-T, sağ üstte "× KAPAT" etiketi. İçerik (TestBolumu)
        /// Yazici ile her kare govde'ye yazılır; seçimler fosforlu kalem, başlat düğmesi kırmızı damga (KurulumEvrak.uss >
        /// ".ev-pencere.ev-test"). Kapalı kurulur.
        /// </summary>
        VisualElement KsEvrakTestKur(VisualElement ust, System.Action kapat, out ScrollView govde)
        {
            var perde = U.El(ust, "kurulum-perde", "ev-perde");
            perde.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            var kart = U.El(perde, "ev-pencere", "ev-test");
            ksEvrakTest = kart;
            KsEvrakKagit(kart, "mavi", true, 0.4f);
            KsEvrakPencereBas(kart, Dil.L("ORDER PLEASE · GELİŞTİRİCİ"), "KŞ-T", Dil.L("Geliştirici: otomatik test"), Dil.L("Bot oynar, rapor yazar"));   // dil:yok
            govde = KurKaydir(kart, "ev-pencere-govde");
            U.Gecirgen(kart, "ev-lif");
            U.Gecirgen(kart, "ev-zimba");
            U.Gecirgen(kart, "ev-atas");
            var kapatEtiket = U.Kalin(kart, "× " + Dil.L("KAPAT"), "ev-kapat");   // dil:yok
            U.Tikla(kapatEtiket, () => kapat?.Invoke());
            U.Goster(perde, false);
            return perde;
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
                // zemin / desen renginin "Otomatik" (A) kutusu: basılı küçük kutu olarak kalır (zemini koddan), seçiliyken kalem halkası
                var oto = kurOtoRenk[h];
                if (oto != null && oto.Q(className: "ev-halka") == null) U.Gecirgen(oto, "ev-halka");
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
            KsEvrakKaroSigdir();
        }

        // ------------------------------------------------------------------ yazı tipleri
        // Basılı yazı daktilo, doldurulan el yazısı. Yazı tipleri satır içi verilir (U.Kalin her yazıya satır içi yazı tipi
        // koyar, USS ezemez). Toon'da ana menüyle ortak el yazısı taraması (AmToonYaziUygula) daktilo yazılarını geri
        // çevireceği için evrakta onun yerine bu tarama çalışır: sağ sütunun dışında aynı kural, içinde sınıfa göre seçim.

        static Font evDaktilo, evDaktiloKalin, evDaktiloSecim;
        static bool evYaziArandi;
        static Dil.Tur evYaziDil;

        /// <summary>Tek satırlık yazıların sığdırılırken inebileceği en küçük boy (USS boyuna oranla; KsEvrakTekSatirSigdir).</summary>
        const float EvTekSatirEnAzOran = 0.62f;

        static readonly string[] EvSinifDaktiloKalin =
        {
            "ev-rozet", "ev-bolum", "ev-kurum", "ev-form-baslik", "ev-formno-ad", "ev-formno-deger", "masa-etiket",
            "kurulum-kutu-baslik", "kurulum-gelistirici", "kurulum-renk-arti", "kurulum-kanal-deger",
            "ev-ust-etiket", "ev-madde-no", "ev-ek-baslik", "ev-kapat",
        };
        static readonly string[] EvSinifDaktiloSecim = { "secenek", "kurulum-karo", "ks-damga-baslik" };
        static readonly string[] EvSinifDaktilo =
        {
            "kurulum-hikaye", "kurulum-aciklama", "kurulum-not", "kurulum-oniz-alt", "ks-damga-yuva", "kurulum-yuva-uyari",
            "ev-dipnot", "kurulum-kanal-ad", "ev-madde-yazi", "ev-ek-yazi",
        };
        /// <summary>Test kâğıdındaki Yazici öğeleri: bölüm başlıkları ve onay yazısı kalın daktilo, metinler daktilo (seçimler "secenek").</summary>
        static readonly string[] EvSinifTestKalin = { "bolum-yazi", "onay-yazi", "yz-dugme" };
        static readonly string[] EvSinifTestDaktilo = { "kucuk", "yz-metin" };
        static readonly string[] EvSinifElKalin = { "kurulum-baslik", "kurulum-oniz-ad", "ks-damga-iz-yazi", "ev-el-not" };

        static void KsEvrakYaziAra()
        {
            if (evYaziArandi && evDaktilo != null && evYaziDil == Dil.Aktif) return;
            evYaziArandi = true;
            evYaziDil = Dil.Aktif;
            if (Dil.Aktif == Dil.Tur.Russkiy)
            {
                // u394: Latin Modern Mono'da Kiril harf yok (Rusçada evrak yazıları boş görünüyordu): Kiril'i olan eş aralıklı
                // daktilo Anonymous Pro (SIL OFL 1.1; Resources/Fonts/AnonymousPro-OFL.txt)
                evDaktilo = Resources.Load<Font>("Fonts/AnonymousPro-Regular");
                evDaktiloKalin = evDaktiloSecim = Resources.Load<Font>("Fonts/AnonymousPro-Bold");
                if (evDaktilo != null || evDaktiloKalin != null)
                {
                    if (evDaktiloKalin == null) evDaktiloKalin = evDaktiloSecim = evDaktilo;
                    if (evDaktilo == null) evDaktilo = evDaktiloKalin;
                    return;
                }
            }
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
            var nasil = ksEvrakNasil;
            if (nasil != null) KsEvrakYaziVer(nasil, el);
            var test = ksEvrakTest;
            if (test != null && test.panel == null) test = ksEvrakTest = null;
            if (test != null) KsEvrakYaziVer(test, el);
            kok.Query<TextElement>().ForEach(t =>
            {
                // evrak kâğıtları: sağ sütun ve "Nasıl oynanır?" yazısı
                bool testte = test != null && test.Contains(t);
                bool sagda = (sag != null && sag.Contains(t)) || (nasil != null && nasil.Contains(t)) || testte;
                if (!sagda && !ksToon) return;                        // klasik: evrak kâğıtlarının dışına dokunma
                Font f = t.style.unityFontDefinition.value.font;
                Font istenen = null;
                if (sagda)
                {
                    if (KsEvrakSinifVar(t, EvSinifDaktiloKalin)) istenen = evDaktiloKalin;
                    else if (KsEvrakSinifVar(t, EvSinifDaktiloSecim)) istenen = evDaktiloSecim;
                    else if (KsEvrakSinifVar(t, EvSinifDaktilo)) istenen = evDaktilo;
                    else if (KsEvrakSinifVar(t, EvSinifElKalin)) istenen = elKalin;
                    else if (testte && KsEvrakSinifVar(t, EvSinifTestKalin)) istenen = evDaktiloKalin;
                    else if (testte && KsEvrakSinifVar(t, EvSinifTestDaktilo)) istenen = evDaktilo;
                }
                if (istenen == null)
                {
                    // ana menüdeki kural (AmToonYaziUygula): miras alan ya da zaten el yazısı olan kalır; kalın Inter → kalın el yazısı
                    if (f == null || f == el || f == elKalin) return;
                    istenen = interKalin != null && f == interKalin ? elKalin : el;
                }
                if (f != istenen) KsEvrakYaziVer(t, istenen);
            });
            if (sag != null) KsEvrakTekSatirSigdir(sag);
            if (nasil != null) KsEvrakTekSatirSigdir(nasil);
            if (test != null) KsEvrakTekSatirSigdir(test);
        }

        /// <summary>
        /// u395: evrak kâğıtlarındaki TEK SATIRLIK (white-space: nowrap) bütün yazıları yerlerine sığdırır: dilde uzun düşen yazı
        /// (Rusça, Almanca, Macarca...) kâğıttan, kutudan ya da komşusunun üstüne taşmasın. Saniyede bir, her seferinde en çok
        /// orantılı bir adım küçültür (USS boyunun en az %62'si); yer açılınca USS boyuna döner. Mutlak konumlu etiketler ve
        /// karolar (KsEvrakKaroSigdir) dışarıda. Sığacağı en:
        ///  • yazının kendi kutusu kısılabiliyorsa (flex-shrink &gt; 0, büyüyen ya da genişliği verilmiş: başlık notu, seçenek,
        ///    damga izindeki ad) kendi içeriğinin eni;
        ///  • satırda (flex-direction: row) kardeşleriyle birlikteyse satırın taşan kısmı kadar daralması gerekir;
        ///  • sütundaysa kapsayıcının içerik eni.
        /// </summary>
        static void KsEvrakTekSatirSigdir(VisualElement kok)
        {
            kok.Query<TextElement>().ForEach(t =>
            {
                if (t.panel == null || string.IsNullOrEmpty(t.text) || t is TextField) return;
                var rs = t.resolvedStyle;
                if (rs.whiteSpace != WhiteSpace.NoWrap || rs.position == Position.Absolute || rs.display == DisplayStyle.None) return;
                if (t.ClassListContains("kurulum-karo")) return;
                var ust = t.parent;
                if (ust == null || float.IsNaN(t.layout.width)) return;
                float boy = rs.fontSize;
                if (boy < 1f) return;
                float yazi = t.MeasureTextSize(t.text, 0f, VisualElement.MeasureMode.Undefined, 0f, VisualElement.MeasureMode.Undefined).x;
                if (float.IsNaN(yazi) || yazi < 1f) return;
                float ic = rs.paddingLeft + rs.paddingRight + rs.borderLeftWidth + rs.borderRightWidth;

                // taşma: yazının sığması gereken enden ne kadar fazla olduğu (px; <= 0 sığıyor)
                float tasma, bosluk;
                float ustEn = ust.contentRect.width;
                if (float.IsNaN(ustEn) || ustEn < 12f) return;
                if (ust.resolvedStyle.flexDirection == FlexDirection.Row && rs.flexShrink <= 0f)
                {
                    // kısılmayan yazı satırı iter: satırın toplamı kapsayıcıdan taşıyorsa o kadar daralmalı
                    float toplam = 0f;
                    foreach (var k in ust.Children())
                    {
                        var ks = k.resolvedStyle;
                        if (ks.display == DisplayStyle.None || ks.position == Position.Absolute || float.IsNaN(k.layout.width)) continue;
                        toplam += k.layout.width + ks.marginLeft + ks.marginRight;
                    }
                    tasma = toplam - ustEn;
                    bosluk = -tasma;
                }
                else
                {
                    // kısılabilen (ya da sütundaki) yazı: kendi kutusunun ve kapsayıcısının dar olanına sığmalı
                    float en = Mathf.Min(t.contentRect.width, ustEn - rs.marginLeft - rs.marginRight - ic);
                    if (float.IsNaN(en) || en < 12f) return;
                    tasma = yazi - en;
                    bosluk = -tasma;
                }

                bool kucuk = t.style.fontSize.keyword == StyleKeyword.Undefined;   // satır içi boy verilmiş (bizim küçültmemiz)
                if (tasma > 0.5f)
                {
                    float uss = kucuk && t.userData is float u ? u : boy;
                    if (!kucuk || !(t.userData is float)) t.userData = uss;
                    float hedef = boy * Mathf.Clamp01((yazi - tasma) / yazi);
                    float yeni = Mathf.Max(uss * EvTekSatirEnAzOran, Mathf.Min(boy - 0.5f, hedef));
                    if (yeni < boy - 0.01f) t.style.fontSize = yeni;
                }
                else if (kucuk && t.userData is float uss2 && boy < uss2 - 0.01f && yazi * (uss2 / boy - 1f) < bosluk - 2f)
                    t.style.fontSize = StyleKeyword.Null;   // yer açıldı: USS boyuna dön
            });
        }

        static void KsEvrakYaziVer(VisualElement e, Font f)
        {
            if (f == null || e.style.unityFontDefinition.value.font == f) return;
            e.style.unityFontDefinition = new StyleFontDefinition(FontDefinition.FromFont(f));
        }
    }
}
