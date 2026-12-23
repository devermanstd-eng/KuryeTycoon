using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Bina Atölyesi modellerini OYUN ÇALIŞIRKEN kurar: depoda mesh ya da prefab dosyası yoktur, yalnızca tasarım JSON'ları
    /// (Resources/Atolye/Tasarimlar) ve parça kütüphanesi (Resources/Atolye/pastel_parcalar.json) vardır.
    ///  • Her tasarım ve her çevre parçası için bir "şablon" GameObject tutulur (kapalı bir kökün altında, sahnede görünmez).
    ///    City3D ve SokakDonatilari şablonları prefab gibi kullanır (ada bakıp havuza koyar, Instantiate eder): kopyalar aynı
    ///    mesh'leri paylaşır, yani her tasarım bir kez kurulur.
    ///  • Bina şablonları başta boştur (yalnız ad); mesh'ler ilk kullanılacağı an kurulur (<see cref="Hazirla"/>): şehirde
    ///    yer almayan tasarımın maliyeti olmaz. Çevre modelleri (ağaç, çalı, donatı) küçüktür, istenince hemen kurulur.
    ///  • Şablonun yapısı eski prefabla aynıdır: kök [LODGroup + AtolyePlani] → LOD0 (çocukları &lt;ad&gt;_Govde, _Duvar_*, _Cati,
    ///    _Ic [altında _Ampul, _Poset], _Kepenk) + LOD1; içi olmayan modelde LOD0 / LOD1 tek mesh. CatiKaldir, DukkanCanli ve
    ///    GeceIsiklari değişmeden çalışır.
    ///  • Süre ölçülür: <see cref="SureyiYaz"/> şehir kurulunca toplamı Console'a yazar.
    ///  • u72: bina mesh'lerinin hesabı (yerleşim, yüzeyler, kalem çizgileri) <see cref="ArkaPlandaHazirla"/> ile arka plan iş
    ///    parçacığında yapılır; ana iş parçacığında (<see cref="Hazirla"/>) yalnız Mesh ve GameObject kurulur. Eskiden bir model
    ///    30–80 ms ana iş parçacığını tutuyordu, şehir kurulurken oyun 10–15 FPS'e düşüyordu.
    /// </summary>
    public static class AtolyeUretici
    {
        // u74: 0,08 → 0,15. En yakın model (LOD0) binada 6–8 ayrı parça ve on binlerce üçgen; 0,08'de orta yakınlıkta ekrandaki
        // binaların çoğu LOD0'dı (28.11: 23 bin görünür LOD0 parçası, karede 950 bin çizim).
        const float LodGecis = 0.15f;
        const float UzakGecis = 0.025f;    // ağaç / çalı: bu ekran payının altında en uzak görünüm (LOD2)
        // u72: bina bu ekran payının altında basit modelle (AtolyeKurucu.UzakBinaVeri) çizilir. Tam şehirde ekran 75–90 milyon
        // üçgendi; uzaktaki binanın "hafif" modeli bile binlerce üçgen. Yükseltmek ayrıntıyı uzağa taşır, FPS düşer.
        public const float UzakBinaGecis = 0.05f;   // u74: 0,03 → 0,05 (Yüksek'te 5 bin bina hâlâ "hafif" modeldeydi, karede 450 bin çizim)
        // Şablondaki çocuk sırası (adlar "<ad>_<grup>"): CatiKaldir "_Cati" ve "_Ic" ile biten çocukları arar
        static readonly string[] GrupSirasi = { "Govde", "Duvar_On", "Duvar_Sag", "Duvar_Arka", "Duvar_Sol", "Cati", "Ic", "Ampul", "Poset", "Kepenk" };

        static Transform kok;
        static List<GameObject> binalar, agaclar, donatilar;
        static Dictionary<string, List<GameObject>> nehir;      // tür ("tekne", "ordek", "kugu", "sazlik" ...) → şablonlar
        static readonly Dictionary<GameObject, BinaTasarimi> bekleyen = new Dictionary<GameObject, BinaTasarimi>();
        // u102: tasarımın JSON metni (kır sürümü için yeniden okunur) ve kurulan kır sürümleri
        static readonly Dictionary<GameObject, string> kaynakMetin = new Dictionary<GameObject, string>();
        static readonly HashSet<GameObject> parselli = new HashSet<GameObject>();   // u124: arsası parsel düzeniyle döşenen şablonlar
        // u144: şablonun önbellek metni (tasarım JSON'u; kır sürümünde "#kir" eki): AtolyeOnbellek anahtarı buradan
        static readonly Dictionary<GameObject, (string metin, string ek)> onbellekMetni = new Dictionary<GameObject, (string, string)>();

        /// <summary>u124: şablonun arsası parsel düzeniyle döşeniyor mu (zemin bütün arsayı kaplar; City3D yokuşta arsanın altına temel koyar).</summary>
        public static bool Parselli(GameObject sablon) => sablon != null && parselli.Contains(sablon);
        static readonly Dictionary<GameObject, GameObject> kirSurumu = new Dictionary<GameObject, GameObject>();
        // u362 (C4-3): tasarımın blok sınırı (hücre: x 0…4, y 0 sokak tarafı) ve kat sayısı; şablon kurulsa da kalır (yeni şehir arsaya
        // yerleştirirken binanın ön yüzünü ve enini bunlardan bulur). Yalın sürüm: süsler ve arsa zemini atılmış şablon.
        static readonly Dictionary<GameObject, (RectInt hucre, int kat)> blokSiniri = new Dictionary<GameObject, (RectInt, int)>();
        static readonly Dictionary<GameObject, GameObject> yalinSurumu = new Dictionary<GameObject, GameObject>();
        // u364: elle tasarlanmış örnek binalar (Resources/Atolye/Tasarimlar/atolye_<ad>.json; sehir_paketi'nin üretilmiş tasarımları
        // değil): tasarım adı (TemizAd) → şablon. Yeni şehir arsa türüne göre önce bunları kullanır (City3D.YeniSehir.cs > ElEsleme).
        static readonly Dictionary<string, GameObject> elSablon = new Dictionary<string, GameObject>();
        // arka planda hesaplanan ham mesh verileri (yalnız ana iş parçacığı okur / yazar; görevin içi bu sözlüğe dokunmaz)
        static readonly Dictionary<GameObject, Task<AtolyeKurucu.HamBina>> hazirlik = new Dictionary<GameObject, Task<AtolyeKurucu.HamBina>>();
        /// <summary>Arka plan iş parçacığı kullanılabilir mi (WebGL'de yok).</summary>
        static bool IsParcacigiVar => Application.platform != RuntimePlatform.WebGLPlayer && SystemInfo.processorCount > 1;
        static double toplamMs, enUzunMs;   // u138: en uzun tek şablon (ana iş parçacığı)
        static int kurulan, ucgen;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi()
        {
            // Alan yeniden yüklenmese de (Enter Play Mode ayarı) eski oyunun yok edilmiş şablonları kullanılmasın
            kok = null; binalar = null; agaclar = null; donatilar = null; nehir = null;
            bekleyen.Clear();
            kaynakMetin.Clear();
            onbellekMetni.Clear();
            parselli.Clear();
            kirSurumu.Clear();
            blokSiniri.Clear(); yalinSurumu.Clear();   // u362
            elSablon.Clear();                          // u364
            hazirlik.Clear();     // süren görevler biter, sonuçları kullanılmaz
            toplamMs = 0; kurulan = 0; ucgen = 0;
            onMetinler = null; onTasarimlar = null; onSira = 0; onCevreIsler = null; onCevreGorev = null;   // u142
            isitmaDur = true; onbellekIsitma = null; isitilan = isitToplam = isitHesaplanan = 0;   // u146
        }

        /// <summary>Şablonları atar: tasarım ya da parça kütüphanesi değiştiyse sonraki istekte yeniden kurulur (editör).</summary>
        public static void Sifirla()
        {
            if (kok != null)
            {
                if (Application.isPlaying) Object.Destroy(kok.gameObject);
                else Object.DestroyImmediate(kok.gameObject);
            }
            OyunBasi();
        }

        static Transform Kok()
        {
            if (kok != null) return kok;
            var go = new GameObject("Atölye şablonları");
            go.SetActive(false);                       // çocuklar kendi başına açık ama sahnede görünmez; kopyaları açık doğar
            if (Application.isPlaying) Object.DontDestroyOnLoad(go);
            else go.hideFlags = HideFlags.HideAndDontSave;
            kok = go.transform;
            return kok;
        }

        static GameObject Sablon(string ad)
        {
            var go = new GameObject(ad);
            go.transform.SetParent(Kok(), false);
            return go;
        }

        // ---------------------------------------------------------------- binalar

        /// <summary>
        /// Bütün tasarımların şablonları (adları &lt;önek&gt;_atolye_&lt;ad&gt;). Mesh'leri henüz kurulmamış olabilir: kullanmadan önce
        /// <see cref="Hazirla"/>. Kütüphane ya da tasarım yoksa boş liste.
        /// </summary>
        public static List<GameObject> Binalar()
        {
            if (binalar != null && (binalar.Count == 0 || binalar[0] != null)) return binalar;
            binalar = new List<GameObject>();
            if (AtolyeKurucu.Kut == null) return binalar;
            var adlar = new HashSet<string>();
            // u142: ana menüde (OnIsitAdim) okunmaya başlanmış olabilir: okunmuşlar kullanılır, kalanı burada okunur
            var metinler = onMetinler ?? TasarimMetinleri();
            var okunmus = onTasarimlar;
            onMetinler = null; onTasarimlar = null; onSira = 0;
            for (int i = 0; i < metinler.Count; i++)
            {
                var (metin, kaynak) = metinler[i];
                var t = okunmus != null && i < okunmus.Count ? okunmus[i] : AtolyeKurucu.TasarimOku(metin);
                if (t == null) continue;
                if (t.bloklar.Count == 0 && t.susler.Count == 0) { Yok(t); continue; }
                string ad = AtolyeKurucu.ModelAdi(t);
                if (!adlar.Add(ad))
                {
                    Debug.LogWarning("Kurye Tycoon · atölye: aynı adlı iki tasarım (" + ad + "), ikincisi atlandı: " + kaynak);
                    Yok(t);
                    continue;
                }
                var go = Sablon(ad);
                bekleyen[go] = t;
                kaynakMetin[go] = metin;
                onbellekMetni[go] = (metin, "");
                if (ParselDuzeni.Duzen(t) != "yok") parselli.Add(go);
                BlokSiniriYaz(go, t);   // u362
                if (kaynak != null && kaynak.StartsWith("atolye_")) elSablon[AtolyeKurucu.TemizAd(t.ad)] = go;   // u364
                binalar.Add(go);
            }
            return binalar;
        }

        [System.Serializable] class TasarimPaketi { public string[] tasarimlar; }

        /// <summary>Bütün tasarımların JSON metinleri, ad sırasıyla. Bir dosyada tek tasarım ya da paket
        /// ({"tasarimlar": ["&lt;tasarım JSON'u&gt;", ...]}: Tools/Blender/sehir_tasarimlari.py).</summary>
        static List<(string metin, string kaynak)> TasarimMetinleri()
        {
            var dosyalar = Resources.LoadAll<TextAsset>(AtolyeKurucu.TasarimKaynak);
            System.Array.Sort(dosyalar, (p, q) => string.CompareOrdinal(p.name, q.name));
            var metinler = new List<(string metin, string kaynak)>();
            foreach (var d in dosyalar)
            {
                if (d.text.StartsWith("{\"tasarimlar\""))
                {
                    var paket = JsonUtility.FromJson<TasarimPaketi>(d.text);
                    if (paket?.tasarimlar != null) foreach (var m in paket.tasarimlar) metinler.Add((m, d.name));
                }
                else metinler.Add((d.text, d.name));
            }
            return metinler;
        }

        // ---------------------------------------------------------------- u142: ana menüde ön ısıtma
        // Şehir kurulurken (City3D.LoadPack) ~1,3 sn: bütün bina tasarımlarının okunması (~0,45 sn) ve çevre modellerinin
        // (ağaç, çalı, donatı, nehir öğesi) hesabı (~0,8 sn). Oyuncu ana menüdeyken tasarımlar karede birkaç ms okunur, çevre
        // modellerinin ham mesh hesabı arka plan iş parçacığında yapılır; şehir kurulunca yalnız kalan iş (Mesh, GameObject).
        // ---------------------------------------------------------------- u146: ilk açılışta menüde önbellek ısıtma
        // Önbellek boşken (ilk açılış, UreticiSurum değişince) bina şablonlarının ham mesh hesabı ana menüdeyken arka planda yapılır
        // ve diske yazılır (çekirdeklerin ikisi boş bırakılır). Oyun başlayınca durur; kalanları yükleme ekranı hesaplar.
        static Task onbellekIsitma;
        static volatile bool isitmaDur;
        static int isitilan, isitToplam;

        /// <summary>Menüde önbellek ısıtması sürüyor mu; sürüyorsa ilerleme (0–1).</summary>
        public static bool IsitmaSuruyor => onbellekIsitma != null && !onbellekIsitma.IsCompleted;
        public static float IsitmaIlerleme => isitToplam <= 0 ? 1f : isitilan / (float)isitToplam;
        /// <summary>Isıtmada gerçekten hesaplanan (önbellekte olmayan) şablon sayısı.</summary>
        public static int IsitmaHesaplanan => isitHesaplanan;
        static int isitHesaplanan;

        /// <summary>Oyun başlarken çağrılır: menüdeki önbellek ısıtması durur (yükleme kendi hesabını yapar).</summary>
        public static void OnbellekIsitmayiDurdur() { isitmaDur = true; }

        static void OnbellekIsitBaslat(List<(string metin, string kaynak)> metinler, List<BinaTasarimi> tasarimlar)
        {
            if (onbellekIsitma != null || !IsParcacigiVar || metinler == null || tasarimlar == null || !AtolyeOnbellek.Hazirla()) return;
            var isler = new List<(string metin, BinaTasarimi t)>();
            for (int i = 0; i < tasarimlar.Count && i < metinler.Count; i++)
            {
                var t = tasarimlar[i];
                if (t == null || (t.bloklar.Count == 0 && t.susler.Count == 0)) continue;
                isler.Add((metinler[i].metin, t));
            }
            isitmaDur = false; isitilan = 0; isitHesaplanan = 0; isitToplam = isler.Count;
            int cekirdek = Mathf.Max(1, SystemInfo.processorCount - 2);
            onbellekIsitma = Task.Run(() =>
            {
                var po = new ParallelOptions { MaxDegreeOfParallelism = cekirdek };
                Parallel.ForEach(isler, po, (is_, durum) =>
                {
                    if (isitmaDur) { durum.Stop(); return; }
                    try
                    {
                        string a = AtolyeOnbellek.Anahtar(is_.metin, "");
                        if (a != null && !AtolyeOnbellek.Var(a))
                        {
                            AtolyeOnbellek.Yaz(a, AtolyeKurucu.HamKur(is_.t, true));
                            System.Threading.Interlocked.Increment(ref isitHesaplanan);
                        }
                    }
                    catch (System.Exception) { }   // ısıtma isteğe bağlı: hata olursa şablon yüklemede hesaplanır
                    System.Threading.Interlocked.Increment(ref isitilan);
                });
            });
        }

        static List<(string metin, string kaynak)> onMetinler;
        static List<BinaTasarimi> onTasarimlar;
        static int onSira;
        static List<(string ad, bool lod, bool agac, string nehirTur, BinaTasarimi t)> onCevreIsler;
        static Task<AtolyeKurucu.HamBina[]> onCevreGorev;

        /// <summary>
        /// u142: ana menü açıkken her karede çağrılır: en çok ~butceMs iş yapar. Yapacak iş kalmadıysa true (bir daha çağırmaya gerek yok).
        /// </summary>
        public static bool OnIsitAdim(double butceMs)
        {
            if (AtolyeKurucu.Kut == null) return true;
            // u364: garaj stili ayarı arka plan hesabından ÖNCE okunur. Okunmadan (GercekciMalzeme.Acik false) ısıtılan şablonlar pastel
            // renk ve bütün süslerle hesaplanıp oyundakiyle aynı anahtarla önbelleğe yazılıyordu (anahtarda stil yok; şehir sonra onları okur).
            GercekciMalzeme.Yenile();
            var sw = System.Diagnostics.Stopwatch.StartNew();
            if (agaclar == null && onCevreGorev == null && IsParcacigiVar)
            {
                var isler = CevreIsleri(AtolyeKurucu.Kut);
                onCevreIsler = isler;
                onCevreGorev = Task.Run(() =>
                {
                    var h = new AtolyeKurucu.HamBina[isler.Count];
                    Parallel.For(0, isler.Count, i => { h[i] = AtolyeKurucu.HamKur(isler[i].t, isler[i].lod); });
                    return h;
                });
                return false;
            }
            if (binalar == null)
            {
                if (onMetinler == null)
                {
                    onMetinler = TasarimMetinleri();
                    onTasarimlar = new List<BinaTasarimi>(onMetinler.Count);
                    onSira = 0;
                    return false;
                }
                while (onSira < onMetinler.Count && sw.Elapsed.TotalMilliseconds < butceMs)
                    onTasarimlar.Add(AtolyeKurucu.TasarimOku(onMetinler[onSira++].metin));
                if (onSira < onMetinler.Count) return false;
                OnbellekIsitBaslat(onMetinler, onTasarimlar);   // u146
            }
            return onCevreGorev == null || onCevreGorev.IsCompleted;
        }

        /// <summary>
        /// u102: şablonun kır sürümü: arsa zemini süsleri ("arsa_" ile başlayan: çim, avlu, çakıl hücreleri) atılmış kopya.
        /// Şehrin açık pastel arsa çimi kırın koyu, mevsimle değişen zemininde yama gibi duruyordu; kır sürümünde çit, ağaç ve
        /// süsler kırın kendi zeminine oturur. Arsa süsü yoksa ya da atölye şablonu değilse şablonun kendisi döner.
        /// Kopya da ilk kullanımda kurulur (City3D yer tutucu kutuyla bekler); her tasarımın kır sürümü bir kez kurulur.
        /// </summary>
        public static GameObject KirSurumu(GameObject sablon)
        {
            if (sablon == null) return null;
            if (kirSurumu.TryGetValue(sablon, out var hazir)) return hazir != null ? hazir : sablon;
            GameObject sonuc = sablon;
            if (kaynakMetin.TryGetValue(sablon, out var metin) && AtolyeKurucu.Kut != null)
            {
                var t = AtolyeKurucu.TasarimOku(metin);
                if (t != null)
                {
                    int once = t.susler.Count;
                    bool parselVar = ParselDuzeni.Duzen(t) != "yok";     // u124: şehir sürümü otomatik parsel alıyor
                    t.susler.RemoveAll(su => !string.IsNullOrEmpty(su.ad) && su.ad.StartsWith("arsa_"));
                    t.parsel = "yok";
                    if ((t.susler.Count != once || parselVar) && (t.bloklar.Count > 0 || t.susler.Count > 0))
                    {
                        var go = Sablon(sablon.name + "_kir");
                        bekleyen[go] = t;
                        onbellekMetni[go] = (metin, "kir");
                        sonuc = go;
                    }
                    else Yok(t);
                }
            }
            kirSurumu[sablon] = sonuc;
            return sonuc;
        }

        static void BlokSiniriYaz(GameObject go, BinaTasarimi t)
        {
            if (go == null || t == null || t.bloklar == null || t.bloklar.Count == 0) return;
            int x0 = int.MaxValue, y0 = int.MaxValue, x1 = int.MinValue, y1 = int.MinValue, kat = 0;
            foreach (var b in t.bloklar)
            {
                x0 = Mathf.Min(x0, b.x); x1 = Mathf.Max(x1, b.x);
                y0 = Mathf.Min(y0, b.y); y1 = Mathf.Max(y1, b.y);
                kat = Mathf.Max(kat, b.k + 1);
            }
            blokSiniri[go] = (new RectInt(x0, y0, x1 - x0 + 1, y1 - y0 + 1), kat);
        }

        /// <summary>
        /// u362: tasarımın blok sınırı (hücre; x sol → sağ 0…<see cref="AtolyeKurucu.Izgara"/> − 1, y 0 sokak tarafı) ve kat sayısı.
        /// Şablon kurulduktan sonra da bilinir (<see cref="KatSayisi"/> yalnız kurulmamış şablonda). Bilinmiyorsa false.
        /// </summary>
        public static bool BlokSiniri(GameObject sablon, out RectInt hucre, out int kat)
        {
            hucre = default; kat = 0;
            if (sablon == null || !blokSiniri.TryGetValue(sablon, out var b)) return false;
            hucre = b.hucre; kat = b.kat;
            return true;
        }

        /// <summary>
        /// u364: elle tasarlanmış örnek binanın şablonu (dosya Resources/Atolye/Tasarimlar/atolye_&lt;ad&gt;.json, ad tasarımın "ad"
        /// alanı). Üretilmiş paket tasarımları (sehir_paketi.json) burada yok. Bulunamazsa null.
        /// </summary>
        public static GameObject ElTasarimi(string ad)
        {
            if (string.IsNullOrEmpty(ad)) return null;
            Binalar();
            return elSablon.TryGetValue(AtolyeKurucu.TemizAd(ad), out var go) && go != null ? go : null;
        }

        /// <summary>
        /// u362 (C4-3): şablonun yalın sürümü: arsa süsleri (çit, çalı, ağaç, bank, arsa_ parçaları) ve arsa zemini (parsel) atılır,
        /// bina kalır. Yeni şehirde binalar Atölye'nin 14 m arsasından dar arsalara oturur; süsler ve zemin komşu arsaya taşıyordu
        /// (C4_PLAN: binaların altında zemin yok, şimdilik dekor yok).
        /// u364: binanın kendi parçası olan süsler (<see cref="GercekciMalzeme.BinaSusu"/>: taş baca, çıkma tabela, akaryakıt kanopisi
        /// ve pompaları, drive-thru penceresi) kalır: garaj stilindeki tam şablonla aynı bina (u362'de hepsi siliniyordu: pub'ın
        /// çıkma tabelası, bacalar yoktu). Tente, tabela yazısı, pencere / kapı / oluk / korkuluk süs değil (blok ve üslup parçası),
        /// yalın sürümde de vardı. Önbellek anahtarı tasarım metni + "yalin2" (u362'nin "yalin" kayıtları bacasız: okunmasın).
        /// Tasarımın bloğu yoksa null; değişen bir şey yoksa şablonun kendisi.
        /// </summary>
        public static GameObject YalinSurumu(GameObject sablon)
        {
            if (sablon == null) return null;
            if (yalinSurumu.TryGetValue(sablon, out var hazir)) return hazir;
            GameObject sonuc = null;
            if (kaynakMetin.TryGetValue(sablon, out var metin) && AtolyeKurucu.Kut != null)
            {
                var t = AtolyeKurucu.TasarimOku(metin);
                if (t != null && t.bloklar.Count > 0)
                {
                    bool parselVar = ParselDuzeni.Duzen(t) != "yok";
                    int once = t.susler.Count;
                    t.susler.RemoveAll(su => !GercekciMalzeme.BinaSusu(su.ad));   // u364: binanın parçası kalır
                    if (t.susler.Count != once || parselVar)
                    {
                        t.parsel = "yok";
                        var go = Sablon(sablon.name + "_yalin");
                        bekleyen[go] = t;
                        onbellekMetni[go] = (metin, "yalin2");
                        BlokSiniriYaz(go, t);
                        sonuc = go;
                    }
                    else { Yok(t); sonuc = sablon; }
                }
                else if (t != null) Yok(t);
            }
            yalinSurumu[sablon] = sonuc;
            return sonuc;
        }

        /// <summary>Şablonun mesh'leri kurulmadıysa kurar (atölye şablonu değilse hiçbir şey yapmaz). City3D kullanmadan önce çağırır.</summary>
        public static void Hazirla(GameObject sablon)
        {
            if (sablon == null || bekleyen.Count == 0) return;
            if (!bekleyen.TryGetValue(sablon, out var t)) return;
            bekleyen.Remove(sablon);
            AtolyeKurucu.HamBina ham = null;
            var swTum = System.Diagnostics.Stopwatch.StartNew();   // u138: bekleme dahil (çağıran tanısı)
            if (hazirlik.TryGetValue(sablon, out var gorev))
            {
                hazirlik.Remove(sablon);
                // bitmediyse burada beklenir (City3D yalnız bitenleri ister); hata verdiyse aşağıda aynı iş ana iş parçacığında denenir
                try { ham = gorev.Result; }
                catch (System.Exception ex) { Debug.LogWarning("Kurye Tycoon · atölye: '" + sablon.name + "' arka planda kurulamadı, yeniden deneniyor: " + ex.GetBaseException().Message); }
            }
            // u144: arka plan hesabı yoksa da önce disk önbelleği
            if (ham == null && onbellekMetni.TryGetValue(sablon, out var om) && AtolyeOnbellek.Hazirla())
                ham = AtolyeOnbellek.Oku(AtolyeOnbellek.Anahtar(om.metin, om.ek));
            var sw = System.Diagnostics.Stopwatch.StartNew();
            bool bastan = ham == null;
            try
            {
                if (ham != null) DoldurHam(sablon, ham, true);
                else Doldur(sablon, t, true);
            }
            catch (System.Exception ex) { Debug.LogError("Kurye Tycoon · atölye: '" + sablon.name + "' kurulamadı: " + ex); }
            sw.Stop();
            toplamMs += sw.Elapsed.TotalMilliseconds;
            if (sw.Elapsed.TotalMilliseconds > enUzunMs) enUzunMs = sw.Elapsed.TotalMilliseconds;
            kurulan++;
            CagiraniSay(bastan, swTum.Elapsed.TotalMilliseconds);   // u138: çağıran, süre (SureyiYaz yazar)
            Yok(t);
        }

        static readonly Dictionary<string, (int n, int bastan, double ms)> cagiranlar = new Dictionary<string, (int, int, double)>();

        static void CagiraniSay(bool bastan, double ms)
        {
            if (cagiranlar.Count > 64) return;
            var st = new System.Diagnostics.StackTrace(2, false);
            var sb = new System.Text.StringBuilder();
            for (int i = 0; i < st.FrameCount && i < 4; i++)
            {
                var m = st.GetFrame(i)?.GetMethod();
                if (m == null) continue;
                if (sb.Length > 0) sb.Append(" ← ");
                sb.Append(m.Name);
            }
            string k = sb.ToString();
            cagiranlar.TryGetValue(k, out var c);
            cagiranlar[k] = (c.n + 1, c.bastan + (bastan ? 1 : 0), c.ms + ms);
        }

        /// <summary>Verilen tasarımdan hemen bir şablon kurar (ör. oyuncunun merkez ofisi: adı ve rengi oyuna göre). Kurulamazsa null.</summary>
        public static GameObject TasarimdanKur(BinaTasarimi t)
        {
            if (t == null || AtolyeKurucu.Kut == null) return null;
            var go = Sablon(AtolyeKurucu.ModelAdi(t));
            try { Doldur(go, t, true); }
            catch (System.Exception ex) { Debug.LogError("Kurye Tycoon · atölye: '" + go.name + "' kurulamadı: " + ex); Yok(go); return null; }
            return go;
        }

        /// <summary>
        /// Şablonun ham mesh verisini arka plan iş parçacığında hesaplamaya başlar (başlamışsa bir şey yapmaz). true: şablon
        /// <see cref="Hazirla"/> için hazır (hesap bitti, zaten kurulu ya da atölye şablonu değil); false: hesap sürüyor.
        /// </summary>
        public static bool ArkaPlandaHazirla(GameObject sablon)
        {
            if (sablon == null || !bekleyen.TryGetValue(sablon, out var t)) return true;
            if (hazirlik.TryGetValue(sablon, out var gorev)) return gorev.IsCompleted;
            if (!IsParcacigiVar || AtolyeKurucu.Kut == null) return true;   // Hazirla eski yoldan kurar
            // u144: önce disk önbelleği (AtolyeOnbellek); yoksa hesaplanır ve yazılır
            bool onbellek = onbellekMetni.TryGetValue(sablon, out var om) && AtolyeOnbellek.Hazirla();
            hazirlik[sablon] = Task.Run(() =>
            {
                string anahtar = onbellek ? AtolyeOnbellek.Anahtar(om.metin, om.ek) : null;
                var h = AtolyeOnbellek.Oku(anahtar);
                if (h != null) return h;
                h = AtolyeKurucu.HamKur(t, true);
                AtolyeOnbellek.Yaz(anahtar, h);
                return h;
            });
            return false;
        }

        /// <summary>
        /// u138: verilen şablonların ham mesh hesabını hepsi birden arka planda başlatır (kurulmamış olanlar). Hemen kurulması
        /// gereken şablonlar (dükkân binaları) için: <see cref="Hazirla"/> yalnız bitmiş sonucu bekler, hesaplar çekirdeklere dağılır.
        /// </summary>
        public static void OnceHazirla(IEnumerable<GameObject> sablonlar)
        {
            if (sablonlar == null || bekleyen.Count == 0) return;
            foreach (var s in sablonlar) if (s != null && bekleyen.ContainsKey(s)) ArkaPlandaHazirla(s);
        }

        /// <summary>u138: şehir kurulunca, kullanılmadan biten arka plan hesaplarını bırakır (bellek; gerekirse yeniden hesaplanır).</summary>
        public static void KullanilmayanHesaplariBirak()
        {
            var sil = new List<GameObject>();
            foreach (var kv in hazirlik) if (kv.Value.IsCompleted) sil.Add(kv.Key);
            foreach (var g in sil)
            {
                var gorev = hazirlik[g];
                if (gorev.Status == TaskStatus.RanToCompletion) gorev.Result?.YerelBirak();   // u145: yerel bellek
                hazirlik.Remove(g);
            }
        }

        /// <summary>Şablon <see cref="Hazirla"/> için hazır mı (yeni hesap başlatmaz).</summary>
        public static bool HazirMi(GameObject sablon)
        {
            if (sablon == null || !bekleyen.ContainsKey(sablon)) return true;
            return hazirlik.TryGetValue(sablon, out var gorev) ? gorev.IsCompleted : !IsParcacigiVar;
        }

        /// <summary>Arka planda hesabı başlamış, henüz bitmemiş şablon sayısı.</summary>
        public static int SurenHazirlik
        {
            get { int n = 0; foreach (var g in hazirlik.Values) if (!g.IsCompleted) n++; return n; }
        }

        /// <summary>Şablonun mesh'leri henüz kurulmadı mı (City3D arka planda kurar, o sırada yerinde kutu durur).</summary>
        public static bool Kurulmadi(GameObject sablon) => sablon != null && bekleyen.ContainsKey(sablon);

        /// <summary>Kurulmamış şablonun tasarımındaki kat sayısı (yer tutucu kutunun boyu için; bilinmiyorsa 2).</summary>
        public static int KatSayisi(GameObject sablon)
        {
            if (sablon == null || !bekleyen.TryGetValue(sablon, out var t) || t.bloklar == null || t.bloklar.Count == 0) return 2;
            int k = 0;
            foreach (var b in t.bloklar) k = Mathf.Max(k, b.k + 1);
            return k;
        }

        /// <summary>Şehir kurulunca: kaç model kuruldu, ne kadar sürdü (Console; hata raporunda da görünür).</summary>
        public static void SureyiYaz()
        {
            if (kurulan == 0) return;
            Debug.Log($"Kurye Tycoon · atölye: {kurulan} model oyun çalışırken kuruldu, toplam {toplamMs:0} ms " +
                      $"(model başına ortalama {toplamMs / kurulan:0.0} ms, en uzun {enUzunMs:0} ms; mesh kurulumu {AtolyeKurucu.MeshKurMs:0} ms; " +
                      $"{ucgen} üçgen; {bekleyen.Count} tasarım kullanılmadı)");
            if (cagiranlar.Count > 0)
            {
                var sb = new System.Text.StringBuilder("Kurye Tycoon · atölye: şablon kuran çağıranlar (adet, baştan kurulan, ms): ");
                foreach (var kv in cagiranlar) sb.Append(kv.Value.n).Append("× (").Append(kv.Value.bastan).Append(" baştan, ")
                    .Append(kv.Value.ms.ToString("0")).Append(" ms) ").Append(kv.Key).Append(" | ");
                Debug.Log(sb.ToString());
                cagiranlar.Clear();
            }
            toplamMs = 0; kurulan = 0; ucgen = 0; enUzunMs = 0; AtolyeKurucu.MeshKurMs = 0;
        }

        // ---------------------------------------------------------------- çevre modelleri (ağaç, çalı, donatı)

        /// <summary>Ağaç ve çalı şablonları (Agac_atolye_*, Cali_atolye_*): parça kütüphanesinde hedefi "agac" / "cali" olanlar.</summary>
        public static List<GameObject> Agaclar()
        {
            CevreKur();
            return agaclar;
        }

        /// <summary>Sokak donatısı şablonları (Donati_&lt;tür&gt;_atolye_&lt;n&gt;): hedefi "donati:&lt;tür&gt;" olan parçalar.</summary>
        public static List<GameObject> Donatilar()
        {
            CevreKur();
            return donatilar;
        }

        /// <summary>
        /// Nehir öğesi şablonları (Nehir_&lt;tür&gt;_atolye_&lt;ad&gt;): hedefi "nehir:&lt;tür&gt;" olan parçalar (tekne, ordek, yavru, kugu,
        /// sazlik, nilufer). Model ekseni: tekneler +x'e bakar, su hattı z = 0 (Unity mesh'inde −X ileri, Y yukarı).
        /// Tür yoksa boş liste.
        /// </summary>
        public static List<GameObject> Nehir(string tur)
        {
            CevreKur();
            return nehir != null && nehir.TryGetValue(tur, out var l) ? l : new List<GameObject>();
        }

        static void CevreKur()
        {
            if (agaclar != null && donatilar != null && (agaclar.Count == 0 || agaclar[0] != null) && (donatilar.Count == 0 || donatilar[0] != null)) return;
            agaclar = new List<GameObject>();
            donatilar = new List<GameObject>();
            nehir = new Dictionary<string, List<GameObject>>();
            var kt = AtolyeKurucu.Kut;
            if (kt == null) return;
            var sw = System.Diagnostics.Stopwatch.StartNew();
            int n = 0;
            // u72: önce bütün parçaların tasarımı (ana iş parçacığı), sonra mesh hesapları bütün çekirdeklerde paralel,
            // en son Mesh / GameObject kurulumu yine ana iş parçacığında. u142: ana menüde başlamışsa onun sonucu beklenir.
            List<(string ad, bool lod, bool agac, string nehirTur, BinaTasarimi t)> isler;
            AtolyeKurucu.HamBina[] hamlar = null;
            if (onCevreGorev != null && onCevreIsler != null)
            {
                isler = onCevreIsler;
                try { hamlar = onCevreGorev.Result; }
                catch (System.Exception ex) { Debug.LogWarning("Kurye Tycoon · atölye: çevre modellerinin ön hesabı olmadı, sırayla kuruluyor: " + ex.GetBaseException().Message); }
                onCevreIsler = null; onCevreGorev = null;
                if (hamlar == null) hamlar = new AtolyeKurucu.HamBina[isler.Count];
            }
            else
            {
                isler = CevreIsleri(kt);
                hamlar = new AtolyeKurucu.HamBina[isler.Count];
                if (IsParcacigiVar)
                {
                    try { Parallel.For(0, isler.Count, i => { hamlar[i] = AtolyeKurucu.HamKur(isler[i].t, isler[i].lod); }); }
                    catch (System.Exception ex) { Debug.LogWarning("Kurye Tycoon · atölye: çevre modelleri paralel kurulamadı, sırayla kuruluyor: " + ex.GetBaseException().Message); }
                }
            }
            for (int i = 0; i < isler.Count; i++)
            {
                var (ad, lod, agac, nehirTur, t) = isler[i];
                var go = Sablon(ad);
                try
                {
                    if (hamlar[i] != null) DoldurHam(go, hamlar[i], lod);
                    else Doldur(go, t, lod);
                }
                catch (System.Exception ex) { Debug.LogError("Kurye Tycoon · atölye: '" + ad + "' kurulamadı: " + ex); }
                Yok(t);
                if (nehirTur != null)
                {
                    if (!nehir.TryGetValue(nehirTur, out var nl)) nehir[nehirTur] = nl = new List<GameObject>();
                    nl.Add(go);
                }
                else (agac ? agaclar : donatilar).Add(go);
                n++;
            }
            sw.Stop();
            toplamMs += sw.Elapsed.TotalMilliseconds;
            kurulan += n;
        }

        /// <summary>Çevre parçalarının (ağaç, çalı, donatı, nehir öğesi) şablon adları ve tek parçalı tasarımları (ana iş parçacığı).</summary>
        static List<(string ad, bool lod, bool agac, string nehirTur, BinaTasarimi t)> CevreIsleri(AtolyeKurucu.Kutuphane kt)
        {
            var sayac = new Dictionary<string, int>();
            var isler = new List<(string ad, bool lod, bool agac, string nehirTur, BinaTasarimi t)>();
            foreach (var p in kt.parcalar)
            {
                if ((p.grup != "agac" && p.grup != "cevre") || string.IsNullOrEmpty(p.hedef)) continue;
                string ad;
                bool lod, agac = false;
                string nehirTur = null;
                if (p.hedef.StartsWith("nehir:")) { nehirTur = p.hedef.Substring(6); ad = "Nehir_" + nehirTur + "_atolye_" + p.ad; lod = false; }
                else if (p.hedef == "agac") { ad = "Agac_atolye_" + p.ad.Replace("agac_", ""); lod = true; agac = true; }
                else if (p.hedef == "cali") { ad = "Cali_atolye_" + p.ad.Replace("cali_", ""); lod = true; agac = true; }
                else
                {
                    string tur = p.hedef.StartsWith("donati:") ? p.hedef.Substring(7) : p.ad;
                    sayac.TryGetValue(tur, out int sira);
                    sayac[tur] = ++sira;
                    ad = "Donati_" + tur + "_atolye_" + sira;
                    lod = false;
                }
                var t = ScriptableObject.CreateInstance<BinaTasarimi>();
                t.hideFlags = HideFlags.HideAndDontSave;
                t.ad = p.ad;
                t.susler.Add(new BinaTasarimi.Sus { ad = p.ad, olcek = 1f, renk = 0 });
                isler.Add((ad, lod, agac, nehirTur, t));
            }
            return isler;
        }

        // ---------------------------------------------------------------- sahne (zemin + binalar)

        /// <summary>Tasarım adı → JSON metni (Resources/Atolye/Tasarimlar/atolye_&lt;ad&gt;). Bulunamazsa null.</summary>
        public static string TasarimJson(string ad)
        {
            if (string.IsNullOrEmpty(ad)) return null;
            var ta = Resources.Load<TextAsset>(AtolyeKurucu.TasarimKaynak + "/atolye_" + ad);
            return ta != null ? ta.text : null;
        }

        /// <summary>
        /// Sahneyi kurar: "Zemin" çocuğu (zemin + süsler, tek mesh) ve her bina için bir çocuk (şablonla aynı yapı; hücresine
        /// taşınmış, 90°'lik dönüşüyle). Atölye penceresi önizleme için çağırır; dosya üretmez. Kurulamazsa null.
        /// </summary>
        public static GameObject SahneKur(SahneTasarimi sh, Transform ust = null)
        {
            if (sh == null || AtolyeKurucu.Kut == null) return null;
            var kokGo = new GameObject("Sahne_" + AtolyeKurucu.TemizAd(sh.ad));
            if (ust != null) kokGo.transform.SetParent(ust, false);
            var zemin = AtolyeKurucu.ZeminKur(sh, out var adlar);
            if (zemin != null) Parca(kokGo.transform, "Zemin", zemin, AtolyeKurucu.Malzemeler(adlar));
            if (sh.binalar != null)
                foreach (var b in sh.binalar) BinaKur(sh, b, kokGo.transform);
            return kokGo;
        }

        /// <summary>Sahnedeki tek bir binayı kurup hücresine yerleştirir (tasarım bulunamazsa null).</summary>
        public static GameObject BinaKur(SahneTasarimi sh, SahneTasarimi.Bina b, Transform ust)
        {
            var t = AtolyeKurucu.TasarimOku(TasarimJson(b.tasarim));
            if (t == null) { Debug.LogWarning("Kurye Tycoon · sahne: tasarım bulunamadı: " + b.tasarim); return null; }
            var go = new GameObject(AtolyeKurucu.ModelAdi(t));
            go.transform.SetParent(ust, false);
            try { Doldur(go, t, true); }
            catch (System.Exception ex) { Debug.LogError("Kurye Tycoon · sahne: '" + b.tasarim + "' kurulamadı: " + ex); }
            Yok(t);
            Vector2 c = AtolyeKurucu.SahneMerkezi(sh.n, b.x, b.y);
            float z = sh.Kademe(b.x, b.y) * AtolyeKurucu.Kademe + AtolyeKurucu.KaldirimZ;
            go.transform.localPosition = AtolyePlani.Yerel(new Vector3(c.x, c.y, z));
            // model ekseninde saat yönünün tersine 90° = Unity'de Y çevresinde −90° (eksen çevirisi x'i ters çevirir)
            go.transform.localRotation = Quaternion.Euler(0f, -90f * (((b.don % 4) + 4) % 4), 0f);
            // önizleme: kapalı dükkânın kepengi inik
            var plan = go.GetComponent<AtolyePlani>();
            if (b.kapali && plan != null && plan.kepenk != null) plan.kepenk.gameObject.SetActive(true);
            return go;
        }

        // ---------------------------------------------------------------- şablonu doldurma

        /// <summary>
        /// (u75) Gölge modeli: binanın yakın ve hafif modelleri gölge düşürmez, gölgeyi en uzak modelin (blok kutuları, alçak çatı)
        /// tek alt mesh'li kopyası düşürür (yalnız gölge, ekrana çizilmez). Yakın bina 10–20 malzemeyle her gölge kademesinde
        /// 10–20 kez çiziliyordu; şimdi bir kez. Gölgenin biçimi aynı (kat, blok, çatı), ayrıntılar (pervaz, saçak) gölgede yok.
        /// City3D.AddPrefab: "Golge" çocuğu olan binada öteki parçaların gölgesi kapatılır.
        /// </summary>
        static MeshRenderer GolgeEkle(Transform kok, Mesh uzak, List<string> uzakAdlar)
        {
            if (uzak == null || uzakAdlar == null || uzakAdlar.Count == 0) return null;
            var gm = new Mesh { name = uzak.name + "_Golge" };
            if (uzak.vertexCount > 65000) gm.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            gm.SetVertices(uzak.vertices);
            gm.SetNormals(uzak.normals);
            var ucgen = new List<int>();
            for (int i = 0; i < uzak.subMeshCount; i++) ucgen.AddRange(uzak.GetTriangles(i));
            gm.SetTriangles(ucgen, 0);
            gm.RecalculateBounds();
            string ad = uzakAdlar.Find(a => a.StartsWith("Pastel_Duvar_")) ?? uzakAdlar[0];
            var mr = Parca(kok, "Golge", gm, AtolyeKurucu.Malzemeler(new List<string> { ad }));
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly;
            return mr;
        }

        static Renderer[] Ile(Renderer golge, Renderer r) => golge != null ? new[] { r, golge } : new[] { r };

        static MeshRenderer Parca(Transform ust, string ad, Mesh mesh, Material[] malzemeler)
        {
            var go = new GameObject(ad);
            go.transform.SetParent(ust, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterials = malzemeler;
            return mr;
        }

        static void Yok(Object o)
        {
            if (o == null) return;
            if (Application.isPlaying) Object.Destroy(o); else Object.DestroyImmediate(o);
        }

        /// <summary>LODGroup'un sınırlarını mesh sınırlarından verir (RecalculateBounds kapalı nesnede yanlış ölçebilir).</summary>
        static void Sinir(LODGroup g, Bounds b)
        {
            g.localReferencePoint = b.center;
            g.size = Mathf.Max(0.5f, Mathf.Max(b.size.x, Mathf.Max(b.size.y, b.size.z)));
        }

        static void Say(Mesh m)
        {
            if (m == null) return;
            for (int i = 0; i < m.subMeshCount; i++) ucgen += (int)(m.GetIndexCount(i) / 3);
        }

        /// <summary>
        /// Boş kökü tasarımın modeliyle doldurur. lod: uzak görünüm (LOD1) de kurulur; içi olan binalar parçalı kurulur
        /// (çatı kalkar, duvarlar iner, kepenk sarılır). Atölye penceresi de (oyun dışı) bunu çağırabilir.
        /// </summary>
        public static void Doldur(GameObject kokGo, BinaTasarimi t, bool lod)
        {
            DoldurHam(kokGo, AtolyeKurucu.HamKur(t, lod), lod);
        }

        /// <summary>Hazır ham veriden (<see cref="AtolyeKurucu.HamKur"/>) şablonun mesh'lerini ve LOD'larını kurar (ana iş parçacığı).</summary>
        // ---------------------------------------------------------------- u151: ertelenmiş yakın modeller
        // Yükleme ekranında şehir binalarının yakın modelleri (LOD0, LOD1, gruplu parçalar, tek parça) boş mesh olarak açılır (sınır
        // kutusu doğru); veri şablonun ilk gerçek kopyasından önce (MeshleriDoldur) ya da oyun sırasında karede birkaç ms'lik
        // dilimlerle (ErtelenenAdim) yazılır. Sanal binalar (City3D) yaklaşılana kadar yalnız uzak modeli (LOD2) kullanır.
        // Eskiden yüklemede bütün şablonların bütün mesh'leri kuruluyordu (~4 sn).

        /// <summary>u151: açıkken Hazirla'nın kurduğu yakın modeller ertelenir (City3D yükleme ekranında açar).</summary>
        public static bool MeshErtele;
        static readonly Dictionary<GameObject, List<(Mesh m, AtolyeKurucu.MeshVeri v)>> ertelenen = new Dictionary<GameObject, List<(Mesh, AtolyeKurucu.MeshVeri)>>();
        static readonly List<GameObject> ertelenenSira = new List<GameObject>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ErtelenenSifirla() { ertelenen.Clear(); ertelenenSira.Clear(); }

        /// <summary>Ertelenmiş yakın mesh'i olan şablon sayısı.</summary>
        public static int ErtelenenSayisi => ertelenen.Count;

        static Mesh MeshAl(GameObject kok, AtolyeKurucu.MeshVeri v, out List<string> adlar)
        {
            if (MeshErtele && AtolyeKurucu.YerelHazir(v))
            {
                var m = new Mesh { name = v.ad };
                m.bounds = v.sinir;
                adlar = new List<string>(v.malzemeAdlari);
                if (!ertelenen.TryGetValue(kok, out var l)) { ertelenen[kok] = l = new List<(Mesh, AtolyeKurucu.MeshVeri)>(); ertelenenSira.Add(kok); }
                l.Add((m, v));
                return m;
            }
            return AtolyeKurucu.MeshOlustur(v, out adlar);
        }

        /// <summary>u151: şablonun ertelenmiş yakın modellerini hemen yazar (kopyası kurulmadan önce çağrılır).</summary>
        public static void MeshleriDoldur(GameObject sablon)
        {
            if (HedefSehir.Doldur(sablon)) return;   // u401
            if (sablon == null || ertelenen.Count == 0 || !ertelenen.TryGetValue(sablon, out var l)) return;
            ertelenen.Remove(sablon);
            var sw = System.Diagnostics.Stopwatch.StartNew();
            foreach (var (m, v) in l) if (m != null) AtolyeKurucu.YerelYaz(m, v); else v.YerelBirak();
            AtolyeKurucu.MeshKurMs += sw.Elapsed.TotalMilliseconds;
        }

        /// <summary>u151: oyun sırasında ertelenmiş mesh'leri karede en çok butceMs yazar (yerel bellek de boşalır).</summary>
        public static void ErtelenenAdim(double butceMs)
        {
            if (ertelenen.Count == 0) { ertelenenSira.Clear(); return; }
            var sw = System.Diagnostics.Stopwatch.StartNew();
            while (ertelenenSira.Count > 0 && sw.Elapsed.TotalMilliseconds < butceMs)
            {
                var s = ertelenenSira[ertelenenSira.Count - 1];
                ertelenenSira.RemoveAt(ertelenenSira.Count - 1);
                if (s == null)
                {
                    // şablon silindi: yerel belleği bırak
                    var silinen = new List<GameObject>();
                    foreach (var kv in ertelenen) if (kv.Key == null) { foreach (var (_, v) in kv.Value) v.YerelBirak(); silinen.Add(kv.Key); }
                    foreach (var k in silinen) ertelenen.Remove(k);
                    continue;
                }
                MeshleriDoldur(s);
            }
        }

        static void DoldurHam(GameObject kokGo, AtolyeKurucu.HamBina h, bool lod)
        {
            string ad = kokGo.name;
            if (h.gruplu)
            {
                var kur = new AtolyeKurucu.Kurulum { plan = h.plan, tur = h.tur };
                foreach (var kv in h.grup)
                {
                    var m = MeshAl(kokGo, kv.Value, out var gAdlar);
                    if (m == null) continue;
                    kur.mesh[kv.Key] = m;
                    kur.malzeme[kv.Key] = gAdlar;
                }
                var gHafif = MeshAl(kokGo, h.hafif, out var gHafifAdlar);
                var gUzak = AtolyeKurucu.MeshOlustur(h.uzakBina, out var gUzakAdlar);
                GrupluDoldur(kokGo, kur, gHafif, gHafifAdlar, gUzak, gUzakAdlar);
                // u75: tek parça yakın model (kapalı): şehirde dükkân olmayan kopyada parçalı LOD0'ın yerine geçer (City3D.AddPrefab)
                var gTek = MeshAl(kokGo, h.tek, out var gTekAdlar);
                if (gTek != null)
                {
                    gTek.name = ad + "_Tek";
                    Parca(kokGo.transform, "LOD0Tek", gTek, AtolyeKurucu.Malzemeler(gTekAdlar)).gameObject.SetActive(false);
                }
                return;
            }
            List<string> adlar;
            var mesh = lod ? MeshAl(kokGo, h.tek, out adlar) : AtolyeKurucu.MeshOlustur(h.tek, out adlar);
            if (mesh == null) return;
            mesh.name = ad;
            Say(mesh);
            List<string> hafifAdlar = null;
            var hafif = lod ? MeshAl(kokGo, h.hafif, out hafifAdlar) : null;
            if (hafif != null)
            {
                hafif.name = ad + "_Hafif";
                var l0 = Parca(kokGo.transform, "LOD0", mesh, AtolyeKurucu.Malzemeler(adlar));
                var l1 = Parca(kokGo.transform, "LOD1", hafif, AtolyeKurucu.Malzemeler(hafifAdlar));
                var grup = kokGo.AddComponent<LODGroup>();
                // ağaç ve çalılarda üçüncü düzey (LOD2: gövde + bir iki küme, en çok ~40 üçgen): şehirde çok sayıda ağaç var
                var uzakMesh = AtolyeKurucu.MeshOlustur(h.uzak, out var uzakAdlar);
                List<string> uzakBinaAdlar = null;
                var uzakBina = uzakMesh == null ? AtolyeKurucu.MeshOlustur(h.uzakBina, out uzakBinaAdlar) : null;
                if (uzakMesh != null)
                {
                    uzakMesh.name = ad + "_Uzak";
                    var l2 = Parca(kokGo.transform, "LOD2", uzakMesh, AtolyeKurucu.Malzemeler(uzakAdlar));
                    grup.SetLODs(new[] { new LOD(LodGecis, new Renderer[] { l0 }), new LOD(UzakGecis, new Renderer[] { l1 }), new LOD(0.0005f, new Renderer[] { l2 }) });
                }
                else if (uzakBina != null)
                {
                    uzakBina.name = ad + "_UzakBina";
                    Say(uzakBina);
                    var l2 = Parca(kokGo.transform, "LOD2", uzakBina, AtolyeKurucu.Malzemeler(uzakBinaAdlar));
                    var gl = GolgeEkle(kokGo.transform, uzakBina, uzakBinaAdlar);
                    grup.SetLODs(new[] { new LOD(LodGecis, Ile(gl, l0)), new LOD(UzakBinaGecis, Ile(gl, l1)), new LOD(0.0005f, new Renderer[] { l2 }) });
                }
                else grup.SetLODs(new[] { new LOD(LodGecis, new Renderer[] { l0 }), new LOD(0.0005f, new Renderer[] { l1 }) });
                Sinir(grup, mesh.bounds);
            }
            else
            {
                kokGo.AddComponent<MeshFilter>().sharedMesh = mesh;
                kokGo.AddComponent<MeshRenderer>().sharedMaterials = AtolyeKurucu.Malzemeler(adlar);
            }
        }

        /// <summary>
        /// İçi olan bina: kök [LODGroup + AtolyePlani] → LOD0 (boş; çocukları &lt;ad&gt;_Govde, _Duvar_*, _Cati, _Ic [altında _Ampul,
        /// _Poset], _Kepenk) + LOD1 (tek mesh, içsiz). _Ic, _Kepenk ve _Poset kapalı durur: oyunda CatiKaldir ve DukkanCanli açar.
        /// </summary>
        static void GrupluDoldur(GameObject kokGo, AtolyeKurucu.Kurulum kur, Mesh hafif, List<string> hafifAdlar, Mesh uzak = null, List<string> uzakAdlar = null)
        {
            string ad = kokGo.name;
            var l0 = new GameObject("LOD0").transform;
            l0.SetParent(kokGo.transform, false);
            var plan = kokGo.AddComponent<AtolyePlani>();
            var tv = kur.tur;
            plan.tur = tv.ad; plan.turGrup = tv.grup; plan.etiket = tv.etiket;
            plan.siparis = tv.kepenk != 0;
            plan.calisan = tv.calisan;
            plan.hucre = AtolyeKurucu.Hucre;
            plan.kat = kur.plan != null && kur.plan.zeminKat > 0f ? kur.plan.zeminKat : AtolyeKurucu.KatBoyu;   // u358 (C1a): zemin kat tavanı
            plan.kok = l0;
            var cizilen = new List<Renderer>();
            var cocuk = new Dictionary<string, Transform>();
            foreach (string g in GrupSirasi)
            {
                if (!kur.mesh.TryGetValue(g, out var m) || m == null) continue;
                m.name = ad + "_" + g;
                Say(m);
                Transform ust = (g == "Ampul" || g == "Poset") && cocuk.ContainsKey("Ic") ? cocuk["Ic"] : l0;
                var mr = Parca(ust, ad + "_" + g, m, AtolyeKurucu.Malzemeler(kur.malzeme[g]));
                cocuk[g] = mr.transform;
                cizilen.Add(mr);
            }
            Transform Al(string g) => cocuk.TryGetValue(g, out var tr) ? tr : null;
            plan.cati = Al("Cati"); plan.ic = Al("Ic"); plan.kepenk = Al("Kepenk"); plan.poset = Al("Poset"); plan.ampul = Al("Ampul");
            plan.duvar = new Transform[4];
            for (int i = 0; i < 4; i++) plan.duvar[i] = Al(AtolyeKurucu.DuvarGrup[i]);
            if (plan.kepenk != null) plan.kepenk.localPosition = new Vector3(0f, AtolyeKurucu.KepenkKoku(kur.plan), 0f);   // u358: zemin kat ölçeğiyle

            // iç yerleşim: hücre ortaları, geçitler, mobilya
            var ip = kur.plan;
            int n = ip.hucreler.Count;
            plan.hucreOrta = new Vector2[n]; plan.hucreNo = new Vector2Int[n]; plan.gecit = new bool[n]; plan.mobilya = new string[n];
            float orta = (AtolyeKurucu.Izgara - 1) * 0.5f;
            for (int i = 0; i < n; i++)
            {
                var h = ip.hucreler[i];
                plan.hucreNo[i] = h;
                plan.hucreOrta[i] = new Vector2((h.x - orta) * plan.hucre, (h.y - orta) * plan.hucre);
                plan.gecit[i] = ip.gecit.Contains(h);
                plan.mobilya[i] = ip.mobilya.TryGetValue(h, out string mob) ? mob : "";
            }
            plan.kapiHucre = plan.HucreBul(ip.kapi);
            plan.kasaHucre = ip.kasaVar ? plan.HucreBul(ip.kasa) : -1;
            // u101: ek kapıların eşikleri (hücrenin ön yüzünün ortası) ve ana kapının eşik kotu
            plan.esikZ = ip.esikZ;
            plan.ekKapi = new Vector2[ip.ekKapilar.Count];
            for (int i = 0; i < plan.ekKapi.Length; i++)
                plan.ekKapi[i] = new Vector2((ip.ekKapilar[i].x - orta) * plan.hucre, (ip.ekKapilar[i].y - orta) * plan.hucre - plan.hucre * 0.5f);

            MeshRenderer l1 = null;
            if (hafif != null)
            {
                hafif.name = ad + "_Hafif";
                l1 = Parca(kokGo.transform, "LOD1", hafif, AtolyeKurucu.Malzemeler(hafifAdlar));
            }
            MeshRenderer l2 = null;
            if (uzak != null && l1 != null)
            {
                uzak.name = ad + "_UzakBina";
                Say(uzak);
                l2 = Parca(kokGo.transform, "LOD2", uzak, AtolyeKurucu.Malzemeler(uzakAdlar));
            }
            var lg = kokGo.AddComponent<LODGroup>();
            var gl = l2 != null ? GolgeEkle(kokGo.transform, uzak, uzakAdlar) : null;
            if (gl != null) cizilen.Add(gl);
            if (l2 != null) lg.SetLODs(new[] { new LOD(LodGecis, cizilen.ToArray()), new LOD(UzakBinaGecis, Ile(gl, l1)), new LOD(0.0005f, new Renderer[] { l2 }) });
            else if (l1 != null) lg.SetLODs(new[] { new LOD(LodGecis, cizilen.ToArray()), new LOD(0.0005f, new Renderer[] { l1 }) });
            else lg.SetLODs(new[] { new LOD(0.0005f, cizilen.ToArray()) });
            // sınırlar mesh'lerden (şablon kapalı bir kökün altında: Renderer.bounds güvenilmez)
            var b = new Bounds();
            bool ilk = true;
            foreach (var kv in cocuk)
            {
                if (kv.Key == "Kepenk" || !kur.mesh.TryGetValue(kv.Key, out var gm) || gm == null) continue;
                if (ilk) { b = gm.bounds; ilk = false; } else b.Encapsulate(gm.bounds);
            }
            Sinir(lg, b);
            // oyunda açılanlar kapalı durur (bileşenler takılmazsa bina sıradan görünür)
            if (plan.ic != null) plan.ic.gameObject.SetActive(false);
            if (plan.kepenk != null) plan.kepenk.gameObject.SetActive(false);
            if (plan.poset != null) plan.poset.gameObject.SetActive(false);
        }
    }
}
