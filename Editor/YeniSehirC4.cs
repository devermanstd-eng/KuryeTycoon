using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// C4-0 (C4_PLAN.md): CityMap sözleşme imzası. Yeni şehir CityMap'in oyun mantığına verdiği her şeyi aynen korumalı; bu menü
    /// harita tohumları 1–5 için şehri oyunun kurduğu gibi kurar (GameBootstrap.GenerateWorld: Random.InitState(tohum) →
    /// CityMap.Generate) ve çıktılarının özetini YeniSehirTest/sozlesme_imza.txt'e yazar (YeniSehirTest depoya girmez).
    /// İkinci menü şehri yeniden kurup kayıtlı imzayla karşılaştırır: hepsi aynıysa "OK", değilse ilk farkları yazar
    /// (kare kare farklar için yanına yazılan sozlesme_imza_ayrinti.txt kullanılır).
    /// Yan etkisiz: şehir geçici bir önizleme sahnesinde kurulur ve hemen kapatılır; UnityEngine.Random'un durumu geri konur;
    /// kayıt, sahne ya da varlık yazılmaz (yalnız iki metin dosyası). Play modunda çalışmaz.
    /// İmzaya girenler: her kare için RoadAt, RegionOf, ZoneOf, WaterAt, BridgeAt, GetDoor; dükkân yerleri (aday kareler) ve
    /// yerleştirilen dükkânlar (kare + kapı), müşteri kareleri (sırasıyla: Random.Range bu listelerin sırasına bakar), HQTile / HQDoor,
    /// DistrictNames, bölge başına UnlockLevel bilgisi (başlangıç seviyesi, açılış bedeli, kare sayısı).
    /// </summary>
    public static class YeniSehirC4
    {
        static readonly int[] Tohumlar = { 1, 2, 3, 4, 5 };
        static string Kok => Path.GetFullPath(Path.Combine(Application.dataPath, "KuryeTycoon"));
        static string Klasor => Path.Combine(Kok, "YeniSehirTest");
        static string ImzaYolu => Path.Combine(Klasor, "sozlesme_imza.txt");
        static string AyrintiYolu => Path.Combine(Klasor, "sozlesme_imza_ayrinti.txt");

        /// <summary>u362 (C4-3): yeni şehir görüntüsü (oyun.json yolları, arsalara Atölye binaları, YolOturt). Ayar, kayıt değil;
        /// oyuna girince geçerli. Kapalıyken oyun birebir eskisi gibi.</summary>
        [MenuItem("Kurye Tycoon/Yeni şehir/C4: yeni şehir görüntüsü (aç - kapat)")]
        static void YeniSehirDegistir()
        {
            bool ac = PlayerPrefs.GetInt(YeniSehir.Anahtar, 0) == 0;
            PlayerPrefs.SetInt(YeniSehir.Anahtar, ac ? 1 : 0);
            PlayerPrefs.Save();
            if (!ac && HedefSehir.AyarAcik) Debug.LogWarning("Hedef şehir görünümü açık olduğu için yeni şehir yine kurulur. Eski şehre dönmek için onu da kapat: Kurye Tycoon > Yeni şehir > Hedef şehir görünümü.");
            Debug.Log("Yeni şehir görüntüsü (C4-3): " + (ac ? "AÇIK" : "kapalı") + ". Oyuna girince geçerli" +
                      (EditorApplication.isPlaying ? " (oyundaysan şehri yeniden kurmak için Play'den çıkıp yeniden gir)." : "."));
        }

        [MenuItem("Kurye Tycoon/Yeni şehir/C4: yeni şehir görüntüsü (aç - kapat)", true)]
        static bool YeniSehirDegistirDogrula()
        {
            Menu.SetChecked("Kurye Tycoon/Yeni şehir/C4: yeni şehir görüntüsü (aç - kapat)", PlayerPrefs.GetInt(YeniSehir.Anahtar, 0) == 1);
            return true;
        }

        /// <summary>u401: hedef şehir görünümü (HedefSehir.cs; varsayılan açık, yeni şehri de açar). Kapanınca C4-3 ayarı geçerli.</summary>
        [MenuItem("Kurye Tycoon/Yeni şehir/Hedef şehir görünümü (aç - kapat)")]
        static void HedefSehirDegistir()
        {
            bool ac = !HedefSehir.AyarAcik;
            PlayerPrefs.SetInt(HedefSehir.Anahtar, ac ? 1 : 0);
            PlayerPrefs.Save();
            Debug.Log("Hedef şehir görünümü: " + (ac ? "AÇIK" : "kapalı") + ". Oyuna girince geçerli.");
        }

        [MenuItem("Kurye Tycoon/Yeni şehir/Hedef şehir görünümü (aç - kapat)", true)]
        static bool HedefSehirDegistirDogrula()
        {
            Menu.SetChecked("Kurye Tycoon/Yeni şehir/Hedef şehir görünümü (aç - kapat)", HedefSehir.AyarAcik);
            return true;
        }

        [MenuItem("Kurye Tycoon/Yeni şehir/C4: sözleşme imzası yaz")]
        static void ImzaYaz()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) { Debug.LogWarning("C4 imza: Play modundan çıkıp yeniden dene."); return; }
            if (!Cikar(out var ozet, out var ayrinti)) return;
            Directory.CreateDirectory(Klasor);
            File.WriteAllText(ImzaYolu, Metin(ozet), new UTF8Encoding(false));
            File.WriteAllText(AyrintiYolu, Metin(ayrinti), new UTF8Encoding(false));
            Debug.Log("C4 imza yazıldı: " + ImzaYolu + "\n" + string.Join("\n", ozet));
        }

        [MenuItem("Kurye Tycoon/Yeni şehir/C4: sözleşme imzasını karşılaştır")]
        static void ImzaKarsilastir()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) { Debug.LogWarning("C4 imza: Play modundan çıkıp yeniden dene."); return; }
            if (!File.Exists(ImzaYolu)) { Debug.LogWarning("C4 imza: kayıtlı imza yok (" + ImzaYolu + "). Önce \"C4: sözleşme imzası yaz\"."); return; }
            if (!Cikar(out var ozet, out var ayrinti)) return;
            var eski = Sozluk(File.ReadAllLines(ImzaYolu));
            var yeni = Sozluk(ozet);
            var farklar = new List<string>();
            foreach (var kv in eski)
            {
                if (!yeni.TryGetValue(kv.Key, out var y)) farklar.Add($"{kv.Key}: kayıtlı imzada var, şimdi yok");
                else if (y != kv.Value) farklar.Add($"{kv.Key}: kayıtlı «{Kisa(kv.Value)}» → şimdi «{Kisa(y)}»");
            }
            foreach (var kv in yeni)
                if (!eski.ContainsKey(kv.Key)) farklar.Add($"{kv.Key}: yeni satır «{Kisa(kv.Value)}»");
            if (farklar.Count == 0) { Debug.Log($"C4 imza: OK ({Tohumlar.Length} tohum, {eski.Count} satır aynı)."); return; }

            // Kare kare ilk farklar (ayrıntı dosyası varsa)
            var ilk = new List<string>();
            if (File.Exists(AyrintiYolu))
            {
                var ea = Sozluk(File.ReadAllLines(AyrintiYolu));
                var ya = Sozluk(ayrinti);
                foreach (var kv in ea)
                {
                    if (ilk.Count >= 20) break;
                    if (!ya.TryGetValue(kv.Key, out var y) || y == kv.Value) continue;
                    ilk.Add($"{kv.Key}: {IlkFark(kv.Value, y)}");
                }
            }
            var sb = new StringBuilder();
            sb.AppendLine($"C4 imza: FARK VAR ({farklar.Count} satır).");
            for (int i = 0; i < farklar.Count && i < 30; i++) sb.AppendLine("  " + farklar[i]);
            if (ilk.Count > 0)
            {
                sb.AppendLine("İlk ayrıntı farkları (satır: ilk farklı konum):");
                foreach (var s in ilk) sb.AppendLine("  " + s);
            }
            Debug.LogWarning(sb.ToString());
        }

        // ---------------------------------------------------------------- çıkarım

        /// <summary>Beş tohum için şehri kurar; özet satırları (anahtar = değer) ve ayrıntı satırları döner.</summary>
        static bool Cikar(out List<string> ozet, out List<string> ayrinti)
        {
            ozet = new List<string>();
            ayrinti = new List<string>();
            var eskiDurum = Random.state;
            Scene sahne = default;
            bool sahneAcik = false;
            try
            {
                EditorUtility.DisplayProgressBar("C4 sözleşme imzası", "Şehir kuruluyor…", 0f);
                sahne = EditorSceneManager.NewPreviewScene();
                sahneAcik = true;
                ozet.Add("# C4 sözleşme imzası (Editor/YeniSehirC4.cs). Biçim: anahtar = değer; özet = sayı / FNV-1a 64 karması.");
                ozet.Add($"surum = {Application.unityVersion}");
                ozet.Add($"organik = {CityMap.Organik}");
                ozet.Add($"plan = {SehirPlani.Kimlik}");
                ozet.Add($"boyut = {CityMap.Width}x{CityMap.Height}");
                ozet.Add($"dil = {Dil.Aktif}");
                string adlar = string.Join("|", CityMap.DistrictNames);
                ozet.Add($"DistrictNames = {CityMap.DistrictNames.Length} {Karma(adlar)} [{adlar}]");
                for (int i = 0; i < Tohumlar.Length; i++)
                {
                    EditorUtility.DisplayProgressBar("C4 sözleşme imzası", $"Tohum {Tohumlar[i]}", i / (float)Tohumlar.Length);
                    Tohum(Tohumlar[i], sahne, ozet, ayrinti);
                }
                return true;
            }
            catch (System.Exception e)
            {
                Debug.LogError("C4 imza: şehir kurulamadı: " + e);
                return false;
            }
            finally
            {
                Random.state = eskiDurum;
                if (sahneAcik) EditorSceneManager.ClosePreviewScene(sahne);
                EditorUtility.ClearProgressBar();
            }
        }

        static void Tohum(int tohum, Scene sahne, List<string> ozet, List<string> ayrinti)
        {
            GameObject go = null;
            try
            {
                go = new GameObject("C4 imza (geçici)");
                SceneManager.MoveGameObjectToScene(go, sahne);
                // Edit modunda AddComponent Awake'i çağırmaz: CityMap.I değişmez
                var cm = go.AddComponent<CityMap>();
                Random.InitState(tohum);          // GameBootstrap.GenerateWorld ile aynı
                cm.Generate();

                int w = CityMap.Width, h = CityMap.Height;
                string on = $"t{tohum}.";
                var butun = new StringBuilder();

                // Kare katmanları: her satır y, her harf x
                void Katman(string ad, System.Func<int, int, char> f, System.Func<char, bool> say)
                {
                    var sb = new StringBuilder(w * h + h);
                    int n = 0;
                    for (int y = 0; y < h; y++)
                    {
                        for (int x = 0; x < w; x++) { char c = f(x, y); sb.Append(c); if (say(c)) n++; }
                        sb.Append('\n');
                    }
                    string s = sb.ToString();
                    butun.Append(ad).Append(':').Append(s);
                    ozet.Add($"{on}{ad} = {n} {Karma(s)}");
                    var satirlar = s.Split('\n');
                    for (int y = 0; y < h; y++) ayrinti.Add($"{on}{ad}.y{y:D3} = {satirlar[y]}");
                }
                Katman("RoadAt", (x, y) => CityMap.RoadAt(x, y) ? '1' : '0', c => c == '1');
                Katman("RegionOf", (x, y) => (char)('0' + Mathf.Clamp(CityMap.RegionOf(x, y), 0, 9)), c => c != '1');
                Katman("ZoneOf", (x, y) => (char)('A' + (int)CityMap.ZoneOf(x, y)), c => c != (char)('A' + (int)Zone.Country));
                Katman("WaterAt", (x, y) => CityMap.WaterAt(x, y) ? '1' : '0', c => c == '1');
                Katman("BridgeAt", (x, y) => CityMap.BridgeAt(x, y) ? '1' : '0', c => c == '1');
                Katman("GetDoor", (x, y) =>
                {
                    var t = new Vector2Int(x, y);
                    var d = cm.GetDoor(t) - t;
                    if (d == Vector2Int.zero) return '.';
                    if (d == Vector2Int.left) return 'L';
                    if (d == Vector2Int.right) return 'R';
                    if (d == Vector2Int.down) return 'D';
                    if (d == Vector2Int.up) return 'U';
                    return '?';
                }, c => c != '.');

                // Müşteri ve dükkân kareleri (sıra önemli: rastgele seçim listedeki sıraya bakar)
                void Liste(string ad, List<Vector2Int> l)
                {
                    var sb = new StringBuilder();
                    if (l != null) foreach (var t in l) sb.Append(t.x).Append(',').Append(t.y).Append(';');
                    string s = sb.ToString();
                    butun.Append(ad).Append(':').Append(s).Append('\n');
                    ozet.Add($"{on}{ad} = {(l != null ? l.Count : -1)} {Karma(s)}");
                    ayrinti.Add($"{on}{ad} = {s}");
                }
                Liste("customerTiles", Alan<List<Vector2Int>>(cm, "customerTiles"));
                Liste("shopTiles", Alan<List<Vector2Int>>(cm, "shopTiles"));

                // Yerleştirilen dükkânlar: ad, kare, kapı, başlangıçta sözleşmeli mi
                {
                    var sb = new StringBuilder();
                    foreach (var s in cm.Shops)
                        sb.Append(s.def != null ? s.def.name : "?").Append('@').Append(s.tile.x).Append(',').Append(s.tile.y)
                          .Append('>').Append(s.door.x).Append(',').Append(s.door.y).Append(s.contracted ? "+" : "-").Append(';');
                    string d = sb.ToString();
                    butun.Append("Shops:").Append(d).Append('\n');
                    ozet.Add($"{on}Shops = {cm.Shops.Count} {Karma(d)}");
                    ayrinti.Add($"{on}Shops = {d}");
                }

                string hq = $"{cm.HQTile.x},{cm.HQTile.y}>{cm.HQDoor.x},{cm.HQDoor.y}";
                butun.Append("HQ:").Append(hq).Append('\n');
                ozet.Add($"{on}HQ = {hq}");

                // Bölgeler: başlangıç açılış seviyesi, açılış bedeli (UnlockCost), bölgedeki kare sayısı ve başlangıçta açık mı
                {
                    var sayi = new int[10];
                    for (int x = 0; x < w; x++)
                        for (int y = 0; y < h; y++) sayi[Mathf.Clamp(CityMap.RegionOf(x, y), 0, 9)]++;
                    var sb = new StringBuilder();
                    for (int b = 1; b <= cm.MaxLevel; b++)
                    {
                        long bedel = b < CityMap.UnlockCost.Length ? CityMap.UnlockCost[b] : -1;
                        sb.Append(b).Append(':').Append(sayi[b]).Append(" kare, bedel ").Append(bedel)
                          .Append(b <= cm.UnlockLevel ? ", açık" : ", kilitli").Append("; ");
                    }
                    string d = $"UnlockLevel {cm.UnlockLevel}, MaxLevel {cm.MaxLevel}; " + sb;
                    butun.Append("Unlock:").Append(d).Append('\n');
                    ozet.Add($"{on}Unlock = {d}");
                }

                ozet.Add($"t{tohum} = imza {Karma(butun.ToString())}");
            }
            finally
            {
                if (go != null) Object.DestroyImmediate(go);
            }
        }

        static T Alan<T>(object o, string ad) where T : class
        {
            var f = o.GetType().GetField(ad, BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public);
            if (f == null) { Debug.LogWarning("C4 imza: CityMap." + ad + " alanı yok (adı değişti mi?)."); return null; }
            return f.GetValue(o) as T;
        }

        // ---------------------------------------------------------------- yardımcılar

        /// <summary>FNV-1a 64 bit (UTF-16 kod birimleri üzerinden): sürümden ve platformdan bağımsız, kararlı.</summary>
        static string Karma(string s)
        {
            ulong h = 14695981039346656037UL;
            foreach (char c in s)
            {
                h ^= (byte)(c & 0xFF); h *= 1099511628211UL;
                h ^= (byte)(c >> 8); h *= 1099511628211UL;
            }
            return h.ToString("x16");
        }

        static string Metin(List<string> satirlar) => string.Join("\n", satirlar) + "\n";

        static Dictionary<string, string> Sozluk(IEnumerable<string> satirlar)
        {
            var d = new Dictionary<string, string>();
            foreach (var s in satirlar)
            {
                if (string.IsNullOrEmpty(s) || s.StartsWith("#")) continue;
                int i = s.IndexOf(" = ", System.StringComparison.Ordinal);
                if (i < 0) continue;
                d[s.Substring(0, i)] = s.Substring(i + 3);
            }
            return d;
        }

        static string Kisa(string s) => s.Length <= 90 ? s : s.Substring(0, 90) + "…";

        /// <summary>İki satırın ilk farklı konumu: kare katmanlarında x (satırın harf sırası), listelerde öğe sırası.</summary>
        static string IlkFark(string a, string b)
        {
            int n = Mathf.Min(a.Length, b.Length), i = 0;
            while (i < n && a[i] == b[i]) i++;
            if (a.IndexOf(';') >= 0 || b.IndexOf(';') >= 0)
            {
                int oge = 0;
                for (int k = 0; k < i; k++) if (a[k] == ';') oge++;
                return $"{oge}. öğe: kayıtlı «{Oge(a, oge)}» → şimdi «{Oge(b, oge)}»";
            }
            string ka = i < a.Length ? a[i].ToString() : "∅", kb = i < b.Length ? b[i].ToString() : "∅";
            return $"x = {i}: kayıtlı '{ka}' → şimdi '{kb}'";
        }

        static string Oge(string s, int i)
        {
            var p = s.Split(';');
            return i < p.Length ? p[i] : "∅";
        }
    }
}
