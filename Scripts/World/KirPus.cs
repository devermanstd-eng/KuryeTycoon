using UnityEngine;
using UnityEngine.Rendering;

namespace KuryeTycoon
{
    /// <summary>
    /// Kır pusu (u119): şehirden uzaklaştıkça koyulaşan, günün saatine uyan hava perspektifi. Uzak tarlalar, kenar tepeleri
    /// ve ağaçlar pusa gömülür, göz şehre odaklanır; kır zemininin ötesi (kamera arka planı) aynı renkte olduğu için kenar ya da
    /// boşluk görünmez.
    ///  • Gölgelendirici (Resources/Gorsel/KirPus.shader) tam ekran çizer; her pikselin dünyadaki yerini derinlikten bulur.
    ///    Pus kameraya değil şehre olan uzaklığa bağlı: şehrin içi hep net.
    ///  • u120: yalnız zeminin dış kenarını ve ötesini gizler. 3D'de şehir kenarından pusBas (30) karede başlar, pusTam (43)
    ///    karede tam örtü (zemin KirPay = 44 karede biter); şehre yakın kır tamamen açık. Düz haritada yalnız en kenar (37 → 43,5).
    ///  • Rengi her karede Gorsel3D verir: gündüz kır tonuna yakın, sınırlı parlaklıkta (pusZeminRenk, pusEnParlak), akşam
    ///    biraz sıcak, gece koyu lacivert; bulutta koyu griye kayar. Kamera arka plan rengi de bu renk.
    ///  • Ayarlar Resources/Gorsel/Atmosfer.asset'te (pus*). City3D kır zeminini kurunca açılır.
    /// </summary>
    public static class KirPus
    {
        static Material malzeme;
        static Mesh ucgen;
        static bool kuruldu;
        static Color renk = new Color(0.82f, 0.8f, 0.74f, 1f);
        static readonly int RenkId = Shader.PropertyToID("_Renk");
        static readonly int SehirId = Shader.PropertyToID("_Sehir");
        static readonly int PusId = Shader.PropertyToID("_Pus");

        /// <summary>Şu anki pus rengi (gece/gündüz).</summary>
        public static Color Renk => renk;

        /// <summary>City3D kır zeminini kurunca çağırır.</summary>
        public static void Kur()
        {
            if (malzeme == null)
            {
                var sh = Shader.Find("KuryeTycoon/KirPus");
                if (sh == null || !sh.isSupported) { Debug.LogWarning("Kır pusu: KuryeTycoon/KirPus gölgelendiricisi yok."); return; }
                malzeme = new Material(sh) { name = "KirPus", renderQueue = (int)RenderQueue.Transparent + 400 };
            }
            if (ucgen == null)
            {
                ucgen = new Mesh { name = "KirPus tam ekran" };
                ucgen.vertices = new[] { new Vector3(-1f, -1f, 0f), new Vector3(3f, -1f, 0f), new Vector3(-1f, 3f, 0f) };
                ucgen.triangles = new[] { 0, 1, 2 };
                ucgen.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f);   // hiçbir zaman ekran dışı sayılmasın
            }
            kuruldu = true;
        }

        static bool Acik
        {
            get
            {
                var a = AtmosferAyari.Yukle();
                return kuruldu && malzeme != null && (a == null || a.pusAcik) && City3D.I != null;
            }
        }

        /// <summary>Her kare (Gorsel3D.UpdateLighting): rengi saate ve havaya göre hesaplar.</summary>
        public static void Guncelle(Color gok, Color ufuk, float gece, float bulut)
        {
            var a = AtmosferAyari.Yukle();
            float gokPayi = a != null ? a.pusGokPayi : 0.1f;
            var acikRenk = a != null ? a.pusAcikRenk : new Color(1f, 0.92f, 0.74f);
            float aciklik = a != null ? a.pusAciklik : 0.15f;
            var zemin = a != null ? a.pusZeminRenk : new Color(0.39f, 0.44f, 0.36f);
            float zeminPayi = a != null ? a.pusZeminPayi : 0.75f;
            float enParlak = a != null ? a.pusEnParlak : 0.5f;
            float geceCarpan = a != null ? a.pusGece : 0.45f;
            float gri = a != null ? a.pusBulutGri : 0.4f;
            float gun = 1f - gece;

            var c = Color.Lerp(ufuk, gok, gokPayi);
            c = Color.Lerp(c, acikRenk, aciklik * gun);                  // gündüz çok hafif hava perspektifi
            c = Color.Lerp(c, zemin, zeminPayi * gun);                   // u120: gündüz kır tonuna yakın (süt beyazı örtü yok)
            float l = c.r * 0.3f + c.g * 0.59f + c.b * 0.11f;
            c = Color.Lerp(c, new Color(l, l, l) * 0.85f, gri * bulut);  // bulut / yağmur: koyu griye (aydınlatmaz)
            l = c.r * 0.3f + c.g * 0.59f + c.b * 0.11f;
            float sinir = Mathf.Lerp(enParlak, 1f, gece);                // gündüz parlaklık sınırı
            if (l > sinir && l > 1e-4f) c *= sinir / l;
            c *= Mathf.Lerp(1f, geceCarpan, gece);                       // gece: koyu lacivert
            c.a = 1f;
            renk = c;
        }

        /// <summary>Her kare (Gorsel3D.LateUpdate): pusu ana kameraya çizer, arka plan rengini eşitler.</summary>
        public static void Ciz(Camera cam)
        {
            if (cam == null || !Acik) return;
            var a = AtmosferAyari.Yukle();
            float acili = MapCamera.I != null ? MapCamera.I.Acili01 : 1f;
            float bas = Mathf.Lerp(a != null ? a.pusDuzBas : 37f, a != null ? a.pusBas : 30f, acili);
            float tam = Mathf.Lerp(a != null ? a.pusDuzTam : 43.5f, a != null ? a.pusTam : 43f, acili);
            float kose = a != null ? a.pusKose : 12f;
            float W = CityMap.Width, H = CityMap.Height;
            malzeme.SetColor(RenkId, renk);
            malzeme.SetVector(SehirId, new Vector4((W - 1f) * 0.5f, (H - 1f) * 0.5f, W * 0.5f, H * 0.5f));
            malzeme.SetVector(PusId, new Vector4(bas, Mathf.Max(bas + 0.5f, tam), Mathf.Clamp(kose, 0f, Mathf.Min(W, H) * 0.5f), 1f));
            cam.backgroundColor = renk;
            Graphics.DrawMesh(ucgen, Matrix4x4.identity, malzeme, 0, cam, 0, null, ShadowCastingMode.Off, false);
        }
    }
}
