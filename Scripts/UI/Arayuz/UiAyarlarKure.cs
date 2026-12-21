using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Ayarlar sahnesindeki dönen masa küresinin kareleri (Resources/UI/Ayarlar/kure.json; toon render'da UI/AyarlarToon/).
    /// Tools/Blender/ayarlar_sahne.py > "dönen küre" yazar. x0..y1: karelerin sahnedeki yeri, tx0..ty1: kürenin kutusu (tıklama ve
    /// sürükleme), cx / cy / r: merkezi ve ekrandaki yarıçapı (resim genişliğine oran); hepsi 0–1 (x sağa, y aşağı). yanik / sonuk:
    /// atlasların adı (Dil spotu yanık / sönük). Atlas sutun × satir hücre (hücre hucreG × hucreY piksel, kare içinde pay kadar
    /// içeride, kareG × kareY); kare k üstten k / sutun. satırda, k % sutun. sütunda. Kare k'da kameraya bakan boylam
    /// boylam0 + k × adim (derece, doğu +). genislik / yukseklik: sahnenin çizildiği boy.
    /// </summary>
    [Serializable]
    public class AykDosya
    {
        public int surum, genislik, yukseklik, kare, sutun, satir, hucreG, hucreY, kareG, kareY, pay, atlasG, atlasY;
        public float x0, y0, x1, y1, tx0, ty0, tx1, ty1, cx, cy, r, boylam0, adim, sahneBoylam, egim;
        public bool gercek;
        public string yanik, sonuk;

        public bool Gecerli => kare >= 2 && sutun >= 1 && satir >= 1 && sutun * satir >= kare && kareG > 0 && kareY > 0
                               && hucreG >= kareG && hucreY >= kareY && atlasG >= sutun * hucreG && atlasY >= satir * hucreY
                               && x1 > x0 && y1 > y0 && tx1 > tx0 && ty1 > ty0 && adim > 0f
                               && !string.IsNullOrEmpty(yanik) && !string.IsNullOrEmpty(sonuk);

        /// <summary>Gösterilen render'ın klasöründen okur; dosya yoksa ya da okunamazsa null (küre dönmez, sahne eskisi gibi).</summary>
        public static AykDosya Yukle()
        {
            var ta = Resources.Load<TextAsset>(AyarlarSahneGorselleri.Onek + "kure");   // dil:yok (dosya adı)
            if (ta == null) return null;
            try { return JsonUtility.FromJson<AykDosya>(ta.text); }
            catch (Exception) { return null; }
        }
    }

    /// <summary>
    /// Ayarlar sahnesinin (atölye köşesi) dönen masa küresi (UiAyarlarSahne.cs > AysKur çağırır: AykKur ve AykTikKur). Kürenin yüzü
    /// gerçek Dünya (NASA Blue Marble; Blender'da render). Yalnız görsel tepki: dil değiştirme mantığına dokunmaz, kayda bir şey yazmaz.
    ///  • Bir dil seçilince (arayüz yeni dille yeniden kurulur; açı ve dönüş statik alanlarda, kurulumdan kurulumu geçer) küre o dilin
    ///    ülkesi / bölgesi kameraya bakacak şekilde kısa yoldan döner: hızlı çıkış, yumuşak duruş (0,55–0,8 sn, mesafeye göre);
    ///    yatak hışırtısı çalar. Ayarlar açılınca seçili dilin ülkesi önde durur.
    ///  • Küreye tıklanınca (Dil sekmesi seçilir) ~1 sn'de bir tur atar, dilin ülkesini bir kare aşıp geri oturur; sürüklenince
    ///    yüzey parmağın altında 1:1 döner (bırakınca savrulur, uzun uzun yavaşlar, gittiği yöndeki kareye oturur). Fare üstündeyken
    ///    kendiliğinden döner (~28°/sn, yumuşak kalkış / duruş). u386: çevrildiği yerde kalır (AykDileDon).
    ///  • Kareler önceden render (72 kare, 5° adım): iki atlas. Sönük atlas (spot sönük) vurgu yamalarının üstünde (küre hep dolu),
    ///    yanık atlas onun üstünde, Dil'in vurgu yamasıyla (vurgu_dil.png) AYNI saydamlıkta: spot yanıp sönerken birlikte. Yavaş
    ///    dönerken iki komşu kare arasında çapraz geçiş (akıcı); hızlı dönerken (kare / ekran karesi mertebesi) çapraz geçiş
    ///    hayalet / titreme yapar: en yakın kare tek başına gösterilir. Dururken tam kare (çift görüntü yok).
    ///  • Hız: canlandırma her ekran karesinde çalışır (schedule Every(0)); kareler bir kez kurulan sprite'lar (yükleme yok),
    ///    gizle / göster visibility ile (display değişimi yerleşimi yeniden hesaplatırdı).
    /// Dosyalar yoksa (henüz render edilmedi) ya da sahnenin boyuyla tutmuyorsa hiçbir şey kurulmaz (sahnedeki duran küre kalır).
    /// Görünüm: AyarlarSahne.uss > "ayk-".
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Fare üstündeyken kendiliğinden dönüş (derece / sn; batıdan doğuya, gerçek Dünya gibi) ve o hıza varış süresi
        /// (sn), dokunulmayınca dilin ülkesine dönmeden önceki bekleme (sn), sürüklemeden sonra savrulmanın sönümü (1 / sn; küçük =
        /// uzun savrulma), savrulmanın en çok hızı ve kareye oturduğu hız (derece / sn).</summary>
        const float AykUstundeHiz = 28f, AykUstundeKalkis = 0.22f, AykBekle = 2f, AykSonum = 1.5f, AykSavrulEnCok = 1260f, AykSavrulDur = 14f;
        /// <summary>Bu hızın üstünde (derece / sn) çapraz geçiş yok, en yakın kare (altına inince yine çapraz geçiş: aradaki bant
        /// gidip gelmeyi önler). 60 kare / sn'de 200°/sn ≈ ekran karesi başına 0,67 kare.</summary>
        const float AykHizliGir = 200f, AykHizliCik = 140f;
        /// <summary>Tıklayınca atılan turun sonunda dilin ülkesini aşma (kare) ve geri oturma süresi (sn).</summary>
        const float AykAsmaKare = 1f, AykAsmaGeri = 0.30f;
        /// <summary>Tıklanıp tur attıktan sonra fare hâlâ üstündeyse kendiliğinden dönüşe başlamadan önceki bekleme (sn): dilin
        /// ülkesi bir an önde dursun.</summary>
        const float AykTurSonuBekle = 1.4f;
        /// <summary>u386: false → küre çevrildiği / savrulduğu / tıklanıp döndüğü yerde kalır (2 sn sonra dilin ülkesine dönmez,
        /// ekran yeniden kurulunca da sıfırlanmaz); yalnız yeni bir dil seçilince o dilin ülkesine döner. true: u371 davranışı.</summary>
        static readonly bool AykDileDon = false;

        AykDosya aykDosya;
        Sprite[] aykYanikK, aykSonukK;
        VisualElement aykKap, aykSonukA, aykSonukB, aykYanikKap, aykYanikA, aykYanikB, aykTik;
        AysSekmeEl aykDilEl;
        int aykA = -1, aykB = -1, aykIsaretci = -1;
        float aykBOp = -1f, aykYanikOp = -1f, aykSon = -1f, aykBasX, aykBasAci, aykSonZaman, aykHizOlc, aykUstHiz, aykUstBekle = -10f, aykYazAci = float.NaN;
        bool aykUstunde, aykBasili, aykSurukle, aykOtur, aykAtla, aykHizli, aykYazHizli, aykYanikGizli;

        /// <summary>Kürenin önündeki boylam (derece; sınırsız, kareye Repeat ile iner) ve dönüşü: arayüz dil değişince yeniden
        /// kurulduğu için statik (yeni kurulum dönüşü kaldığı yerden sürdürür). NaN: bu oturumda küre henüz gösterilmedi.</summary>
        static float aykAci = float.NaN, aykHiz, aykDonBas = -1f, aykDonSure = 1f, aykDonDen, aykDonHedef, aykDonAsma, aykBosta;
        static bool aykDonuyor, aykDonSes, aykSonDilVar;
        static Dil.Tur aykSonDil;
        static readonly Dictionary<Texture2D, Sprite[]> aykKareOnbellek = new Dictionary<Texture2D, Sprite[]>();
        static readonly Dictionary<int, AudioClip> aykSesler = new Dictionary<int, AudioClip>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void AykOyunBasi()
        {
            aykAci = float.NaN; aykHiz = 0f; aykDonBas = -1f; aykDonAsma = 0f; aykDonuyor = false; aykSonDilVar = false;
            aykKareOnbellek.Clear(); aykSesler.Clear();
        }

        /// <summary>Dilin "ana ülkesi / bölgesi"nin boylamı (derece, doğu +): küre bunu kameraya çevirir.</summary>
        static float AykBoylam(Dil.Tur t)
        {
            switch (t)
            {
                case Dil.Tur.Turkce: return 35f;      // Anadolu
                case Dil.Tur.English: return -2f;     // Britanya
                case Dil.Tur.Deutsch: return 10f;
                case Dil.Tur.Francais: return 2f;
                case Dil.Tur.Espanol: return -4f;
                case Dil.Tur.Italiano: return 12f;
                case Dil.Tur.Portugues: return -50f;  // Brezilya
                case Dil.Tur.Russkiy: return 60f;     // Ural: Avrupa Rusyası ve Sibirya birlikte önde (Moskova 38°, Türkiye'yle karışmasın)
                case Dil.Tur.Polski: return 19f;
                case Dil.Tur.Magyar: return 19f;
                case Dil.Tur.Nihongo: return 138f;
                case Dil.Tur.Zhongwen: return 105f;
                case Dil.Tur.Hangugeo: return 127f;
                case Dil.Tur.Arabi: return 45f;       // Arap Yarımadası
                default: return 0f;
            }
        }

        /// <summary>Seçili dilin boylamı, en yakın kareye yuvarlanmış (dururken tam kare: çapraz geçişin çift görüntüsü olmasın).</summary>
        float AykHedef() => AykKareye(AykBoylam(Dil.Aktif));

        float AykKareye(float boylam)
        {
            var d = aykDosya;
            if (d == null || d.adim <= 0f) return boylam;
            return d.boylam0 + Mathf.Round((boylam - d.boylam0) / d.adim) * d.adim;
        }

        /// <summary>
        /// AysKur'dan (ışık yamalarından ve asılı aletlerden sonra, canlılık katmanlarından önce). resimKap: render'ın kabı (orijinalde
        /// tuval, toon'da fırça filtreli resim öğesi): kareler oraya. Tıklama alanı sonra (AykTikKur: nesnelerin tıklama alanlarının üstünde).
        /// </summary>
        void AykKur(VisualElement resimKap)
        {
            AykSifirla();
            if (aysKok == null || aysTuval == null || aysYer == null || resimKap == null) return;
            var d = AykDosya.Yukle();
            if (d == null || !d.Gecerli) return;
            // kareler başka boyda çizilmiş bir sahneye ait: yerleri tutmaz
            if (d.genislik > 0 && aysYer.genislik > 0 && (d.genislik != aysYer.genislik || d.yukseklik != aysYer.yukseklik)) return;
            string onek = AyarlarSahneGorselleri.Onek;
            var ty = Resources.Load<Texture2D>(onek + d.yanik);
            var ts = Resources.Load<Texture2D>(onek + d.sonuk);
            if (ty == null || ts == null) return;
            var ky = AykKareler(ty, d);
            var ks = AykKareler(ts, d);
            if (ky == null || ks == null) return;
            aykDosya = d;
            aykYanikK = ky;
            aykSonukK = ks;
            foreach (var k in aysSekmeler)
                if (k.s != null && k.s.kod == AyarlarSahneGorselleri.Kodlar[0]) aykDilEl = k;

            aykKap = U.Gecirgen(resimKap, "ayk-kure");
            KsYuzdeYer(aykKap, d.x0, d.y0, d.x1, d.y1);
            aykSonukA = U.Gecirgen(aykKap, "ayk-kare");
            aykSonukB = U.Gecirgen(aykKap, "ayk-kare");
            aykYanikKap = U.Gecirgen(aykKap, "ayk-kare");
            aykYanikA = U.Gecirgen(aykYanikKap, "ayk-kare");
            aykYanikB = U.Gecirgen(aykYanikKap, "ayk-kare");
            // gizle / göster visibility ile: display değişimi her kare sınırında yerleşimi yeniden hesaplatırdı
            aykSonukB.style.visibility = Visibility.Hidden;
            aykYanikB.style.visibility = Visibility.Hidden;
            aykYanikKap.style.opacity = 0f;
            aykYanikKap.style.visibility = Visibility.Hidden;
            aykYanikGizli = true;

            // açı: ilk gösterimde dilin ülkesi önde; dil değiştiyse (arayüz yeni dille kuruldu) eski açıdan ona döner
            float hedef = AykHedef();
            if (float.IsNaN(aykAci)) { aykAci = hedef; aykDonuyor = false; }
            else if (!aykSonDilVar || aykSonDil != Dil.Aktif) AykDonBaslat(hedef, false);
            else if (!aykDonuyor && AykDileDon) aykAci = hedef;   // aynı dil, ekran yeniden kuruldu: ülkesi önde (u386: kapalı, küre kaldığı yerde)
            aykSonDil = Dil.Aktif;
            aykSonDilVar = true;
            aykHiz = 0f;
            aykBosta = Time.unscaledTime;
            AykYaz();
            // her ekran karesinde (Every(16) 120 / 144 Hz ekranda 2–3 karede bir düzensiz çalışır: dönüş takılır gibi görünür)
            aysKok.schedule.Execute(AykCanlandir).Every(0);
        }

        /// <summary>AysKur'dan, sekmelerin tıklama alanlarından sonra: kürenin kendi tıklama / sürükleme alanı (Dil nesnesinin
        /// alanının üstünde; kürenin dışındaki kısmı, kartlar ve taban, eskisi gibi sekmeyi seçer).</summary>
        void AykTikKur()
        {
            if (aykDosya == null || aysTuval == null) return;
            var d = aykDosya;
            aykTik = U.El(aysTuval, "ayk-tik");
            KsYuzdeYer(aykTik, d.tx0, d.ty0, d.tx1, d.ty1);
            aykTik.style.cursor = new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });
            aykTik.RegisterCallback<PointerEnterEvent>(_ =>
            {
                aykUstunde = true;
                if (aykDilEl != null) AysUstunde(aykDilEl, true);
            });
            aykTik.RegisterCallback<PointerLeaveEvent>(_ =>
            {
                aykUstunde = false;
                aykBosta = Time.unscaledTime;
                if (aykDilEl != null) AysUstunde(aykDilEl, false);
            });
            aykTik.RegisterCallback<PointerDownEvent>(ev =>
            {
                if (ev.button != 0 || aykBasili) return;
                aykBasili = true;
                aykSurukle = false;
                aykIsaretci = ev.pointerId;
                aykBasX = ev.position.x;
                aykBasAci = aykAci;
                aykSonZaman = Time.unscaledTime;
                aykHizOlc = 0f;
                aykTik.CapturePointer(ev.pointerId);
                ev.StopPropagation();
            });
            aykTik.RegisterCallback<PointerMoveEvent>(ev =>
            {
                if (!aykBasili || ev.pointerId != aykIsaretci) return;
                float dx = ev.position.x - aykBasX;
                if (!aykSurukle && Mathf.Abs(dx) > 4f)
                {
                    aykSurukle = true;
                    aykDonuyor = false;
                    aykBasX = ev.position.x;   // eşik aşılınca sıçramasın: sürükleme buradan başlar
                    aykBasAci = aykAci;
                    dx = 0f;
                }
                if (!aykSurukle) return;
                // yüzey parmağın altında kalsın (1:1): öndeki nokta dx piksel kayar = yarıçap × açı. Sağa sürükle: yüzey sağa,
                // öndeki boylam azalır (batıdaki ülkeler öne gelir). Yarıçap kürenin ekrandaki gerçek yarıçapı (tıklama kutusu
                // küreden geniş: onun yarısıyla küre parmağın gerisinde kalıyordu)
                float yeni = aykBasAci - dx / AykYaricapPx() * Mathf.Rad2Deg;
                float simdi = Time.unscaledTime, dt = simdi - aykSonZaman;
                if (dt > 1e-3f) aykHizOlc = Mathf.Lerp(aykHizOlc, (yeni - aykAci) / dt, Mathf.Clamp01(dt * 22f));
                aykSonZaman = simdi;
                aykAci = yeni;
                aykHiz = 0f;
                aykUstHiz = 0f;
                aykBosta = simdi;
                aykHizli = false;   // elle sürüklerken hep çapraz geçiş: yüzey parmağı kesintisiz izler
                AykYaz();
                ev.StopPropagation();
            });
            aykTik.RegisterCallback<PointerUpEvent>(ev =>
            {
                if (!aykBasili || ev.pointerId != aykIsaretci) return;
                bool surukledi = aykSurukle;
                AykBirak();
                if (!surukledi) AykTikla();
                else aykHiz = Time.unscaledTime - aykSonZaman < 0.12f ? Mathf.Clamp(aykHizOlc, -AykSavrulEnCok, AykSavrulEnCok) : 0f;
                if (surukledi && Mathf.Abs(aykHiz) <= AykSavrulDur) { aykHiz = 0f; AykKareyeOtur(); }
                aykBosta = Time.unscaledTime;
                ev.StopPropagation();
            });
            aykTik.RegisterCallback<PointerCaptureOutEvent>(_ =>
            {
                if (!aykBasili) return;
                bool surukledi = aykSurukle;
                aykBasili = false;
                aykSurukle = false;
                aykIsaretci = -1;
                if (surukledi) AykKareyeOtur();
            });
        }

        /// <summary>Kürenin ekrandaki yarıçapı (piksel; sürüklemede 1:1 için). kure.json'da r yoksa tıklama kutusunun yarısı.</summary>
        float AykYaricapPx()
        {
            float r = 0f;
            if (aykDosya != null && aykDosya.r > 0f && aysTuval != null) r = aysTuval.worldBound.width * aykDosya.r;
            if (float.IsNaN(r) || r < 8f) r = aykTik != null ? aykTik.worldBound.width * 0.5f : 0f;
            return float.IsNaN(r) ? 8f : Mathf.Max(8f, r);
        }

        void AykBirak()
        {
            if (aykTik != null && aykIsaretci >= 0 && aykTik.HasPointerCapture(aykIsaretci)) aykTik.ReleasePointer(aykIsaretci);
            aykBasili = false;
            aykSurukle = false;
            aykIsaretci = -1;
        }

        /// <summary>Küreye tıklandı (sürüklemeden): Dil sekmesi seçilir, küre bir tur atar. u386: her seferinde dilin ülkesine
        /// değil, rastgele bir yere (kareye) varır ve orada kalır (AykDileDon = true eski davranış).</summary>
        void AykTikla()
        {
            if (amAyarBolum != 0) AysSekmeSec(0);
            if (AykDileDon || aykDosya == null || aykDosya.adim <= 0f || float.IsNaN(aykAci)) { AykDonBaslat(AykHedef(), true); return; }
            // 90°–300° ötesi (batıya, tam tur fazlasıyla), kareye oturur: her tıklamada başka bir yüz
            float ek = UnityEngine.Random.Range(90f, 300f);
            float h = aykAci - ek;
            float k = Mathf.Round((h - aykDosya.boylam0) / aykDosya.adim);
            h = aykDosya.boylam0 + k * aykDosya.adim;
            AykDonBaslat(h, true);
        }

        /// <summary>AykKur'un başında: önceki kurulumun öğeleri ekranla birlikte gitti (açı ve dönüş statik: korunur).</summary>
        void AykSifirla()
        {
            aykDosya = null;
            aykYanikK = aykSonukK = null;
            aykKap = aykSonukA = aykSonukB = aykYanikKap = aykYanikA = aykYanikB = aykTik = null;
            aykDilEl = null;
            aykA = aykB = aykIsaretci = -1;
            aykBOp = aykYanikOp = aykSon = -1f;
            aykUstHiz = 0f;
            aykUstBekle = -10f;
            aykYazAci = float.NaN;
            aykUstunde = aykBasili = aykSurukle = aykOtur = aykAtla = aykHizli = aykYazHizli = aykYanikGizli = false;
        }

        /// <summary>Atlasın kareleri (sprite; hücrenin payı dışarıda). Doku içe aktarmada küçülmüşse oranla. Bir kez kurulur.</summary>
        static Sprite[] AykKareler(Texture2D t, AykDosya d)
        {
            if (aykKareOnbellek.TryGetValue(t, out var hazir) && hazir != null && hazir.Length == d.kare && hazir[0] != null) return hazir;
            float sx = t.width / (float)Mathf.Max(1, d.atlasG), sy = t.height / (float)Mathf.Max(1, d.atlasY);
            var kareler = new Sprite[d.kare];
            for (int k = 0; k < d.kare; k++)
            {
                int c = k % d.sutun, r = k / d.sutun;
                float w = d.kareG * sx, h = d.kareY * sy;
                float x = (c * d.hucreG + d.pay) * sx;
                float yUst = (r * d.hucreY + d.pay) * sy;            // atlasın üstünden
                float y = t.height - yUst - h;                        // dokuda alttan (Unity)
                x = Mathf.Clamp(x, 0f, Mathf.Max(0f, t.width - w));
                y = Mathf.Clamp(y, 0f, Mathf.Max(0f, t.height - h));
                if (w < 1f || h < 1f) return null;
                var s = Sprite.Create(t, new Rect(x, y, w, h), new Vector2(0.5f, 0.5f), 100f, 0, SpriteMeshType.FullRect);
                s.name = "Ayarlar_kure_" + k;   // dil:yok
                s.hideFlags = HideFlags.DontSave;
                kareler[k] = s;
            }
            aykKareOnbellek[t] = kareler;
            return kareler;
        }

        /// <summary>
        /// Dönüş başlar: hedef boylama kısa yoldan (tamTur: batıya doğru bir tur fazlası; sonunda hedefi bir kare aşıp geri oturur).
        /// sure &lt; 0: açıya göre 0,55–0,8 sn (tam turda ~1 sn: 180° fazlası 0,85, 540° 1,25). Hızlı çıkış, yumuşak duruş
        /// (AykYumusat). Zaman ilk adımda tutulur (dil değişince arayüzün yeniden kurulma takılması dönüşü yutmasın).
        /// </summary>
        void AykDonBaslat(float hedef, bool tamTur, float sure = -1f, bool ses = true)
        {
            if (float.IsNaN(aykAci)) aykAci = hedef;
            float d = Mathf.DeltaAngle(aykAci, hedef);
            if (tamTur) d -= 360f;
            if (Mathf.Abs(d) < 0.05f) { aykAci = hedef; aykDonuyor = false; return; }
            if (sure <= 0f)
                sure = tamTur ? Mathf.Lerp(0.85f, 1.25f, (Mathf.Abs(d) - 180f) / 360f) : Mathf.Lerp(0.55f, 0.8f, Mathf.Abs(d) / 180f);
            aykDonDen = aykAci;
            aykDonHedef = aykAci + d;
            // aşma: gidiş yönünde bir kare (tam kareye denk gelir: dönüş noktasında görüntü net)
            aykDonAsma = tamTur && aykDosya != null ? Mathf.Sign(d) * aykDosya.adim * AykAsmaKare : 0f;
            aykDonSure = Mathf.Max(0.05f, sure);
            aykDonBas = -1f;
            aykDonuyor = true;
            aykDonSes = ses;
            aykHiz = 0f;
            aykUstHiz = 0f;
        }

        /// <summary>Dönüşün eğrisi (0–1 → 0–1): hız sıfırdan başlar ama hemen tepeye çıkar (ilk ~%5), sonra uzun, yumuşak yavaşlama.</summary>
        static float AykYumusat(float t)
        {
            t = Mathf.Clamp01(t);
            float u = 1f - Mathf.Pow(t, 1.25f);
            return 1f - u * u * u;
        }

        /// <summary>Sürükleme / savrulma / kendiliğinden dönüş bitince kareye kısa, yumuşak oturuş (dururken çift görüntü kalmasın).
        /// yon ≠ 0: gittiği yöndeki kareye (geri sekmesin); 0: en yakın kareye.</summary>
        void AykKareyeOtur(float yon = 0f)
        {
            var d = aykDosya;
            if (d == null || d.adim <= 0f || float.IsNaN(aykAci)) return;
            float k = (aykAci - d.boylam0) / d.adim;
            float kk = yon > 0f ? Mathf.Ceil(k - 0.08f) : yon < 0f ? Mathf.Floor(k + 0.08f) : Mathf.Round(k);
            float h = d.boylam0 + kk * d.adim;
            if (Mathf.Abs(h - aykAci) < 0.05f) { aykAci = h; return; }
            AykDonBaslat(h, false, Mathf.Lerp(0.14f, 0.26f, Mathf.Abs(h - aykAci) / d.adim), false);
        }

        /// <summary>Her ekran karesinde; yalnız Ayarlar ekranı açıkken iş yapar. Duran kürede yalnız yanık katmanın saydamlığı izlenir.</summary>
        void AykCanlandir()
        {
            if (aysKok == null || aykDosya == null) return;
            if (anaEkran != AnaEkran.Ayarlar) { aykSon = -1f; return; }
            aykAtla = !aykAtla;
            if (ScDusuk && aykAtla && !aykBasili) return;   // düşük grafikte yarı kare hızı (dönüşün süresi aynı)
            float simdi = Time.unscaledTime;
            float dt = aykSon < 0f ? 0f : Mathf.Clamp(simdi - aykSon, 0f, 0.1f);
            aykSon = simdi;
            float onceki = aykAci;
            bool elle = aykBasili && aykSurukle;
            if (aykDonuyor)
            {
                if (aykDonBas < 0f)
                {
                    aykDonBas = simdi;
                    if (aykDonSes) AykSesCal(aykDonSure);
                }
                float gecen = simdi - aykDonBas;
                if (gecen < aykDonSure)
                    aykAci = aykDonDen + (aykDonHedef + aykDonAsma - aykDonDen) * AykYumusat(gecen / aykDonSure);
                else
                {
                    // aşmışsa geri oturur (smoothstep); aşma yoksa bitti
                    float g = aykDonAsma != 0f ? Mathf.Clamp01((gecen - aykDonSure) / AykAsmaGeri) : 1f;
                    aykAci = aykDonHedef + aykDonAsma * (1f - g * g * (3f - 2f * g));
                    if (g >= 1f)
                    {
                        if (aykDonAsma != 0f) aykUstBekle = simdi;   // tur bitti: fare üstündeyse hemen sürüklenip gitmesin
                        aykDonuyor = false;
                        aykDonAsma = 0f;
                        aykAci = Mathf.Repeat(aykDonHedef + 180f, 360f) - 180f;
                        aykBosta = simdi;
                    }
                }
            }
            else if (elle) aykBosta = simdi;      // açıyı PointerMove yazar
            else if (Mathf.Abs(aykHiz) > 0.5f)
            {
                // bırakılınca savrulma: sürtünmeyle uzun uzun yavaşlar, yavaşlayınca gittiği yöndeki kareye oturur
                aykAci += aykHiz * dt;
                aykHiz *= Mathf.Exp(-AykSonum * dt);
                if (Mathf.Abs(aykHiz) < AykSavrulDur) { float yon = aykHiz; aykHiz = 0f; AykKareyeOtur(yon); }
                aykBosta = simdi;
            }
            else if ((aykUstunde && !aykBasili && simdi - aykUstBekle > AykTurSonuBekle) || Mathf.Abs(aykUstHiz) > 3f)
            {
                // fare üstünde: batıdan doğuya kendiliğinden döner; hıza yumuşak varır, fare çıkınca yumuşak yavaşlar
                float hedefHiz = aykUstunde && !aykBasili ? -AykUstundeHiz : 0f;
                aykUstHiz = Mathf.Lerp(aykUstHiz, hedefHiz, 1f - Mathf.Exp(-dt / AykUstundeKalkis));
                aykAci += aykUstHiz * dt;
                aykOtur = true;
                aykBosta = simdi;
            }
            else if (aykOtur) { aykOtur = false; aykUstHiz = 0f; AykKareyeOtur(-1f); }
            else if (AykDileDon && !aykBasili && simdi - aykBosta > AykBekle)
            {
                float hedef = AykHedef();
                if (Mathf.Abs(Mathf.DeltaAngle(aykAci, hedef)) > 0.5f) AykDonBaslat(hedef, false);
                else aykBosta = simdi;
            }
            // hızlıyken çapraz geçiş yok (iki kare üst üste hayalet / titreme yapar): en yakın kare. Elle sürüklerken hep çapraz.
            if (dt > 1e-4f && !elle)
            {
                float hiz = Mathf.Abs(aykAci - onceki) / dt;
                if (hiz > AykHizliGir) aykHizli = true;
                else if (hiz < AykHizliCik) aykHizli = false;
            }
            else if (elle) aykHizli = false;
            AykYaz();
        }

        /// <summary>Açıya göre kareler (yalnız değişince): alttaki kare tam, üstteki komşu kare kesir kadar saydam (dönerken akıcı;
        /// hızlıyken yalnız en yakın kare); yanık katman Dil'in vurgu yamasının o anki saydamlığında. Yerleşimi tetiklemez
        /// (resim, saydamlık, visibility: yalnız yeniden çizim).</summary>
        void AykYaz()
        {
            var d = aykDosya;
            if (d == null || aykSonukA == null || float.IsNaN(aykAci)) return;
            if (aykAci != aykYazAci || aykHizli != aykYazHizli || aykA < 0)
            {
                aykYazAci = aykAci;
                aykYazHizli = aykHizli;
                float f = Mathf.Repeat((aykAci - d.boylam0) / d.adim, d.kare);
                int i0 = Mathf.FloorToInt(f);
                float fr = f - i0;
                if (i0 < 0 || i0 >= d.kare) { i0 = 0; fr = 0f; }
                if (aykHizli) { if (fr >= 0.5f) i0 = (i0 + 1) % d.kare; fr = 0f; }
                else if (fr < 0.03f) fr = 0f;
                else if (fr > 0.97f) { fr = 0f; i0 = (i0 + 1) % d.kare; }
                int i1 = (i0 + 1) % d.kare;
                if (i0 != aykA)
                {
                    aykSonukA.style.backgroundImage = new StyleBackground(aykSonukK[i0]);
                    aykYanikA.style.backgroundImage = new StyleBackground(aykYanikK[i0]);
                    aykA = i0;
                }
                if (fr > 0f)
                {
                    if (i1 != aykB)
                    {
                        aykSonukB.style.backgroundImage = new StyleBackground(aykSonukK[i1]);
                        aykYanikB.style.backgroundImage = new StyleBackground(aykYanikK[i1]);
                        aykB = i1;
                    }
                    if (aykBOp < 0f) { aykSonukB.style.visibility = Visibility.Visible; aykYanikB.style.visibility = Visibility.Visible; }
                    if (Mathf.Abs(fr - aykBOp) > 0.01f)
                    {
                        aykSonukB.style.opacity = fr;
                        aykYanikB.style.opacity = fr;
                        aykBOp = fr;
                    }
                }
                else if (aykBOp >= 0f)
                {
                    aykSonukB.style.visibility = Visibility.Hidden;
                    aykYanikB.style.visibility = Visibility.Hidden;
                    aykBOp = -1f;
                }
            }
            // yanık kareler Dil spotunun yamasıyla aynı saydamlıkta (USS geçişi ve nefesi dahil: yamanın o anki değeri)
            float op = aykDilEl != null && aykDilEl.vurgu != null ? aykDilEl.vurgu.resolvedStyle.opacity : 0f;
            if (float.IsNaN(op)) op = 0f;
            if (Mathf.Abs(op - aykYanikOp) > 0.004f)
            {
                aykYanikKap.style.opacity = op;
                aykYanikOp = op;
                bool gizli = op <= 0.002f;
                if (gizli != aykYanikGizli)
                {
                    aykYanikKap.style.visibility = gizli ? Visibility.Hidden : Visibility.Visible;
                    aykYanikGizli = gizli;
                }
            }
        }

        // ------------------------------------------------------------------ ses: kürenin ekseninde hafif yatak hışırtısı
        const int AykSesHizi = 44100;

        /// <summary>Dönüşle aynı uzunlukta yumuşak hışırtı ve pimin tıkırtısı (dönüşün hızıyla: başta en hızlı ve parlak, sonra söner).
        /// Dosya yok: koddan sentezlenir, süreye göre (0,1 sn adımla) bir kez. Efekt sesi kapalıysa çalmaz.</summary>
        static void AykSesCal(float sure)
        {
            if (!GameSounds.Enabled || Application.isBatchMode) return;
            int anahtar = Mathf.Clamp(Mathf.RoundToInt(sure * 10f), 2, 30);
            if (!aykSesler.TryGetValue(anahtar, out var klip) || klip == null)
            {
                klip = SesSentez.Klip("Ayarlar_kure_" + anahtar, AykSesVeri(anahtar / 10f), AykSesHizi);   // dil:yok
                aykSesler[anahtar] = klip;
            }
            GameSounds.PlayKlip(klip, 0.28f);
        }

        static float[] AykSesVeri(float sure)
        {
            int n = (int)((sure + 0.12f) * AykSesHizi);
            var d = new float[n];
            var r = new System.Random(4242);
            float lp = 0f, lp2 = 0f, faz = 0f, tik = 0f, enCok = 1e-4f;
            for (int j = 0; j < n; j++)
            {
                float t = j / (float)AykSesHizi, p = Mathf.Clamp01(t / sure);
                float v = Mathf.Clamp01(p / 0.07f) * (1f - p) * (1f - p);   // dönüş eğrisinin (AykYumusat) hızı: hemen tepe, sonra söner
                float g = (float)(r.NextDouble() * 2.0 - 1.0);
                lp += (g - lp) * (0.015f + 0.09f * v);       // hızlandıkça parlaklaşan alçak hışırtı
                lp2 += (lp - lp2) * 0.25f;
                float zarf = Mathf.Clamp01(t / 0.03f) * (t > sure ? Mathf.Clamp01(1f - (t - sure) / 0.12f) : 1f);
                float s = lp2 * (0.25f + 0.75f * v);
                faz += (5f + 28f * v) / AykSesHizi;          // eksen piminin tıkırtısı, hızla sıklaşır
                if (faz >= 1f) { faz -= 1f; tik = 0.5f + 0.3f * (float)r.NextDouble(); }
                tik *= 0.985f;
                s += tik * 0.35f * v * (float)(r.NextDouble() * 2.0 - 1.0);
                s *= zarf;
                d[j] = s;
                enCok = Mathf.Max(enCok, Mathf.Abs(s));
            }
            float k = 0.6f / enCok;
            for (int j = 0; j < n; j++) d[j] *= k;
            return d;
        }
    }
}
