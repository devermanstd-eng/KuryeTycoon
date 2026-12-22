using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u389: ödül duvarının "?" açıklaması ODAKTA açılır. Eskiden "?"nin üstüne gelince yanında / altında küçük bir etiket
    /// beliriyordu (u381 mühürlü belge, u383 iri kargo etiketi; yazısı 10–15 px, üstünde iri bir "?"). Oyuncu: "soru işaretine
    /// tıkladığımda ortada açılsın, odak onda olsun, ama açılan metnin üstünde soru işareti olmasın."
    ///  • "?"nin üstüne gelince yalnız parlar (Geri gibi); hiçbir şey açılmaz.
    ///  • TIKLAYINCA açıklama, ödüle tıklayınca açılan odak görünümünün (UiAlbum.cs > OdOdak*) AYNI katmanında açılır: aynı
    ///    bulanık ekran kopyası + koyu örtü (odOdakArka / odOdakKarart; aynı saydamlıklar ve hafif yakınlaşma), aynı süreler ve
    ///    geçiş eğrileri (OdOdakAcSure / OdOdakKapanSure, OdYumusak / OdTasan), aynı sesler (Sfx.Ac / Sfx.Kapat). Etiket "?"nin
    ///    duvardaki yerinden büyüyerek ekranın ortasına uçar; Esc ya da boş yere tıklama geri uçurur (OdulDuvariKapat ve
    ///    odOdakArka bu odağa yönlenir). Ödül odağıyla aynı anda açık olamaz.
    ///  • Ortada açılan şey (iki görünüm; hangisi kullanılacağı açılırken seçilir):
    ///     – "etiket": sahnedeki üst kısım görünürken (UiAlbumUstSahne.cs) "?" kargo etiketinin irisi, ust_kart.png (Blender
    ///       render'ı: kuşgözü, sicim, kırmızı çift çizgi; üstünde "?" YOK: odul_duvari.py > AYAR["ust_kart_soru"] = 0). Yazı
    ///       alanı canli.json > kartYazi (kartın içindeki oranı; yeni kartta kart2Yazi: aşağıda "Yeni kart"). Sicim ekranın üst kenarına kadar uzatılır (od-yrd-sicim):
    ///       etiket yukarıdan sarkıyormuş gibi. Yazı alana sığan en büyük boyda (kartın boyunun en çok ~%4'ü; 1080p'de ~36 px), uzun dillerde sığana kadar küçülür.
    ///     – "belge": kurdele yedeğinde (klasik çizimde üst kısım render'ı yokken ya da pencere darken) "?" madalyonunun
    ///       mühürlü fildişi belgesi (Resources/UI/OdulArayuz/belge(.png / _toon); 9 dilimli), ortada ve iri (yazı 20 px).
    ///    İkisinde de yalnız açıklama metni ve altta (kartın dışında, karartmanın üstünde) "Kapatmak için…" ipucu.
    /// Yeni kart: "etiket" görünümünün görseli artık gerçek 3B bir kraft kargo etiketi (ust_kart2.png; odul_duvari.py > "3B kraft
    /// soru karti": kalın pahlı karton, köşeleri kıvrık, pirinç kuşgözü, arkadan gelen bükülmüş sicim; yazı alanı DÜZ: eski
    /// etiketin ortasındaki yatay bant yok). Yerleşimi canli.json > kart2 / kart2Yazi'dan (resmin oranı ve sicimin yeri eskiyle
    /// aynı: USS değişmedi). Eski etiket (ust_kart.png, kart / kartYazi) yedekte: OdYrdYeniKart = false ya da yeni render
    /// yokken kendiliğinden o gösterilir.
    /// Görünüm: OdulDuvari.uss / OdulDuvariToon.uss > "od-yrd". Çeviri: yeni metin yok.
    /// </summary>
    public partial class GameUI
    {
        VisualElement odYrd, odYrdGolge, odYrdDoku, odYrdSicim, odYrdKaynak;
        Label odYrdYazi, odYrdIpucu;
        bool odYrdAcik, odYrdKapaniyor, odYrdEtiket;
        float odYrdBas, odYrdE, odYrdKapanE, odYrdOran = 0.7f;
        Rect odYrdBaslangic, odYrdHedef;
        string odYrdSigAnahtar;
        /// <summary>Açık kartın render'daki dikdörtgeni ve içindeki yazı alanı (yeni kart: kart2 / kart2Yazi; eski: kart / kartYazi).</summary>
        ScKesit odYrdKart, odYrdKartYazi;

        /// <summary>"?" odak kartının görseli: true = yeni 3B kraft kargo etiketi (ust_kart2.png; render'ı ya da yerleri yoksa
        /// kendiliğinden eskiye düşer), false = eski düz etiket (ust_kart.png; yedek).</summary>
        static readonly bool OdYrdYeniKart = true;

        /// <summary>Küçük "?" etiketinin duvardaki yamukluğu (odul_duvari.py > USTK["etiket_aci"]): iri etiket bu açıyla yola çıkar,
        /// ortada düzelir (yazı düz okunsun).</summary>
        const float OdYrdBaslangicAci = 5f;

        /// <summary>OdPerdeKur'dan, OdOdakKur'dan hemen sonra: açıklama kartı odak katmanının (odOdakKok) çocuğu; gizli başlar.</summary>
        void OdYardimOdakKur()
        {
            odYrdAcik = odYrdKapaniyor = false;
            odYrdKaynak = null;
            odYrdSigAnahtar = null;
            if (odOdakKok == null) { odYrd = null; return; }
            odYrd = U.El(odOdakKok, "od-yrd");   // tıklanır: kartın üstüne tıklama arkaya geçip odağı kapatmasın
            odYrdSicim = U.Gecirgen(odYrd, "od-yrd-sicim");
            odYrdGolge = U.Gecirgen(odYrd, "od-yrd-doku", "od-yrd-golge");
            odYrdDoku = U.Gecirgen(odYrd, "od-yrd-doku");
            odYrdYazi = U.Yazi(odYrd, "", "od-yrd-yazi");
            odYrdIpucu = U.Yazi(odOdakKok, "", "od-yrd-ipucu");
            OdElYazisi(odYrdYazi, odYrdIpucu);   // klasikte de el yazısı (etikete / belgeye elle yazılmış not); toon'da perde çevirir
            odYrdYazi.RegisterCallback<GeometryChangedEvent>(_ => OdYardimSigdir());
            U.Goster(odYrd, false);
            U.Goster(odYrdIpucu, false);
        }

        /// <summary>"?"ye tıklandı (kaynak: sahnedeki etiketin tıklanan alanı ya da kurdeledeki madalyon): açıklamayı odakta açar.
        /// Bir odak (ödül ya da açıklama) açık ya da kapanıyorken bir şey yapmaz.</summary>
        void OdYardimOdakAc(VisualElement kaynak)
        {
            if (odYrd == null || odOdakKok == null || odPerde == null || odOdak != null || odYrdAcik) return;
            OdBilgiGizle();
            // görünüm: sahnedeki üst kısım görünüyorsa ve iri etiketin render'ı varsa kargo etiketi, yoksa mühürlü belge
            var u = odUstYer;
            Texture2D doku = null;
            odYrdKart = odYrdKartYazi = null;
            if (OdUstSahnede)
            {
                // önce yeni 3B kraft etiket (anahtar açıksa ve render edildiyse), yoksa eski etiket
                if (OdYrdYeniKart && u.kart2 != null && u.kart2.Gecerli && u.kart2Yazi != null && u.kart2Yazi.Gecerli)
                {
                    doku = OdUstDoku("ust_kart2");
                    if (doku != null) { odYrdKart = u.kart2; odYrdKartYazi = u.kart2Yazi; }
                }
                if (doku == null && u.kart != null && u.kart.Gecerli && u.kartYazi != null && u.kartYazi.Gecerli)
                {
                    doku = OdUstDoku("ust_kart");
                    if (doku != null) { odYrdKart = u.kart; odYrdKartYazi = u.kartYazi; }
                }
            }
            odYrdEtiket = doku != null;
            U.Sinif(odYrd, "etiket", odYrdEtiket);
            U.Sinif(odYrd, "belge", !odYrdEtiket);
            if (odYrdEtiket)
            {
                OdResim(odYrdDoku, doku);
                OdResim(odYrdGolge, doku);
                odYrdOran = doku.width / (float)Mathf.Max(1, doku.height);
            }
            else
            {
                // belge 9 dilimli: resmi ve dilimleri USS verir (satır içi stil USS'i ezer: temizlenir)
                foreach (var e in new[] { odYrdDoku, odYrdGolge })
                {
                    e.style.backgroundImage = StyleKeyword.Null;
                    e.style.backgroundSize = StyleKeyword.Null;
                }
                // yazı alanı akışta (kutunun boyu yazıya göre): etiket görünümünden kalan satır içi yer ve boy temizlenir
                odYrdYazi.style.left = StyleKeyword.Null;
                odYrdYazi.style.top = StyleKeyword.Null;
                odYrdYazi.style.width = StyleKeyword.Null;
                odYrdYazi.style.height = StyleKeyword.Null;
                odYrdYazi.style.fontSize = StyleKeyword.Null;
                odYrd.style.height = StyleKeyword.Null;
            }
            odYrdSigAnahtar = null;
            odYrdKaynak = kaynak;
            odYrdAcik = true;
            odYrdKapaniyor = false;
            odYrdBas = Time.unscaledTime;
            odYrdE = 0f;
            OdYardimOdakYaz();
            U.Metin(odYrdIpucu, Dil.L("Kapatmak için boş yere tıkla ya da Esc'ye bas."));
            // katman ortak: ödül odağının uçan ödülü ve paneli bu sırada gizli (OdYardimOdakBitir geri açar)
            if (odOdakUcan != null) U.Goster(odOdakUcan, false);
            if (odOdakPanel != null) U.Goster(odOdakPanel, false);
            odYrd.style.opacity = 0f;   // ilk karede (ekran görüntüsü alınırken) görünmesin
            odYrdIpucu.style.opacity = 0f;
            U.Goster(odYrd, true);
            U.Goster(odYrdIpucu, true);
            U.Goster(odOdakKok, true);
            odOdakKok.BringToFront();
            odOdakArka.style.backgroundImage = StyleKeyword.Null;
            if (OdYardimYer())
            {
                // arka plan "?"ye doğru yakınlaşır (ödül odağında ödüle doğru)
                float pw = odPerde.layout.width, ph = odPerde.layout.height;
                var b = odYrdBaslangic;
                odOdakArka.style.transformOrigin = new TransformOrigin(Length.Percent(b.center.x / pw * 100f), Length.Percent(b.center.y / ph * 100f));
            }
            OdYardimOdakKare();
            StartCoroutine(OdYardimYakala());
            GameSounds.Play(Sfx.Ac);
        }

        /// <summary>Boş yere tıklama ya da Esc: kart "?"nin yerine geri uçar (o anki konumundan).</summary>
        void OdYardimOdakKapat()
        {
            if (!odYrdAcik || odYrdKapaniyor) return;
            odYrdKapaniyor = true;
            odYrdKapanE = odYrdE;
            odYrdBas = Time.unscaledTime;
            GameSounds.Play(Sfx.Kapat);
        }

        /// <summary>Odağı hemen bitirir (animasyonsuz): kart gizlenir, ödül odağının öğeleri geri açılır, bulanık kopya silinir.
        /// OdOdakBitir de çağırır (duvar açılırken / yeniden kurulurken): açık değilse bir şey yapmaz.</summary>
        void OdYardimOdakBitir()
        {
            if (!odYrdAcik) return;
            odYrdAcik = odYrdKapaniyor = false;
            odYrdKaynak = null;
            if (odYrd != null) U.Goster(odYrd, false);
            if (odYrdIpucu != null) U.Goster(odYrdIpucu, false);
            if (odOdakUcan != null) U.Goster(odOdakUcan, true);
            if (odOdakPanel != null) U.Goster(odOdakPanel, true);
            if (odOdak != null) return;   // (olmaz: ikisi aynı anda açılmaz) ödül odağı açıksa katman onda kalır
            if (odOdakKok != null) U.Goster(odOdakKok, false);
            if (odOdakArka != null)
            {
                odOdakArka.style.backgroundImage = StyleKeyword.Null;
                odOdakArka.style.opacity = 0f;
            }
            if (odOdakKarart != null) odOdakKarart.style.opacity = 0f;
            if (odOdakBulanik != null) { Destroy(odOdakBulanik); odOdakBulanik = null; }
        }

        /// <summary>OdYenile'den ve açılırken: açıklama metni (kaynağı odYardim; oyun sürerken "albüm işlemiyor" cümlesi eklenebilir).</summary>
        void OdYardimOdakYaz()
        {
            if (!odYrdAcik || odYrdYazi == null || odYardim == null) return;
            if (odYrdYazi.text != odYardim.text) { odYrdYazi.text = odYardim.text; odYrdSigAnahtar = null; }
            OdYardimSigdir();
        }

        /// <summary>
        /// Kartın başlangıcı ("?"nin perdedeki kutusu) ve hedefi (ortada), perde koordinatında; hedef boyunu ve yazı alanını yazar
        /// (pencere boyu değişince de doğru kalsın diye her kare). Ölçü yoksa false.
        ///  • etiket: boyu perdenin ~%86'sı (en çok 940 px; ene de sığar), eni dokunun oranından. Dokunun üst ~%15'i sicim:
        ///    kâğıt ekranın ortasına gelsin diye kart o payın yarısı kadar yukarı alınır.
        ///  • belge: eni perdenin ~%46'sı (440–720 px), boyu yazıya göre (yerleşimden okunur).
        /// </summary>
        bool OdYardimYer()
        {
            if (odYrd == null || odPerde == null) return false;
            float pw = odPerde.layout.width, ph = odPerde.layout.height;
            if (float.IsNaN(pw) || float.IsNaN(ph) || pw < 10f || ph < 10f) return false;
            // başlangıç: tıklanan "?" (yeri yoksa ekranın sol üstü)
            var b = new Rect(pw * 0.15f, ph * 0.22f, 28f, 40f);
            if (odYrdKaynak != null && odYrdKaynak.panel != null)
            {
                var wb = odYrdKaynak.worldBound;
                if (!float.IsNaN(wb.width) && wb.width > 1f && wb.height > 1f)
                {
                    var p0 = odPerde.WorldToLocal(new Vector2(wb.xMin, wb.yMin));
                    var p1 = odPerde.WorldToLocal(new Vector2(wb.xMax, wb.yMax));
                    b = new Rect(p0.x, p0.y, Mathf.Max(1f, p1.x - p0.x), Mathf.Max(1f, p1.y - p0.y));
                }
            }
            odYrdBaslangic = b;
            float en, boy, sol, tepe;
            if (odYrdEtiket)
            {
                boy = Mathf.Min(ph * 0.86f, 940f);
                en = boy * odYrdOran;
                if (en > pw - 32f) { en = Mathf.Max(60f, pw - 32f); boy = en / Mathf.Max(0.2f, odYrdOran); }
                sol = Mathf.Round((pw - en) * 0.5f);
                tepe = Mathf.Round(Mathf.Max(0f, (ph - boy) * 0.5f - boy * 0.055f));
                odYrd.style.height = boy;
                ScKesit kart = odYrdKart, kartYazi = odYrdKartYazi;   // açılırken seçilen görselin yerleri (yeni ya da eski kart)
                if (kart != null && kartYazi != null)
                {
                    float kg = Mathf.Max(1e-5f, kart.x1 - kart.x0), kb = Mathf.Max(1e-5f, kart.y1 - kart.y0);
                    odYrdYazi.style.left = (kartYazi.x0 - kart.x0) / kg * en;
                    odYrdYazi.style.top = (kartYazi.y0 - kart.y0) / kb * boy;
                    odYrdYazi.style.width = (kartYazi.x1 - kartYazi.x0) / kg * en;
                    odYrdYazi.style.height = (kartYazi.y1 - kartYazi.y0) / kb * boy;
                }
            }
            else
            {
                en = Mathf.Clamp(pw * 0.46f, 440f, 720f);
                if (en > pw - 48f) en = Mathf.Max(60f, pw - 48f);
                boy = odYrd.layout.height;
                if (float.IsNaN(boy) || boy < 8f) boy = 240f;   // henüz yerleşmedi: sonraki karede gerçek boy
                sol = Mathf.Round((pw - en) * 0.5f);
                tepe = Mathf.Round(Mathf.Max(8f, (ph - boy) * 0.5f));
            }
            odYrd.style.left = sol;
            odYrd.style.top = tepe;
            odYrd.style.width = en;
            odYrdHedef = new Rect(sol, tepe, en, boy);
            return true;
        }

        /// <summary>Her kare (OdCanlandir): açılış / kapanış uçuşu (ödül odağıyla aynı süre ve eğriler), arka planın bulanıklaşıp
        /// kararması, ipucunun gelişi. Kapanış bitince OdYardimOdakBitir.</summary>
        void OdYardimOdakKare()
        {
            if (!odYrdAcik || odYrd == null) return;
            if (!OdYardimYer()) return;
            if (odYrdSigAnahtar == null) OdYardimSigdir();   // henüz sığdırılmadı (ilk kareler: yazı daha yerleşmemişti)
            float t = Time.unscaledTime - odYrdBas;
            float e, yer;   // e: 0 duvarda, 1 ortada (saydamlıklar); yer: konum ve ölçek (açılışta hafif taşar)
            if (!odYrdKapaniyor)
            {
                float u = Mathf.Clamp01(t / OdOdakAcSure);
                e = OdYumusak(u);
                yer = OdTasan(u);
            }
            else
            {
                float u = Mathf.Clamp01(t / OdOdakKapanSure);
                if (u >= 1f) { OdYardimOdakBitir(); return; }
                e = odYrdKapanE * (1f - OdYumusak(u));
                yer = e;
            }
            odYrdE = e;
            var b = odYrdBaslangic;
            var h = odYrdHedef;
            // dönüşüm merkezi kartın ortası (USS): ölçek "?"nin eninden hedef ene, kayma merkezden merkeze
            float k = Mathf.LerpUnclamped(Mathf.Clamp(b.width / Mathf.Max(1f, h.width), 0.02f, 1f), 1f, yer);
            float tx = Mathf.LerpUnclamped(b.center.x - h.center.x, 0f, yer);
            float ty = Mathf.LerpUnclamped(b.center.y - h.center.y, 0f, yer) - Mathf.Sin(Mathf.Clamp01(yer) * Mathf.PI) * h.height * 0.03f;   // öne çıkarken hafif yay
            odYrd.style.translate = new Translate(tx, ty);
            odYrd.style.scale = new Scale(new Vector3(k, k, 1f));
            float aci = odYrdEtiket ? OdYrdBaslangicAci * (1f - Mathf.Clamp01(yer)) : 0f;
            if (aci < 0.02f) odYrd.style.rotate = StyleKeyword.Null;
            else odYrd.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            odYrd.style.opacity = Mathf.Clamp01(e / 0.25f);
            odOdakArka.style.opacity = e;
            float z = 1f + 0.06f * e;
            odOdakArka.style.scale = new Scale(new Vector3(z, z, 1f));
            odOdakKarart.style.opacity = 0.58f * e;
            odYrdIpucu.style.opacity = Mathf.Clamp01((e - 0.5f) / 0.5f);
        }

        /// <summary>
        /// Etiket görünümünde yazıyı alanına sığdırır (gerçek yazı tipiyle ölçülür: SigOlc / SigSatir): rahat okunan en büyük
        /// boy (kartın boyunun ~%4'ü, 15–36 px), uzun dillerde alana sığana kadar küçülür (en az 10 px). Belge görünümünde
        /// boy USS'ten (kutu yazıya göre uzar). Metin, alan ya da yazı tipi değişmedikçe yeniden ölçülmez.
        /// </summary>
        void OdYardimSigdir()
        {
            var l = odYrdYazi;
            if (!odYrdAcik || !odYrdEtiket || l == null || l.panel == null || string.IsNullOrEmpty(l.text)) return;
            float en = l.resolvedStyle.width, boy = l.resolvedStyle.height, kartBoy = odYrdHedef.height;
            if (float.IsNaN(en) || float.IsNaN(boy) || en < 20f || boy < 12f || kartBoy < 20f) return;
            var fd = l.resolvedStyle.unityFontDefinition;
            string anahtar = l.text + "|" + en.ToString("F0") + "|" + boy.ToString("F0") + "|" + (fd.font != null ? fd.font.name : "") + (fd.fontAsset != null ? fd.fontAsset.name : "");
            if (anahtar == odYrdSigAnahtar) return;
            var o = SigOlc(l);
            if (o == null) return;   // henüz yerleşmedi: sonraki yerleşim olayında
            odYrdSigAnahtar = anahtar;
            float oran = o.satirY / o.f0;
            float sec = 10f;
            for (float f = Mathf.Clamp(kartBoy * 0.040f, 15f, 36f); f >= 10f; f -= 0.5f)
            {
                int n = SigSatir(o, f, en * 0.98f);
                if (n >= 1 && n * oran * f <= boy) { sec = f; break; }
            }
            l.style.fontSize = sec;
        }

        /// <summary>Karenin sonunda ekranın görüntüsünü alır, bulanıklaştırır ve odağın arka planı yapar (ödül odağındaki
        /// OdOdakYakala ile aynı; kart ilk karede saydam: görüntüye girmez). Odak bu arada kapandıysa bir şey yapmaz.</summary>
        System.Collections.IEnumerator OdYardimYakala()
        {
            yield return new WaitForEndOfFrame();
            if (!odYrdAcik || odYrdKapaniyor || odOdakArka == null) yield break;
            Texture2D ham = null;
            try
            {
                ham = ScreenCapture.CaptureScreenshotAsTexture();
                var bulanik = OdBulaniklastir(ham, 200);
                if (odOdakBulanik != null) Destroy(odOdakBulanik);
                odOdakBulanik = bulanik;
                odOdakArka.style.backgroundImage = new StyleBackground(bulanik);
            }
            catch (Exception ex) { Debug.LogWarning("Ödül duvarı: arka plan bulanıklaştırılamadı (yalnız kararır): " + ex.Message); }
            if (ham != null) Destroy(ham);
        }
    }
}
