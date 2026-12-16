using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Rozet masasındaki kalemin katmanının yeri (Resources/UI/RozetKutusu[Toon]/kalem_yer.json; Tools/Blender/rozet_kutusu.py >
    /// kalem_katmani yazar). x0..y1: kalem.png ve kalem_yok.png'nin sahne.png'deki dikdörtgeni (0–1); cx, cy: kalemin ortası (0–1);
    /// ex, ey: ekseni (ucuna doğru, resimde; y aşağı); nx, ny: yuvarlanma yönü (birim); r: altı köşeli gövdenin yarıçapı, boy: kalemin
    /// boyu (ikisi de resim genişliğinin oranı). Bir yüz yuvarlanınca kalem bir yarıçap kayar.
    /// </summary>
    [Serializable]
    public class RkKalemYer
    {
        public int surum, genislik, yukseklik;
        public bool toon;
        public float x0, y0, x1, y1, cx, cy, ex, ey, nx, ny, r, boy;
    }

    /// <summary>
    /// Rozet panosunun masası (tecrübe ekranı) dokununca canlanır. Sahne önceden render edilmiş tek resim; hepsi canlı katmanda
    /// (RkCanliKur'un katmanı, sahnenin tasarım boyunda; kutunun, kartların ve düğmelerin ALTINDA: rozet / geliştirme seçimi,
    /// odak görünümü ve düğmeler hep önce gelir). Odak açıkken masa tıklanmaz ve telefona bildirim düşmez.
    ///  • Telefon: 25–60 sn'de bir bildirim gelir: kilit ekranının üstünden aşağı bir bildirim kartı kayar (kilit ekranındaki
    ///    kartların biçimi; oyunun kısa metinleri, oyunun diliyle), telefon masada iki kez kısa titrer (yatay sarsıntı) ve masaya
    ///    vızıldar. Tıklayınca da bir kez. Titreşim: sahne resminden telefonun döndürülmüş, köşeleri yuvarlak kesiti (RkKesitKur)
    ///    ve kilit ekranının yazıları birlikte birkaç piksel sağa sola gider; arkada kalan asıl resim kenarda hafif bulanıklık gibi
    ///    görünür. Yalnız sarsılırken çizilir.
    ///  • Kalem (sağda, banknotların üstündeki kurşun kalem): tıklayınca 3–4 yüz yuvarlanır (dönerek kayar, sabit sürtünmeyle
    ///    yavaşlayıp durur), yine tıklayınca geri yuvarlanır; her yüzde tahtada küçük bir "tok" ve hafif yuvarlanma hışırtısı.
    ///    Kalem render'da ayrı katmandır (kalem.png: kalem + gölgesi; kalem_yok.png: kalemsiz masa yaması; Kurye Tycoon > Blender >
    ///    Rozet panosu: yalnız kalem katmanı). Dosyalar yoksa kalem tıklanmaz (eski hâl). Kalem yerine dönünce katmanlar gizlenir
    ///    (sahne.png bire bir).
    ///  • Bozuk paralar: u253'te kapatıldı (RkParaAcik). Açılırsa tıklanan jeton hafifçe zıplar, yanındakiler gecikip daha az;
    ///    metal şıngırtısı.
    ///  • Kahve: tıklayınca ya da üstüne gelince dokunulan yerden halka halka dalgalar yayılır (fincanın içinde kalır, buharın
    ///    köpüğünün renginde, sürekli sönerek; u253), hafif "şıp".
    /// Sesler koddan sentezlenir (RozetMasaSesleri, UiRozetMasaSesleri.cs). Grafik kalitesi Düşük'ken tek dalga, jeton gölgesi yok.
    /// Toon görünümde (rkToonKurulu) dalgalar ve gölgeler düz, kademeli.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Masanın canlı eşyalarının durumu (RkMasaKur kurar, RkMasaKare her kare yürütür; pano yeniden kurulunca gider).</summary>
        sealed class RkMasa
        {
            public bool toon, dusuk;
            // telefon
            public VisualElement telKesit, telYazilar;
            public float telBas = -100f, sonrakiBildirim;
            public VisualElement bildirim, bildirimSimge;
            public Label bildirimUyg, bildirimZaman, bildirimMetin;
            public float bildirimBas = -100f, bildirimGizli;
            public int bildirimSira;
            public VisualElement bildirimKutu;
            /// <summary>u253: kilit ekranı (inen kart geri çekilirken bildirim onun listesine girer) ve henüz girmemiş bildirim.</summary>
            public RkKilitEl kilit;
            public string bekUyg, bekMetin; public Icons.Kind bekTur; public bool bekVar;
            // kalem
            public VisualElement kalemYama, kalemKatman, kalemTik;
            public float kalemCx, kalemCy, kalemNx, kalemNy, kalemR;
            public float kalemP, kalemP0, kalemP1, kalemBas = -100f, kalemSure;
            public bool kalemOynuyor;
            // paralar
            public RkPara[] paralar;
            // kahve
            public VisualElement[] halkalar;
            public float[] halkaBas;
            public Vector2[] halkaYer;
            public float kahveR, kahveSon = -100f;
            public int halkaSira;
        }

        /// <summary>Bir jetonun kesiti (sahne resminden yuvarlak kırpılmış) ve zıplaması.</summary>
        sealed class RkPara
        {
            public VisualElement kesit, golge;
            public float r, bas = -100f, guc, yanX;
            public int grup;
        }

        // ---- sabitler (tasarım px'i: sahne 1920 genişlikte)
        /// <summary>Telefonun bir sonraki bildirimine kadar (sn).</summary>
        const float RkBildirimEnAz = 25f, RkBildirimEnCok = 60f;
        /// <summary>Bildirim kartının ekranda kaldığı süre (iniş ve kalkış dahil, sn).</summary>
        const float RkBildirimSure = 4.2f;
        /// <summary>Titreşim: iki atım (sn) ve sarsıntının genliği (px) ve frekansı (Hz).</summary>
        const float RkTitresimSure = 0.75f, RkTitresimGenlik = 1.4f, RkTitresimHz = 27f;
        /// <summary>Jetonun zıplaması: ilk sıçrama ve küçük geri sekme (sn), en çok büyüme.</summary>
        /// <summary>u253: bozuk paraların zıplayıp şıngırdaması kapalı.</summary>
        static readonly bool RkParaAcik = false;
        const float RkParaSicrama = 0.22f, RkParaSekme = 0.12f, RkParaBuyume = 0.10f;
        /// <summary>Kahvedeki bir halkanın ömrü (sn) ve aynı dokunuştaki halkaların aralığı (sn).</summary>
        const float RkHalkaOmur = 1.35f, RkHalkaAra = 0.11f;

        /// <summary>
        /// Jetonların sahne.png'deki yeri ve yarıçapı (0–1; yarıçap genişliğin oranı) ve grubu (aynı gruptakiler birlikte
        /// şıngırdar). Render'dan ölçüldü (rozet_kutusu.py > masa_ciz: "jeton" u 0.720, "paralar" u 0.8235, "tek_jeton" u 0.210;
        /// klasik ve toon aynı geometri). Eşyalar taşınırsa burası da güncellenmeli.
        /// </summary>
        static readonly Vector4[] RkParaYerleri =
        {
            new Vector4(1384.5f / 1920f, 777.5f / 1080f, 24.5f / 1920f, 0f),   // banknotların üstündeki büyük altın jeton ("OP")
            new Vector4(1586.5f / 1920f, 774.5f / 1080f, 23.5f / 1920f, 0f),   // sağdaki kulenin tepesindeki altın jeton
            new Vector4(1582.5f / 1920f, 825.0f / 1080f, 18.5f / 1920f, 0f),   // kulenin altındaki tek gümüş jeton
            new Vector4(403.75f / 1920f, 587.5f / 1080f, 18.75f / 1920f, 1f),  // telefonun altında, fişin yanındaki gümüş jeton
        };

        /// <summary>Telefon gövdesinin, kilit ekranının dörtgenine (yazilar.json > ekranlar > telefon) göre payları (1920 px'te):
        /// gövde ekrandan biraz geniş ve uzun, perspektiften sağ yanı görünür (orta sağa kayık). Render'dan ölçüldü.</summary>
        const float RkTelEnPay = 18f, RkTelBoyPay = 16f, RkTelSagKayma = 5f, RkTelKose = 20f;

        static RkKalemYer rkKalemYer, rkToonKalemYer;
        static bool rkKalemArandi, rkToonKalemArandi;

        /// <summary>Kalemin katman yeri (sahneyle aynı klasörden; yoksa null).</summary>
        static RkKalemYer RkKalemYeri(bool toonKlasor)
        {
            if (toonKlasor ? rkToonKalemArandi : rkKalemArandi) return toonKlasor ? rkToonKalemYer : rkKalemYer;
            if (toonKlasor) rkToonKalemArandi = true; else rkKalemArandi = true;
            RkKalemYer y = null;
            var ta = Resources.Load<TextAsset>((toonKlasor ? RkToonKlasor : RkKlasor) + "kalem_yer");   // dil:yok
            if (ta != null)
            {
                try
                {
                    y = JsonUtility.FromJson<RkKalemYer>(ta.text);
                    if (y != null && (y.x1 <= y.x0 || y.y1 <= y.y0 || y.r <= 0f)) y = null;
                }
                catch (Exception ex) { Debug.LogWarning("Rozet masası: kalem_yer.json okunamadı, kalem oynamaz: " + ex.Message); y = null; }
            }
            if (toonKlasor) rkToonKalemYer = y; else rkKalemYer = y;
            return y;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void RkMasaSifirla()
        {
            rkKalemYer = null; rkToonKalemYer = null; rkKalemArandi = false; rkToonKalemArandi = false;
        }

        static bool RkMasaDusuk => GrafikKalitesi.Seviye == GrafikKalitesi.Dusuk;

        static StyleCursor RkMasaImlec() => new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });

        /// <summary>
        /// Masanın canlı eşyalarını canlı katmana kurar (RkCanliKur'dan; kat sahnenin tasarım boyunda: gen x yuk). kahve: fincanın
        /// yeri (yazilar.json > canli), kilit: telefonun kilit ekranı (yoksa null: eski sahne, bildirim kartı yok ama telefon yine titrer).
        /// </summary>
        RkMasa RkMasaKur(VisualElement kat, RkYazilar tablo, float gen, float yuk, RkCanli kahve, RkKilitEl kilit, bool toon)
        {
            if (kat == null || gen <= 0f || yuk <= 0f) return null;
            var sahneDoku = RkSahneDoku();
            if (sahneDoku == null) return null;
            var m = new RkMasa { toon = toon, dusuk = RkMasaDusuk };
            float olcek = gen / 1920f;
            float simdi = Time.unscaledTime;
            var imlec = RkMasaImlec();

            // ---- kalem (katman dosyaları varsa): yama ve katman en altta (buharın ve telefonun altında; uzaktalar)
            bool toonKlasor = RkToonSahne;
            string klasor = toonKlasor ? RkToonKlasor : RkKlasor;
            var ky = RkKalemYeri(toonKlasor);
            var kalemDoku = ky != null ? RkKlasorDoku(klasor, "kalem") : null;      // dil:yok
            var yamaDoku = ky != null ? RkKlasorDoku(klasor, "kalem_yok") : null;   // dil:yok
            if (ky != null && kalemDoku != null && yamaDoku != null)
            {
                var dik = Rect.MinMaxRect(ky.x0 * gen, ky.y0 * yuk, ky.x1 * gen, ky.y1 * yuk);
                m.kalemYama = RkMasaResim(kat, "rk-masa-kalem-yama", yamaDoku, dik, 0);
                m.kalemKatman = RkMasaResim(kat, "rk-masa-kalem", kalemDoku, dik, 1);
                m.kalemYama.style.display = DisplayStyle.None;
                m.kalemKatman.style.display = DisplayStyle.None;
                m.kalemCx = ky.cx * gen;
                m.kalemCy = ky.cy * yuk;
                float nb = Mathf.Sqrt(ky.nx * ky.nx + ky.ny * ky.ny);
                m.kalemNx = nb > 1e-4f ? ky.nx / nb : 0f;
                m.kalemNy = nb > 1e-4f ? ky.ny / nb : -1f;
                m.kalemR = Mathf.Max(1f, ky.r * gen);
                float kalemBoy = Mathf.Max(20f, ky.boy * gen);
                float kalemAci = Mathf.Atan2(ky.ey, ky.ex) * Mathf.Rad2Deg;
                m.kalemTik = RkMasaTikAlan(kat, m.kalemCx, m.kalemCy, kalemBoy + 8f * olcek, 2f * m.kalemR + 10f * olcek, kalemAci, imlec);
                m.kalemTik.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0 || rkOdakKod != null) return;
                    ev.StopPropagation();
                    RkKalemYuvarla(m);
                });
            }

            // ---- telefon: titreşim kesiti (kilit ekranının yazılarının altında) ve bildirim kartı
            var telefon = RkEkranBul(tablo, "telefon");   // dil:yok
            if (telefon != null)
            {
                float ux = (telefon.x1 - telefon.x0) * gen, uy = (telefon.y1 - telefon.y0) * yuk;
                float vx = (telefon.x3 - telefon.x0) * gen, vy = (telefon.y3 - telefon.y0) * yuk;
                float tx = (telefon.x0 + telefon.x1 + telefon.x2 + telefon.x3) * 0.25f * gen + RkTelSagKayma * olcek;
                float ty = (telefon.y0 + telefon.y1 + telefon.y2 + telefon.y3) * 0.25f * yuk;
                float telAci = (Mathf.Atan2(uy, ux) + Mathf.Atan2(-vx, vy)) * 0.5f * Mathf.Rad2Deg;
                float telEn = Mathf.Sqrt(ux * ux + uy * uy) + RkTelEnPay * olcek, telBoy = Mathf.Sqrt(vx * vx + vy * vy) + RkTelBoyPay * olcek;
                m.telYazilar = kilit != null && kilit.ic != null ? kilit.ic.parent?.parent : null;   // RkEkranKur'un dış öğesi
                int sira = m.telYazilar != null && m.telYazilar.parent == kat ? kat.IndexOf(m.telYazilar) : -1;
                m.telKesit = RkKesitKur(kat, sira, sahneDoku, gen, yuk, tx, ty, telEn, telBoy, telAci, RkTelKose * olcek);
                m.telKesit.style.display = DisplayStyle.None;
                var telTik = RkMasaTikAlan(kat, tx, ty, telEn, telBoy, telAci, imlec);
                telTik.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0 || rkOdakKod != null) return;
                    ev.StopPropagation();
                    if (Time.unscaledTime - m.telBas > 1.1f) RkTelefonBildir(m);
                });
                if (kilit != null && kilit.ic != null) RkBildirimKur(m, kilit, tablo, telefon, gen, yuk);
            }
            m.sonrakiBildirim = simdi + UnityEngine.Random.Range(RkBildirimEnAz, RkBildirimEnCok);

            // ---- bozuk paralar (u253: kapalı; oyuncu zıplamayı ve şıngırtıyı istemedi. RkParaAcik ile geri açılır)
            if (RkParaAcik) {
            m.paralar = new RkPara[RkParaYerleri.Length];
            for (int i = 0; i < RkParaYerleri.Length; i++)
            {
                var py = RkParaYerleri[i];
                float pcx = py.x * gen, pcy = py.y * yuk, pr = py.z * gen;
                var p = new RkPara { r = pr, grup = Mathf.RoundToInt(py.w) };
                p.golge = U.Gecirgen(kat, "rk-masa-para-golge");
                RkYerlestir(p.golge, pcx, pcy, pr * 2.3f, pr * 2.3f);
                p.golge.style.backgroundImage = new StyleBackground(toon ? RkToonDaire() : RkYumusak());
                p.golge.style.display = DisplayStyle.None;
                p.kesit = RkKesitKur(kat, -1, sahneDoku, gen, yuk, pcx, pcy, pr * 2f + 1f, pr * 2f + 1f, 0f, pr + 0.5f);
                p.kesit.style.display = DisplayStyle.None;
                m.paralar[i] = p;
            }
            for (int i = 0; i < m.paralar.Length; i++)
            {
                var py = RkParaYerleri[i];
                int sec = i;
                var tik = RkMasaTikAlan(kat, py.x * gen, py.y * yuk, py.z * gen * 2.2f, py.z * gen * 2.2f, 0f, imlec);
                tik.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0 || rkOdakKod != null) return;
                    ev.StopPropagation();
                    RkParaSingirdat(m, sec);
                });
            }
            }

            // ---- kahve: halka dalgalar (fincanın içinde kırpılır)
            if (kahve != null && kahve.r > 0f)
            {
                float kx = kahve.x * gen, ky2 = kahve.y * yuk;
                m.kahveR = kahve.r * gen * 0.9f;
                var kirp = U.Gecirgen(kat, "rk-masa-kahve");
                RkYerlestir(kirp, kx, ky2, m.kahveR * 2f, m.kahveR * 2f);
                RkYuvarlak(kirp, m.kahveR);
                int n = m.dusuk ? 1 : 3;
                m.halkalar = new VisualElement[n * 2];   // art arda iki dokunuşa yetsin
                m.halkaBas = new float[m.halkalar.Length];
                m.halkaYer = new Vector2[m.halkalar.Length];
                for (int i = 0; i < m.halkalar.Length; i++)
                {
                    var h = U.Gecirgen(kirp, "rk-masa-halka");
                    h.style.display = DisplayStyle.None;
                    m.halkalar[i] = h;
                    m.halkaBas[i] = -100f;
                }
                var kahveTik = U.El(kat, "rk-masa-tik");
                RkYerlestir(kahveTik, kx, ky2, m.kahveR * 2f, m.kahveR * 2f);
                kahveTik.style.cursor = imlec;
                kahveTik.RegisterCallback<ClickEvent>(ev =>
                {
                    if (ev.button != 0 || rkOdakKod != null) return;
                    ev.StopPropagation();
                    RkKahveDokun(m, ev.localPosition, 0.15f);
                });
                kahveTik.RegisterCallback<PointerEnterEvent>(ev =>
                {
                    if (rkOdakKod != null) return;
                    RkKahveDokun(m, ev.localPosition, 0.9f);
                });
            }
            return m;
        }

        /// <summary>Canlı katmanda bir resim öğesi (dikdörtgen tasarım px'i; sira: katmandaki yeri).</summary>
        static VisualElement RkMasaResim(VisualElement kat, string sinif, Texture2D doku, Rect r, int sira)
        {
            var e = new VisualElement { pickingMode = PickingMode.Ignore };
            e.AddToClassList(sinif);
            e.style.position = Position.Absolute;
            e.style.left = r.xMin;
            e.style.top = r.yMin;
            e.style.width = r.width;
            e.style.height = r.height;
            e.style.backgroundImage = new StyleBackground(doku);
            kat.Insert(Mathf.Clamp(sira, 0, kat.childCount), e);
            return e;
        }

        /// <summary>Tıklama alanı: (cx, cy) merkezli, g x y boyunda, aci derece dönük, görünmez; imleç sıcak nokta halkası.</summary>
        static VisualElement RkMasaTikAlan(VisualElement kat, float cx, float cy, float g, float y, float aci, StyleCursor imlec)
        {
            var e = U.El(kat, "rk-masa-tik");
            RkYerlestir(e, cx, cy, g, y);
            e.style.transformOrigin = new TransformOrigin(Length.Percent(50f), Length.Percent(50f), 0f);
            if (Mathf.Abs(aci) > 0.01f) e.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            e.style.cursor = imlec;
            return e;
        }

        static void RkYuvarlak(VisualElement e, float r)
        {
            e.style.borderTopLeftRadius = r;
            e.style.borderTopRightRadius = r;
            e.style.borderBottomLeftRadius = r;
            e.style.borderBottomRightRadius = r;
        }

        /// <summary>
        /// Sahne resminden döndürülmüş, köşeleri yuvarlak bir kesit: dış öğe (cx, cy) merkezli, g x y boyunda, aci derece döner ve
        /// kırpar; içindeki tam boy sahne (gen x yuk) aynı nokta çevresinde ters döner: resim yerinde kalır, yalnız kesit kırpılır.
        /// Dış öğe kaydırılınca / büyütülünce eşya (resmiyle) oynar. sira &gt;= 0: katmanda o sıraya (yazıların altına) konur.
        /// </summary>
        static VisualElement RkKesitKur(VisualElement kat, int sira, Texture2D doku, float gen, float yuk, float cx, float cy,
                                        float g, float y, float aci, float kose)
        {
            var dis = new VisualElement { pickingMode = PickingMode.Ignore };
            dis.AddToClassList("rk-masa-kesit");
            RkYerlestir(dis, cx, cy, g, y);
            RkYuvarlak(dis, kose);
            dis.style.transformOrigin = new TransformOrigin(Length.Percent(50f), Length.Percent(50f), 0f);
            if (Mathf.Abs(aci) > 0.01f) dis.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            var ic = U.Gecirgen(dis, "rk-masa-kesit-ic");
            ic.style.position = Position.Absolute;
            ic.style.left = -(cx - g * 0.5f);
            ic.style.top = -(cy - y * 0.5f);
            ic.style.width = gen;
            ic.style.height = yuk;
            ic.style.backgroundImage = new StyleBackground(doku);
            ic.style.transformOrigin = new TransformOrigin(new Length(cx), new Length(cy), 0f);
            if (Mathf.Abs(aci) > 0.01f) ic.style.rotate = new Rotate(new Angle(-aci, AngleUnit.Degree));
            if (sira >= 0 && sira <= kat.childCount) kat.Insert(sira, dis);
            else kat.Add(dis);
            return dis;
        }

        // ------------------------------------------------------------------ telefon: bildirim ve titreşim

        /// <summary>Kilit ekranının üstünden inen bildirim kartı (ilk kartın enine, ekranın tepesinde; gizli kurulur).</summary>
        void RkBildirimKur(RkMasa m, RkKilitEl kilit, RkYazilar tablo, RkEkran telefon, float gen, float yuk)
        {
            float G = kilit.G, Y = kilit.Y;
            if (G <= 0f || Y <= 0f) return;
            Rect kart;
            if (!RkEkranIci(telefon, RkEkranBul(tablo, "tel_kart0"), gen, yuk, G, Y, out kart))   // dil:yok
                kart = new Rect(G * 0.04f, Y * 0.42f, G * 0.92f, Y * 0.115f);
            var b = U.Gecirgen(kilit.ic, "rk-kilit-kart", "rk-masa-bildirim");
            // u313 (Erman): toon'da kart ekranın tepesine (tarih / saatin üstüne) değil, bildirim listesinin ilk kartının yerine
            // iner (diğer bildirimlerin üstüne gelir): buzlu camla belirir, sonra yerinde söner ve listedeki kart olarak kalır.
            float ust = m.toon ? kart.yMin : Y * 0.035f;
            // u315: toon'da alttaki kartın (render'daki buzlu cam) kenarı inen kartın kenarından az taşıp görünüyordu: kart her
            // yanda biraz büyük (enin %1,5'i, boyun %5'i) ve camı biraz daha dolu (RozetToon.uss)
            if (m.toon) RkKutuyaKoy(b, new Rect(kart.xMin - kart.width * 0.015f, ust - kart.height * 0.05f, kart.width * 1.03f, kart.height * 1.10f));
            else RkKutuyaKoy(b, new Rect(kart.xMin, ust, kart.width, kart.height));
            float kose = kart.height * 0.24f;
            RkYuvarlak(b, kose);
            b.style.paddingLeft = kart.width * (m.toon ? 0.230f : 0.215f);   // u315: toon kart solda %1,5 büyük
            b.style.paddingRight = kart.width * 0.045f;
            // simge: kartın solunda yuvarlak köşeli beyaz kare (kilit ekranındaki kartların simgesi gibi)
            var kutu = U.Gecirgen(b, "rk-masa-bildirim-simge");
            // u314: toon'da listenin ilk kartındaki simge kutusuyla aynı yer ve boy (UiRozetPanosu.cs: %10 büyük): üstüne tam
            // oturur, alttaki kartın simgesi kenarından görünmez (Erman: "alttaki hâlâ orada, simgesi duruyor")
            float sb = kart.width * 0.13f * (m.toon ? 1.10f : 1f);
            kutu.style.position = Position.Absolute;
            kutu.style.left = kart.width * 0.035f - (m.toon ? kart.width * 0.13f * 0.05f - kart.width * 0.015f : 0f);
            kutu.style.top = (kart.height - sb) * 0.5f + (m.toon ? kart.height * 0.05f : 0f);
            kutu.style.width = sb;
            kutu.style.height = sb;
            RkYuvarlak(kutu, sb * 0.26f);
            // u253: simge kilit ekranındaki kartlarla aynı dilde (renkli kare + beyaz işaret)
            m.bildirimSimge = U.Gecirgen(kutu, "rk-masa-bildirim-ikon");
            m.bildirimSimge.style.width = sb * 0.66f;
            m.bildirimSimge.style.height = sb * 0.66f;
#if UNITY_2022_2_OR_NEWER
            m.bildirimSimge.style.backgroundSize = new BackgroundSize(BackgroundSizeType.Contain);
#endif
            m.bildirimKutu = kutu;
            if (m.toon) kutu.style.display = DisplayStyle.None;   // u318: simgeyi listenin ilk kartı gösterir (RkTelefonBildir)
            m.kilit = kilit;
            var satir = U.Gecirgen(b, "rk-kilit-ust");
            m.bildirimUyg = U.Kalin(satir, "", "rk-kilit-uyg");
            m.bildirimZaman = U.Yazi(satir, "", "rk-kilit-zaman");
            m.bildirimMetin = U.Yazi(b, "", "rk-kilit-govde");
            m.bildirimGizli = m.toon ? -kart.height * 0.45f : -(ust + kart.height + 12f);
            b.style.translate = new Translate(0f, m.bildirimGizli);
            b.style.display = DisplayStyle.None;
            m.bildirim = b;
        }

        /// <summary>Telefona bildirim düşer: kart iner (varsa), telefon titrer ve vızıldar.</summary>
        void RkTelefonBildir(RkMasa m)
        {
            float simdi = Time.unscaledTime;
            m.telBas = simdi;
            m.sonrakiBildirim = simdi + UnityEngine.Random.Range(RkBildirimEnAz, RkBildirimEnCok);
            RozetMasaSesleri.Cal("titresim");   // dil:yok
            if (m.bildirim == null) return;
            RkBildirimListeye(m);   // önceki kart hâlâ ekrandaysa onun bildirimi şimdi listeye girer
            var (uyg, metin, simge) = RkBildirimMetni(m.bildirimSira++);
            U.Metin(m.bildirimUyg, uyg);
            U.Metin(m.bildirimZaman, Dil.L("şimdi"));
            U.Metin(m.bildirimMetin, metin);
            RkSimgeBoya(m.bildirimKutu, m.bildirimSimge, simge);
            m.bekUyg = uyg; m.bekMetin = metin; m.bekTur = simge; m.bekVar = true;
            if (m.toon && m.kilit != null) m.kilit.ilkGizle = 1f;   // u314: ilk kart bildirim sönene kadar görünmez (altta eskisi kalmasın)
            if (m.toon) RkBildirimListeye(m);   // u313: liste hemen kayar, yeni bildirim ilk kartta (inen kartın altında) belirir
            // u316: listenin ilk kartının simge kutusu hemen yeni bildirimin rengine / simgesine boyanır (liste 0,16 sn sonra yazılıyordu:
            // o arada eski bildirimin simgesi inen kartın yarı saydam simgesinin altından görünüyordu)
            if (m.toon && m.kilit != null && m.kilit.kSimgeKutu != null && m.kilit.kSimgeKutu.Length > 0 && m.kilit.kSimgeKutu[0] != null)
                RkSimgeBoya(m.kilit.kSimgeKutu[0], m.kilit.kSimge[0], simge);
            m.bildirim.style.display = DisplayStyle.Flex;
            // u318 (toon): kart listenin ilk kartının hemen ARKASINA girer: o kartın yazısı gizli (ilkGizle), simgesi (hemen yeni
            // bildirimle boyanmış) inen kartın üstünde kalır. İnen kartın kendi simgesi yok: iki simge hiç üst üste binmez (u314–u317'de
            // birkaç piksel kayık ikinci kare kenardan seçiliyordu). Klasikte kart en üstte, kendi simgesiyle.
            var ilkKart = m.toon && m.kilit?.kSimgeKutu != null && m.kilit.kSimgeKutu.Length > 0 ? m.kilit.kSimgeKutu[0]?.parent : null;
            if (ilkKart != null && ilkKart.parent == m.bildirim.parent) m.bildirim.PlaceBehind(ilkKart);
            else m.bildirim.BringToFront();
            m.bildirimBas = simdi;
        }

        /// <summary>u253: inen kartın bildirimi kilit ekranının listesine girer (bir kez).</summary>
        static void RkBildirimListeye(RkMasa m)
        {
            if (!m.bekVar) return;
            m.bekVar = false;
            RkKilitEkle(m.kilit, m.bekUyg, m.bekMetin, m.bekTur);
        }

        /// <summary>Sıradaki bildirimin uygulaması, metni ve simgesi (oyunun kısa metinleri; hepsi dil dosyalarında var).</summary>
        static (string, string, Icons.Kind) RkBildirimMetni(int sira)
        {
            const string marka = "Order Please";   // dil:yok (marka adı çevrilmez)
            long puan = Tecrube.Veri.puan;
            switch (((sira % 6) + 6) % 6)
            {
                case 0: return (marka, Dil.L("Yeni sipariş"), Icons.Kind.Orders);
                case 1: return (Dil.L("Kuryeler"), Dil.L("Teslim edildi"), Icons.Kind.Couriers);
                case 2: return (Dil.L("Müşteri"), Dil.L("Beş yıldız"), Icons.Kind.Heart);
                case 3: return (Dil.L("Bahşiş"), "+" + Dil.Para(UnityEngine.Random.Range(2, 9) * 0.5, false), Icons.Kind.Coins);
                case 4: return (Dil.L("Faturalar"), Dil.L("Fatura ödendi"), Icons.Kind.Finance);
                default:
                    return (Dil.L("Tecrübe"), puan > 0 ? Dil.F("{0} harcanabilir puanın var", puan) : Dil.L("Tecrübe puanı kazandın"), Icons.Kind.Star);
            }
        }

        // ------------------------------------------------------------------ kalem

        /// <summary>Kalem tıklandı: yerindeyse 3–4 yüz yuvarlanır (banknotların üstüne), uzaktaysa geri yuvarlanır.</summary>
        static void RkKalemYuvarla(RkMasa m)
        {
            float simdi = Time.unscaledTime;
            if (m.kalemOynuyor) return;
            int yuz;
            float hedef;
            if (m.kalemP < m.kalemR * 1.5f)
            {
                yuz = UnityEngine.Random.Range(3, 5);           // 3 ya da 4
                hedef = yuz * m.kalemR;
            }
            else
            {
                yuz = Mathf.Max(1, Mathf.RoundToInt(m.kalemP / m.kalemR));
                hedef = 0f;
            }
            m.kalemP0 = m.kalemP;
            m.kalemP1 = hedef;
            m.kalemSure = RozetMasaSesleri.KalemSure(yuz);
            m.kalemBas = simdi;
            m.kalemOynuyor = true;
            m.kalemYama.style.display = DisplayStyle.Flex;
            m.kalemKatman.style.display = DisplayStyle.Flex;
            RozetMasaSesleri.Cal("kalem", yuz);   // dil:yok
        }

        // ------------------------------------------------------------------ paralar

        static void RkParaSingirdat(RkMasa m, int sec)
        {
            if (m.paralar == null || sec < 0 || sec >= m.paralar.Length) return;
            float simdi = Time.unscaledTime;
            var p0 = m.paralar[sec];
            if (simdi - p0.bas < 0.12f) return;   // aynı jetona art arda çok hızlı tıklama: tek şıngırtı
            int komsu = 0;
            for (int i = 0; i < m.paralar.Length; i++)
            {
                var p = m.paralar[i];
                if (p.grup != p0.grup) continue;
                bool ana = i == sec;
                if (!ana && simdi - p.bas < RkParaSicrama + RkParaSekme) continue;   // hâlâ zıplıyor
                p.bas = ana ? simdi : simdi + 0.05f + 0.04f * komsu++;
                p.guc = ana ? 1f : 0.45f;
                p.yanX = UnityEngine.Random.Range(-1f, 1f);
                p.kesit.style.display = DisplayStyle.Flex;
                if (!m.dusuk) p.golge.style.display = DisplayStyle.Flex;
            }
            RozetMasaSesleri.Cal("para", komsu);   // dil:yok
        }

        // ------------------------------------------------------------------ kahve

        /// <summary>Kahveye dokunuldu (yer: dokunma alanının yerel px'i): dokunulan yerden halkalar yayılır. bekle: son dokunuştan
        /// bu kadar sn geçmediyse yok sayılır (üstüne gelme sık tetiklemesin).</summary>
        static void RkKahveDokun(RkMasa m, Vector3 yer, float bekle)
        {
            if (m.halkalar == null || m.halkalar.Length == 0) return;
            float simdi = Time.unscaledTime;
            if (simdi - m.kahveSon < bekle) return;
            m.kahveSon = simdi;
            float R = m.kahveR;
            var d = new Vector2(yer.x - R, yer.y - R);
            float enCok = R * 0.55f;
            if (d.magnitude > enCok) d = d.normalized * enCok;   // dokunuş kenardaysa merkeze çekilir (halka fincanda kalsın)
            int n = m.dusuk ? 1 : 3;
            for (int i = 0; i < n; i++)
            {
                int k = m.halkaSira++ % m.halkalar.Length;
                m.halkaBas[k] = simdi + i * RkHalkaAra;
                m.halkaYer[k] = new Vector2(R + d.x, R + d.y);
                m.halkalar[k].style.display = DisplayStyle.Flex;
                m.halkalar[k].style.opacity = 0f;
            }
            RozetMasaSesleri.Cal("sip");   // dil:yok
        }

        // ------------------------------------------------------------------ kare

        /// <summary>Masanın bir karesi (RkCanliKur'un zamanlayıcısından, 16 ms; pano kapalıyken duraklar).</summary>
        void RkMasaKare(RkMasa m)
        {
            if (m == null) return;
            float simdi = Time.unscaledTime;

            // telefon: kendiliğinden bildirim (odak açıkken bekler)
            if (simdi >= m.sonrakiBildirim)
            {
                if (rkOdakKod == null) RkTelefonBildir(m);
                else m.sonrakiBildirim = simdi + 5f;
            }
            float tt = simdi - m.telBas;
            if (tt >= 0f && tt < RkTitresimSure + 0.05f)
            {
                // iki atım (0–0,30 ve 0,45–0,75 sn), atımın başında ve sonunda yumuşak
                float zarf = RkAtim(tt, 0f, 0.30f) + RkAtim(tt, 0.45f, 0.30f);
                float dx = Mathf.Sin(tt * RkTitresimHz * 2f * Mathf.PI) * RkTitresimGenlik * zarf;
                float dy = Mathf.Sin(tt * RkTitresimHz * 1.3f * Mathf.PI + 1.1f) * RkTitresimGenlik * 0.18f * zarf;
                if (m.telKesit != null)
                {
                    m.telKesit.style.display = DisplayStyle.Flex;
                    m.telKesit.style.translate = new Translate(dx, dy);
                }
                if (m.telYazilar != null) m.telYazilar.style.translate = new Translate(dx, dy);
            }
            else if (m.telKesit != null && m.telKesit.style.display.value != DisplayStyle.None)
            {
                m.telKesit.style.display = DisplayStyle.None;
                m.telKesit.style.translate = new Translate(0f, 0f);
                if (m.telYazilar != null) m.telYazilar.style.translate = new Translate(0f, 0f);
            }
            if (m.bildirim != null && m.bildirimBas > 0f)
            {
                float bt = simdi - m.bildirimBas;
                if (bt > RkBildirimSure - 0.3f) RkBildirimListeye(m);   // kart yukarı çekilirken listeye girer
                if (bt > RkBildirimSure)
                {
                    m.bildirim.style.display = DisplayStyle.None;
                    m.bildirimBas = -100f;
                    if (m.kilit != null) m.kilit.ilkGizle = 0f;
                }
                else
                {
                    // 0,28 sn'de iner (yumuşak duruş), sonda 0,3 sn'de yukarı çekilir
                    float u = bt < 0.28f ? 1f - Mathf.Pow(1f - bt / 0.28f, 3f) : bt > RkBildirimSure - 0.3f ? 1f - Mathf.SmoothStep(0f, 1f, (bt - (RkBildirimSure - 0.3f)) / 0.3f) : 1f;
                    if (m.toon)
                    {
                        // u313: iner (0,28 sn), bekler, sonra yerinde yavaşça söner (1,2 sn): altındaki liste kartı "normale döner"
                        float gir = bt < 0.28f ? 1f - Mathf.Pow(1f - bt / 0.28f, 3f) : 1f;
                        float son = 1f - Mathf.SmoothStep(0f, 1f, (bt - (RkBildirimSure - 1.2f)) / 1.2f);
                        m.bildirim.style.translate = new Translate(0f, m.bildirimGizli * (1f - gir));
                        m.bildirim.style.opacity = Mathf.Min(Mathf.Lerp(0.2f, 1f, gir), son);
                        if (m.kilit != null) m.kilit.ilkGizle = son;   // u314: bildirim sönerken alttaki ilk kart onunla çapraz belirir
                    }
                    else
                    {
                        m.bildirim.style.translate = new Translate(0f, m.bildirimGizli * (1f - u));
                        m.bildirim.style.opacity = Mathf.Lerp(0.2f, 1f, u);   // u253: toon'da da yumuşak (kademe atlıyordu)
                    }
                }
            }

            // kalem: sabit sürtünmeyle yavaşlayan yuvarlanma (konum = 1 - (1 - u)^2)
            if (m.kalemOynuyor)
            {
                float u = Mathf.Clamp01((simdi - m.kalemBas) / Mathf.Max(0.05f, m.kalemSure));
                float e = 1f - (1f - u) * (1f - u);
                m.kalemP = Mathf.Lerp(m.kalemP0, m.kalemP1, e);
                m.kalemKatman.style.translate = new Translate(m.kalemNx * m.kalemP, m.kalemNy * m.kalemP);
                if (m.kalemTik != null) m.kalemTik.style.translate = new Translate(m.kalemNx * m.kalemP, m.kalemNy * m.kalemP);
                // altı köşeli gövde dönerken üstteki yüz değişir: yüz geçişlerinde hafif kararma
                float faz = Mathf.Repeat(m.kalemP / m.kalemR, 1f);
                float kar = 0.5f - 0.5f * Mathf.Cos(faz * 2f * Mathf.PI);
                float p = m.toon ? (kar > 0.5f ? 0.9f : 1f) : 1f - 0.09f * kar;
                m.kalemKatman.style.unityBackgroundImageTintColor = new Color(p, p, p, 1f);
                if (u >= 1f)
                {
                    m.kalemOynuyor = false;
                    m.kalemP = m.kalemP1;
                    m.kalemKatman.style.unityBackgroundImageTintColor = Color.white;
                    if (Mathf.Abs(m.kalemP) < 0.01f)
                    {
                        // yerine döndü: sahne.png'deki kalem bire bir; katmanlar gizlenir
                        m.kalemP = 0f;
                        m.kalemYama.style.display = DisplayStyle.None;
                        m.kalemKatman.style.display = DisplayStyle.None;
                        m.kalemKatman.style.translate = new Translate(0f, 0f);
                        if (m.kalemTik != null) m.kalemTik.style.translate = new Translate(0f, 0f);
                    }
                }
            }

            // paralar: sıçrama + küçük geri sekme (kesit büyür: masadan kalkar), altında gölge açılır
            if (m.paralar != null)
                foreach (var pa in m.paralar)
                {
                    if (pa.kesit.style.display.value == DisplayStyle.None) continue;
                    float pt = simdi - pa.bas;
                    float h = pt < 0f ? 0f : pt < RkParaSicrama ? Mathf.Sin(Mathf.PI * pt / RkParaSicrama)
                            : pt < RkParaSicrama + RkParaSekme ? 0.3f * Mathf.Sin(Mathf.PI * (pt - RkParaSicrama) / RkParaSekme) : -1f;
                    if (h < 0f)
                    {
                        pa.kesit.style.display = DisplayStyle.None;
                        pa.golge.style.display = DisplayStyle.None;
                        pa.kesit.style.scale = new Scale(Vector3.one);
                        pa.kesit.style.translate = new Translate(0f, 0f);
                        continue;
                    }
                    float hg = h * pa.guc;
                    float s = 1f + RkParaBuyume * hg;
                    pa.kesit.style.scale = new Scale(new Vector3(s, s, 1f));
                    pa.kesit.style.translate = new Translate(pa.yanX * 1.2f * hg, -1.5f * hg);
                    if (!m.dusuk)
                    {
                        float ga = m.toon ? (hg > 0.25f ? 0.30f : 0f) : 0.38f * hg;
                        pa.golge.style.opacity = ga;
                        pa.golge.style.translate = new Translate(2.5f * hg, 1.0f * hg);
                    }
                }

            // kahve: halkalar büyür ve söner
            if (m.halkalar != null)
                for (int i = 0; i < m.halkalar.Length; i++)
                {
                    var hl = m.halkalar[i];
                    if (hl.style.display.value == DisplayStyle.None) continue;
                    float ht = simdi - m.halkaBas[i];
                    if (ht < 0f) continue;
                    float u = ht / RkHalkaOmur;
                    if (u >= 1f) { hl.style.display = DisplayStyle.None; continue; }
                    float R = Mathf.Lerp(m.kahveR * 0.06f, m.kahveR * 1.05f, 1f - (1f - u) * (1f - u));
                    var yer = m.halkaYer[i];
                    hl.style.left = yer.x - R;
                    hl.style.top = yer.y - R;
                    hl.style.width = R * 2f;
                    hl.style.height = R * 2f;
                    RkYuvarlak(hl, R);
                    // u253: iki sahnede de sürekli sönüm (toon'daki kademeler halkayı birden yok ediyordu); renk kahvenin köpüğünden
                    float a = Mathf.Pow(1f - u, 1.4f) * (m.toon ? 0.62f : 0.5f);
                    hl.style.opacity = a;
                    float kal = m.toon ? Mathf.Lerp(1.8f, 1.1f, u) : Mathf.Lerp(1.5f, 0.7f, u);
                    hl.style.borderTopWidth = kal;
                    hl.style.borderBottomWidth = kal;
                    hl.style.borderLeftWidth = kal;
                    hl.style.borderRightWidth = kal;
                }
        }

        /// <summary>Titreşimin bir atımının zarfı: bas'ta başlar, sure sn sürer; uçlarda 0,04 sn'lik yumuşak geçiş.</summary>
        static float RkAtim(float t, float bas, float sure)
        {
            float u = t - bas;
            if (u <= 0f || u >= sure) return 0f;
            return Mathf.Clamp01(u / 0.04f) * Mathf.Clamp01((sure - u) / 0.04f);
        }
    }
}
