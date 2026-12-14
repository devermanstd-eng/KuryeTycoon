using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Asılı bir nesnenin (çividen sarkan madalya, telde asılı çerçeve) sallanması: gerçek bir sönümlü sarkaç gibi her karede
    /// adım adım hesaplanır (hazır bir "sin × üstel sönüm" eğrisi değil). Durum: açı (derece; saat yönü artı) ve açısal hız.
    ///  • Geri çağıran kuvvet: −ω₀² · sin(açı); ω₀ = 2π · frekans. Frekans nesnenin boyundan gelir (madalya ~1 Hz: 25 cm'lik
    ///    sarkacın periyodu ~1 sn; çerçeve ~0,9 Hz).
    ///  • Sönüm: hıza bağlı (kurdelenin / telin iç sürtünmesi), hızın karesine bağlı (hava: büyük salınım çabuk küçülür) ve kuru
    ///    sürtünme (çiviye / panoya sürtünme: salınım sonsuza kadar küçülerek sürmez, bir noktada DURUR).
    ///  • Dışarıdan iki tür etki: dürtü (fare değdi, anahtar "tık" etti, ödül çiviye oturdu: hız bir anda değişir, açı sürekli
    ///    kalır: sıçrama olmaz) ve esinti (bir süre süren yumuşak kuvvet: sin² biçimli darbe). İkisi de gecikmeli verilebilir
    ///    (esinti duvar boyunca ilerler).
    /// Durunca (açı ve hız kuru sürtünmenin tutabileceği kadar küçük) tam 0'a oturur ve Adim false döner: çağıran stile bir
    /// şey yazmaz.
    /// </summary>
    public sealed class OdSarkac
    {
        /// <summary>Açı (derece) ve açısal hız (derece / sn).</summary>
        public float aci, hiz;
        /// <summary>Doğal frekans (Hz), sönüm oranı (ζ), hava sürtünmesi (1 / derece), kuru sürtünmenin tuttuğu açı (derece).</summary>
        public float frekans = 1f, sonum = 0.05f, hava = 0.008f, kuru = 0.02f;

        float durtu, durtuAn = -1f;                       // bekleyen dürtü (derece / sn) ve uygulanacağı an
        float esinti, esintiBas = -1f, esintiSure;        // süren kuvvet darbesi (derece / sn²)
        float sonDurtu = -99f;

        /// <summary>Hareketsiz ve bekleyen bir etki yok.</summary>
        public bool Duruyor => aci == 0f && hiz == 0f && durtuAn < 0f && esintiBas < 0f;

        /// <summary>En son dürtüden beri geçen süre (sn): üst üste dürtmeyi seyreltmek için.</summary>
        public float SonDurtudenBeri(float simdi) => simdi - sonDurtu;

        /// <summary>Hemen durdurur (odak görünümü açıldı, ekran yeniden kuruldu).</summary>
        public void Sifirla()
        {
            aci = hiz = 0f;
            durtuAn = esintiBas = -1f;
        }

        /// <summary>
        /// Dürtü: tepe açısı yaklaşık 'tepe' derece olacak kadar hız verir (işaretiyle), 'gecikme' sn sonra. Bekleyen bir dürtü
        /// varsa önce o uygulanır (kaybolmaz).
        /// </summary>
        public void Durt(float tepe, float simdi, float gecikme = 0f)
        {
            if (durtuAn >= 0f) hiz += durtu;
            durtu = tepe * 2f * Mathf.PI * frekans;
            durtuAn = simdi + Mathf.Max(0f, gecikme);
            sonDurtu = simdi;
        }

        /// <summary>
        /// Esinti: 'sure' sn süren yumuşak kuvvet darbesi. 'sapma': kuvvet sürekli olsaydı nesnenin duracağı açı (derece); kısa
        /// darbede nesne buna yakın bir açıya kadar gider, sonra sönerek sallanır.
        /// </summary>
        public void Esinti(float sapma, float sure, float simdi, float gecikme = 0f)
        {
            float w = 2f * Mathf.PI * frekans;
            esinti = sapma * w * w;
            esintiBas = simdi + Mathf.Max(0f, gecikme);
            esintiSure = Mathf.Max(0.05f, sure);
        }

        /// <summary>Bir kare ilerletir (dt sn; küçük alt adımlarla). Hareket ediyorsa ya da bekleyen etki varsa true.</summary>
        public bool Adim(float simdi, float dt)
        {
            if (durtuAn >= 0f && simdi >= durtuAn)
            {
                hiz += durtu;
                durtuAn = -1f;
            }
            if (esintiBas >= 0f && simdi >= esintiBas + esintiSure) esintiBas = -1f;
            bool esiyor = esintiBas >= 0f && simdi >= esintiBas;
            if (aci == 0f && hiz == 0f && !esiyor) return durtuAn >= 0f || esintiBas >= 0f;

            dt = Mathf.Clamp(dt, 0f, 0.1f);
            float w = 2f * Mathf.PI * frekans;
            float mu = kuru * w * w;                           // kuru sürtünmenin en büyük ivmesi
            int n = Mathf.Clamp(Mathf.CeilToInt(dt * w * 3f), 1, 24);   // adım başına faz ≤ ~0,33 rad: kararlı
            float h = dt / n;
            for (int i = 0; i < n; i++)
            {
                float t = simdi - dt + (i + 1) * h;
                float f = 0f;
                if (esintiBas >= 0f && t >= esintiBas && t < esintiBas + esintiSure)
                {
                    float s = Mathf.Sin(Mathf.PI * (t - esintiBas) / esintiSure);
                    f = esinti * s * s;
                }
                float ivme = -w * w * Mathf.Sin(aci * Mathf.Deg2Rad) * Mathf.Rad2Deg - 2f * sonum * w * hiz - hava * hiz * Mathf.Abs(hiz) + f;
                if (Mathf.Abs(hiz) < 1e-4f)
                {
                    // duruyor: kuru sürtünme tutabiliyorsa kıpırdamaz
                    if (Mathf.Abs(ivme) <= mu) { hiz = 0f; continue; }
                    ivme -= Mathf.Sign(ivme) * mu;
                    hiz += ivme * h;
                }
                else
                {
                    float once = hiz;
                    hiz += (ivme - Mathf.Sign(hiz) * mu) * h;
                    if (once * hiz < 0f && Mathf.Abs(ivme) <= mu) hiz = 0f;   // sürtünme yön değiştirtmez: dönüş noktasında tutar
                }
                aci += hiz * h;
            }
            aci = Mathf.Clamp(aci, -40f, 40f);
            // kalan salınımın genliği (açı ve hızdan) kuru sürtünmenin tuttuğu açının iki katından küçükse: durdu
            float hw = hiz / w;
            if (!esiyor && aci * aci + hw * hw <= 4f * kuru * kuru)
            {
                // durdu (kalan açı gözle görülmez): tam yerine oturur
                aci = hiz = 0f;
                return durtuAn >= 0f || esintiBas >= 0f;
            }
            return true;
        }
    }

    /// <summary>
    /// Ödül duvarındaki sallanmalar (UiAlbumCanli.cs'in parçası; "Odc"). Eskiden asılı ödüller hazır bir eğriyle (yavaş, ~30
    /// kare / sn, arada bir rastgele biri) sallanıyor, odak görünümündeki ödül hiç durmadan yavaşça salınıyordu: yapay duruyordu.
    /// Şimdi her asılı ödülün bir sarkacı var (OdSarkac) ve yalnız bir şey ona DOKUNUNCA hareket eder, sonra durulur:
    ///  • Fare üstüne gelince: geldiği yöne doğru itilir (soldan giren fare ödülü sağa iter). Madalya ~2°, çerçeve ~0,5°.
    ///  • Ödül odak görünümünden duvara dönünce (tıklayıp bakıldıktan sonra yerine asılınca) ve yeni kazanılan ödül çiviye
    ///    oturunca: geliş yönünde sallanır.
    ///  • Işık anahtarına basınca: duvardaki "tık" bütün asılı ödülleri çok hafif titretir (anahtara yakın olan önce).
    ///  • Ara sıra hava akımı (16–40 sn'de bir; ekran açılınca kapıdan gelen ilki): kapı tarafından (sağdan) gelir, duvar
    ///    boyunca ilerler; her ödül sırası gelince aynı yöne hafifçe itilir (madalyalar ~0,7°, çerçeveler çok az), sonra durur.
    /// Madalyanın periyodu ~1 sn (her biri biraz farklı: birlikte sallanıp "koro" olmazlar), çerçeveninki ~1,1 sn ve çabuk söner
    /// (duvara sürtünür). Plaket vidalı: sallanmaz; yalnız duvara ilk asıldığında kısa, sert bir titreme.
    /// Dönme merkezi çivi (askı noktası): ödülün katmanı gölgesiyle birlikte döner; gölge panoya çivinin dibinde değdiği için
    /// küçük açıda gölgenin hareketi de doğrudur. Hesap her karede (akıcı), stil yalnız açı değişince yazılır; duran ödül
    /// hiçbir şey yazmaz.
    /// Odak görünümünde de aynı sarkaç: ödül ortaya uçup durunca geliş yönünde sallanıp durulur; fare üstünde gezdirilince
    /// itilir; arada çok hafif bir esinti. Sürekli salınım ve aşağı-yukarı "yüzme" yok.
    /// </summary>
    public partial class GameUI
    {
        /// <summary>Türüne göre tepe açıları (derece): fare değince, yerine asılınca, çiviye ilk oturunca, anahtar tıkınca, esintide.</summary>
        const float OdcMadalyaDokun = 2.0f, OdcBelgeDokun = 0.5f;

        readonly OdSarkac odOdakSarkac = new OdSarkac();
        float odcEsintiSonraki, odOdakEsintiSonraki, odOdakFareAn = -99f;

        /// <summary>Kartın sarkacını türüne göre kurar (sira: kartın duvardaki sırası; frekansı biraz değiştirir).</summary>
        static OdSarkac OdcSarkacKur(string tur, int sira)
        {
            float k = Mathf.Repeat(Mathf.Sin((sira + 1) * 12.9898f) * 43758.5453f, 1f);   // 0–1, karta özgü
            var s = new OdSarkac();
            OdcSarkacAyarla(s, tur, k);
            return s;
        }

        static void OdcSarkacAyarla(OdSarkac s, string tur, float k)
        {
            if (tur == "madalya")
            {
                // kurdelenin ucunda ağır madalya: periyot 0,93–1,05 sn, yavaş söner
                s.frekans = 0.95f + 0.12f * k; s.sonum = 0.055f; s.hava = 0.010f; s.kuru = 0.018f;
            }
            else if (tur == "plaket")
            {
                // vidalı: yalnız kısa, sert titreme
                s.frekans = 6.5f; s.sonum = 0.30f; s.hava = 0f; s.kuru = 0.012f;
            }
            else
            {
                // telde asılı camlı çerçeve: periyot ~1,1 sn, duvara sürtündüğü için çabuk durur
                s.frekans = 0.86f + 0.10f * k; s.sonum = 0.13f; s.hava = 0.006f; s.kuru = 0.03f;
            }
        }

        /// <summary>Kart şu an duvarda sallanabilir mi (asılı, kazanılmış, odakta değil).</summary>
        bool OdcSallanir(OdKart o) =>
            o != null && o.asili != null && o.sarkac != null && o.yuva != null && o != odOdak && UstalikAlbumu.AcikMi(o.k.id);

        /// <summary>
        /// Asılı ödüle dokunuldu. guc: 1 = fare değdi. yon: +1 sağa itildi, −1 sola, 0 bilinmiyor (rastgele). Plaket vidalı:
        /// sallanmaz. Az önce dürtüldüyse (0,3 sn) yeniden dürtülmez (fare kenarda titreyince makineli tüfek gibi olmasın).
        /// </summary>
        void OdcDurt(OdKart o, float guc, float yon = 0f)
        {
            if (!OdcSallanir(o) || o.yuva.tur == "plaket" || o.anim != null) return;
            float simdi = Time.unscaledTime;
            if (o.sarkac.SonDurtudenBeri(simdi) < 0.3f) return;
            if (yon == 0f) yon = odRastgele.Next(2) == 0 ? -1f : 1f;
            float tepe = (o.yuva.tur == "madalya" ? OdcMadalyaDokun : OdcBelgeDokun) * guc * (0.85f + 0.3f * (float)odRastgele.NextDouble());
            // çivi yukarıda: alt uç sağa giderse katman saat yönünün tersine döner (eksi açı)
            o.sarkac.Durt(-yon * tepe, simdi);
        }

        /// <summary>Fare ödülün kutusuna girdi: girdiği kenara göre itiş yönü (soldan girdiyse sağa iter).</summary>
        void OdcFareDegdi(OdKart o, PointerEnterEvent ev)
        {
            if (o == null || o.kutu == null) return;
            float g = o.kutu.resolvedStyle.width;
            float yon = 0f;
            if (!float.IsNaN(g) && g > 4f)
            {
                float x = ev.localPosition.x / g;
                if (x < 0.3f) yon = 1f;
                else if (x > 0.7f) yon = -1f;
            }
            OdcDurt(o, 1f, yon);
        }

        /// <summary>Işık anahtarının "tık"ı: bütün asılı ödüller çok hafif titrer (anahtar solda: soldakiler önce).</summary>
        void OdcTikTitret()
        {
            float simdi = Time.unscaledTime;
            foreach (var o in odKartlar)
            {
                if (!OdcSallanir(o) || o.yuva.tur == "plaket" || o.anim != null) continue;
                float x = Mathf.Clamp01(o.yuva.x / Mathf.Max(1f, OdulDuvariYerlesim.W));
                float tepe = (o.yuva.tur == "madalya" ? 0.30f : 0.14f) * (0.7f + 0.6f * (float)odRastgele.NextDouble());
                o.sarkac.Durt(odRastgele.Next(2) == 0 ? tepe : -tepe, simdi, 0.02f + 0.10f * x);
            }
        }

        /// <summary>Hava akımı: sağdan (kapı tarafı) gelir, duvar boyunca ~1,3 sn'de ilerler; guc 0–1.</summary>
        void OdcEsintiBaslat(float simdi, float guc)
        {
            foreach (var o in odKartlar)
            {
                if (!OdcSallanir(o) || o.yuva.tur == "plaket" || o.anim != null) continue;
                float x = Mathf.Clamp01((o.yuva.x + o.yuva.g * 0.5f) / Mathf.Max(1f, OdulDuvariYerlesim.W));
                float r = (float)odRastgele.NextDouble();
                float sapma = (o.yuva.tur == "madalya" ? 0.45f : 0.12f) * guc * (0.75f + 0.5f * r);
                // sağdan esen hava alt ucu sola iter: saat yönü (artı)
                o.sarkac.Esinti(sapma, 0.7f + 0.5f * r, simdi, (1f - x) * 1.3f + 0.15f * r);
            }
        }

        /// <summary>
        /// OdcCanlandir'dan, HER KARE: ara sıra esinti, asılı ödüllerin sarkaçları, açı değiştiyse stile yazma. Asılma
        /// animasyonunda iniş bitene kadar dönmeyi animasyon yazar (OdAnimKare); çiviye oturunca sarkaç devralır.
        /// </summary>
        void OdcSarkacAdim(float simdi)
        {
            if (simdi >= odcEsintiSonraki && odKartlar.Count > 0)
            {
                odcEsintiSonraki = simdi + 16f + (float)odRastgele.NextDouble() * 24f;
                OdcEsintiBaslat(simdi, 0.55f + 0.45f * (float)odRastgele.NextDouble());
            }
            float dt = Time.unscaledDeltaTime;
            for (int n = 0; n < odKartlar.Count; n++)
            {
                var o = odKartlar[n];
                if (o.asili == null || o.sarkac == null) continue;
                if (o.anim != null && simdi - o.animBas < OdAnimDus) continue;   // iniyor: dönmeyi animasyon yazar
                if (o == odOdak || !UstalikAlbumu.AcikMi(o.k.id))
                {
                    // odakta (duvardaki kopya gizli) ya da kilitli: düz durur
                    if (o.aciYazilan != 0f || !o.sarkac.Duruyor)
                    {
                        o.sarkac.Sifirla();
                        o.aciYazilan = 0f;
                        o.asili.style.rotate = StyleKeyword.Null;
                    }
                    continue;
                }
                if (o.sarkac.Duruyor && o.aciYazilan == 0f) continue;
                o.sarkac.Adim(simdi, dt);
                float aci = o.sarkac.aci;
                if (Mathf.Abs(aci - o.aciYazilan) < 0.008f && !(aci == 0f && o.aciYazilan != 0f)) continue;
                o.aciYazilan = aci;
                if (aci == 0f) o.asili.style.rotate = StyleKeyword.Null;
                else o.asili.style.rotate = new Rotate(new Angle(aci, AngleUnit.Degree));
            }
        }

        /// <summary>
        /// Yeni kazanılan ödül çiviye oturdu (OdAnimKare, iniş bitti): geliş eğiminin yönünde sallanmaya başlar. İniş −7°'den
        /// 0'a döner: çiviye değdiği anda açı 0, hız artı yönde. "Biraz" sallanır: madalya ~5°, çerçeve ~2° tepe açısıyla
        /// başlar ve sönerek durulur; plaket yalnız kısa bir titreme.
        /// </summary>
        static void OdcCiviyeOturdu(OdKart o)
        {
            if (o == null || o.sarkac == null) return;
            float simdi = Time.unscaledTime;
            o.sarkac.Sifirla();
            o.aciYazilan = 0f;
            float tepe = o.yuva != null && o.yuva.tur == "madalya" ? 5.2f : o.yuva != null && o.yuva.tur == "plaket" ? 0.9f : 2.0f;
            o.sarkac.Durt(tepe, simdi);
        }

        /// <summary>Odak görünümü kapandı, ödül duvardaki yerine döndü: uçuş yönünde (yön: +1 sağa uçtu) hafifçe sallanır.</summary>
        void OdcYerineAsildi(OdKart o, float yon)
        {
            if (!OdcSallanir(o) || o.anim != null) return;
            float simdi = Time.unscaledTime;
            o.sarkac.Sifirla();
            if (yon == 0f) yon = odRastgele.Next(2) == 0 ? -1f : 1f;
            float tepe = o.yuva.tur == "madalya" ? 1.6f : o.yuva.tur == "plaket" ? 0.25f : 0.45f;
            o.sarkac.Durt(-yon * tepe, simdi, 0.02f);
        }

        // ------------------------------------------------------------------ odak görünümü

        /// <summary>
        /// OdOdakAc'tan: ortaya uçan ödülün sarkacı. Uçuş bitip ödül durunca (yön: uçuşun yatay yönü, −1…1) eylemsizlikle
        /// uçuş yönünde sallanır, sonra durulur.
        /// </summary>
        void OdOdakSarkacBaslat(OdKart o, float yon)
        {
            float simdi = Time.unscaledTime;
            string tur = o != null && o.yuva != null ? o.yuva.tur : "belge";   // dil:yok (ödül türü)
            OdcSarkacAyarla(odOdakSarkac, tur, 0.5f);
            odOdakSarkac.Sifirla();
            float tepe = tur == "madalya" ? 3.0f : tur == "plaket" ? 0.3f : 1.0f;
            odOdakSarkac.Durt(-Mathf.Clamp(yon, -1f, 1f) * tepe, simdi, OdOdakAcSure * 0.62f);
            odOdakEsintiSonraki = simdi + 6f + (float)odRastgele.NextDouble() * 5f;
        }

        /// <summary>OdOdakKare'den, her kare: sarkacın açısı (derece). Kapanırken yeni etki yok.</summary>
        float OdOdakSarkacAdim(float simdi)
        {
            var o = odOdak;
            if (o != null && !odOdakKapaniyor && simdi >= odOdakEsintiSonraki)
            {
                odOdakEsintiSonraki = simdi + 7f + (float)odRastgele.NextDouble() * 7f;
                string tur = o.yuva != null ? o.yuva.tur : "belge";   // dil:yok (ödül türü)
                if (tur != "plaket")
                    odOdakSarkac.Esinti((tur == "madalya" ? 0.34f : 0.10f) * (0.6f + 0.8f * (float)odRastgele.NextDouble()),
                                        0.8f + 0.4f * (float)odRastgele.NextDouble(), simdi);
            }
            odOdakSarkac.Adim(simdi, Time.unscaledDeltaTime);
            return odOdakSarkac.aci;
        }

        /// <summary>Odaktaki ödülün üstünde fare gezdi: gittiği yöne doğru iter (hızlı hareket daha çok; plaket kıpırdamaz).</summary>
        void OdOdakFareItti(PointerMoveEvent ev)
        {
            var o = odOdak;
            if (o == null || odOdakKapaniyor || o.yuva == null || o.yuva.tur == "plaket") return;
            float simdi = Time.unscaledTime;
            if (simdi - odOdakBas < OdOdakAcSure || simdi - odOdakFareAn < 0.10f) return;
            float dx = ev.deltaPosition.x;
            if (Mathf.Abs(dx) < 2.5f) return;
            odOdakFareAn = simdi;
            float guc = Mathf.Clamp(Mathf.Abs(dx) / 28f, 0.12f, 1f) * (o.yuva.tur == "madalya" ? 1.5f : 0.42f);
            if (Mathf.Abs(odOdakSarkac.aci) > 5f) return;   // zaten çok sallanıyor
            odOdakSarkac.Durt(-Mathf.Sign(dx) * guc, simdi);
        }
    }
}
