using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u105: boyalı manzara (referans: fırçayla boyanmış İngiliz kırı). Aç/kapa: Resources/Gorsel/Atmosfer.asset &gt; boyaliManzara.
    /// Açıkken:
    ///  • Kır zemini KuryeTycoon/BoyaliArazi ile çizilir (City3D.KirZeminiKur): tarla yönünde uzun fırça darbeleri.
    ///  • Kayan bulut gölgeleri: _KuryeBulut globalini her kare yazar (KuryeManzara.hlsl; Pastel, BoyaliYaprak, BoyaliArazi okur).
    ///    Rüzgârla kayar (oyun hızıyla), bulutlu havada koyulaşır.
    ///  • Uzak pus: URP doğrusal sisi kameranın baktığı noktaya göre ayarlanır (yakın net, ufka doğru mavi-gri pus); zoom
    ///    değişince sis de taşınır, yukarıdan bakınca harita sise gömülmez.
    ///  • Güneş biraz daha alçak (öğlen en çok 32°), ortam ışığı serin (Gorsel3D).
    ///  • Kırda 3D ot (Cim) yalnız çok yakında görünür; uzaktan zemin boyalı doku olarak okunur.
    /// Kapalıyken hiçbiri yapılmaz (eski görünüm). Yalnız görsel.
    /// </summary>
    public static class BoyaliManzara
    {
        static bool? acik;

        /// <summary>Ayar dosyasından (yoksa açık).</summary>
        public static bool Acik
        {
            get
            {
                if (acik == null)
                {
                    var a = AtmosferAyari.Yukle();
                    acik = a == null || a.boyaliManzara;
                }
                return acik.Value;
            }
        }

        /// <summary>Atmosfer dosyası yeniden okununca (editörde "Atmosferi Güncelle").</summary>
        public static void Yenile() => acik = null;

        static readonly int BulutId = Shader.PropertyToID("_KuryeBulut");
        static Vector2 kayma;

        /// <summary>Her kare (Gorsel3D.UpdateLighting): bulut gölgesi ve pus.</summary>
        public static void Guncelle(float gece, float kapali, Color ufuk)
        {
            if (!Acik)
            {
                Shader.SetGlobalVector(BulutId, Vector4.zero);
                return;
            }
            var a = AtmosferAyari.Yukle();
            float olcek = a != null ? a.bulutOlcek : 0.045f;
            float hiz = a != null ? a.bulutHiz : 0.35f;
            float guc = a != null ? a.bulutGolge : 0.38f;

            // Rüzgâr: güneybatıdan, oyun hızıyla (duraklatınca durur). Gerçek saniye değil: 32× hızda bulutlar uçmasın diye sınırlı.
            float oyunHizi = GameClock.I != null ? Mathf.Clamp(GameClock.I.SpeedMultiplier, 0f, 4f) : 1f;
            kayma += new Vector2(0.8f, 0.6f) * (hiz * Time.deltaTime * oyunHizi);
            if (kayma.sqrMagnitude > 1e8f) kayma = Vector2.zero;
            // Açık havada seyrek bulut gölgesi; bulutluda daha koyu ve sık; gece yok (güneş yok)
            float g = guc * Mathf.Lerp(1f, 1.5f, kapali) * (1f - gece);
            Shader.SetGlobalVector(BulutId, new Vector4(olcek, Mathf.Clamp01(g), kayma.x, kayma.y));

            Pus(gece, kapali, ufuk, a);
        }

        static void Pus(float gece, float kapali, Color ufuk, AtmosferAyari a)
        {
            var cam = Camera.main;
            if (cam == null) return;
            if (a != null && !a.pus) { RenderSettings.fog = false; return; }
            // Kameradan zemine (−Z yukarı; zemin z ≈ 0) bakış uzaklığı: pus bunun ötesinde başlar
            var r = cam.ViewportPointToRay(new Vector3(0.5f, 0.5f, 0f));
            float d = r.direction.z > 1e-4f ? -r.origin.z / r.direction.z : 30f;
            if (d <= 0f || float.IsNaN(d)) d = 30f;
            float bas = a != null ? a.pusBaslangic : 1.15f, son = a != null ? a.pusBitis : 3.4f;
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogStartDistance = d * bas;
            RenderSettings.fogEndDistance = d * son * Mathf.Lerp(1f, 0.75f, kapali);
            var pusRengi = a != null ? a.pusRengi : new Color(0.66f, 0.73f, 0.80f);
            var c = Color.Lerp(pusRengi, ufuk, 0.25f);
            c = Color.Lerp(c, new Color(0.62f, 0.64f, 0.66f), kapali * 0.6f);
            c *= Mathf.Lerp(1f, 0.18f, gece);
            c.a = 1f;
            RenderSettings.fogColor = c;
        }
    }
}
