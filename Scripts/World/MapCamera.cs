using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Harita kamerası. İki mod:
    ///  • Açılı görünüm (varsayılan): harita her zaman yukarıdan eğik görülür (kuzey yukarıda, sadece eğik),
    ///    binalar hep ayakta; yakınlaştıkça eğim biraz artar, kuryeler 3D karakter olur.
    ///  • Harita modu (M tuşu): eski düz, kuş bakışı 2D harita; yakınlaştıkça eğilir ve binalar yükselir.
    /// Fare tekerleği = yakınlaştır (imlecin olduğu yere), sağ/orta tuş veya sol tuşla sürükle = kaydır,
    /// ok tuşları / WASD = kaydır, + / − = yakınlaştır, 0 veya Home = tüm harita.
    /// </summary>
    public class MapCamera : MonoBehaviour
    {
        public static MapCamera I { get; private set; }

        [Header("Yakınlaştırma")]
        public float minOrthoSize = 0.9f;       // en yakın (dükkânların içi ve sokak detayı görünsün diye: 1,6 → 0,9)
        public float maxTilt = 50f;             // en yakında kameranın eğimi (derece)
        public float baseTilt = 38f;            // açılı görünümde en uzaktaki eğim (derece)
        public float fov = 30f;                 // perspektif kameranın dikey görüş açısı (dar: maket hissi, az bozulma)

        const string PerspKey = "KuryeTycoon.PerspektifKamera";
        /// <summary>Açılı görünümde perspektif kamera (uzak taraf küçülür, derinlik hissi). Kapalıysa ortografik.</summary>
        public static bool PerspectiveSetting
        {
            get { return PlayerPrefs.GetInt(PerspKey, 1) == 1; }
            set { PlayerPrefs.SetInt(PerspKey, value ? 1 : 0); PlayerPrefs.Save(); }
        }

        /// <summary>Şu an perspektif mi? Düz harita modunda (M) her zaman ortografik: plan gibi, ölçek her yerde aynı.</summary>
        bool UsePerspective => PerspectiveSetting && angled > 0.5f;
        public float tiltStart = 0.45f;         // bu yakınlıktan sonra eğilmeye başlar
        public float tiltFull = 0.8f;           // bu yakınlıkta tam eğik
        public float smooth = 10f;

        [Header("Döndürme")]
        float yaw, targetYaw;                   // kullanıcının seçtiği açı (derece); yakınlaşıp uzaklaşırken sabit kalır, kaydedilir
        public float Yaw => yaw;

        /// <summary>0 = tüm harita, 1 = en yakın.</summary>
        public float Zoom { get; private set; }
        float targetZoom;
        Vector2 focus;          // kameranın baktığı yer (harita karesi koordinatı)
        Vector2 targetFocus;
        bool initialized;

        // ---------- Harita modu (düz 2D) ----------
        const string FlatKey = "KuryeTycoon.HaritaModu";
        bool flatMode;
        float angled = 1f;      // 1 = açılı görünüm, 0 = düz harita modu (geçiş yumuşak)

        /// <summary>Düz 2D harita modu açık mı (M tuşu)?</summary>
        public bool FlatMode => flatMode;

        public void ToggleFlatMode()
        {
            flatMode = !flatMode;
            PlayerPrefs.SetInt(FlatKey, flatMode ? 1 : 0);
            PlayerPrefs.Save();
        }

        float FlatTilt01(float zoom) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(tiltStart, tiltFull, zoom));

        /// <summary>0 = düz kuş bakışı, 1 = binalar tam ayakta. Açılı görünümde hep 1.</summary>
        public float Tilt01 => Mathf.Lerp(FlatTilt01(Zoom), 1f, angled);

        float TiltDegrees(float zoom)
        {
            float t01 = FlatTilt01(zoom);
            float flat = maxTilt * t01;
            float ang = Mathf.Lerp(baseTilt, maxTilt, t01);
            return Mathf.Lerp(flat, ang, angled);
        }

        /// <summary>3D karakterler gösterilsin mi? Uzakta daireler daha okunaklı, yakınlaşınca karakter.</summary>
        public bool ShowModels => angled > 0.5f ? Zoom > tiltStart * 0.85f : FlatTilt01(Zoom) > 0.25f;

        Rect viewportRect = new Rect(0, 0, 1, 1);

        void Awake()
        {
            I = this;
            flatMode = PlayerPrefs.GetInt(FlatKey, 0) == 1;
            angled = flatMode ? 0f : 1f;
        }

        static Vector2 MapCenter => new Vector2((CityMap.Width - 1) / 2f, (CityMap.Height - 1) / 2f);

        // ---------- En uzak görünüm: haritayı ekrana tam sığdır ve ortala ----------
        float fitSize = 10f;
        Vector2 fitCenter;
        (float en, float egim, bool persp, Rect alan) fitKey;
        bool fitVar;

        /// <summary>En uzakta kameranın baktığı nokta (perspektifte haritanın ortası değil: yakın kenar büyük göründüğü için kayar).</summary>
        Vector2 FitCenter
        {
            get
            {
                var cam = Camera.main;
                if (cam != null) SolveFit(cam);
                return fitVar ? fitCenter : MapCenter;
            }
        }

        float FitSize(Camera cam)
        {
            SolveFit(cam);
            return fitSize;
        }

        /// <summary>
        /// Haritanın dört köşesini (ve arka köşelerde binaların tepesini) ekrana yansıtıp, hepsi kenarlara
        /// eşit boşlukla sığacak şekilde kamera uzaklığını ve odak noktasını bulur. Ekran oranı, eğim ya da
        /// kamera türü değişince yeniden hesaplanır.
        /// </summary>
        void SolveFit(Camera cam)
        {
            float tilt = TiltDegrees(0f);
            bool persp = UsePerspective;
            // karede birkaç kez sorulur: anahtar yazı değil, değerler (her çağrı çöp ayırmasın)
            var key = (Mathf.Round(cam.aspect * 1000f), Mathf.Round(tilt * 100f), persp, cam.rect);
            if (fitVar && key == fitKey) return;

            float w = CityMap.Width + 1f, h = CityMap.Height + 1f;
            float cosT = Mathf.Max(0.2f, Mathf.Cos(tilt * Mathf.Deg2Rad));
            float size = Mathf.Max(h * cosT / 2f, w / 2f / Mathf.Max(0.1f, cam.aspect));
            var c = MapCenter;
            var pts = new[]
            {
                new Vector3(-0.5f, -0.5f, 0f), new Vector3(CityMap.Width - 0.5f, -0.5f, 0f),
                new Vector3(-0.5f, CityMap.Height - 0.5f, 0f), new Vector3(CityMap.Width - 0.5f, CityMap.Height - 0.5f, 0f),
                new Vector3(-0.5f, CityMap.Height - 0.5f, -2f), new Vector3(CityMap.Width - 0.5f, CityMap.Height - 0.5f, -2f),
            };
            const float fill = 0.94f;   // ekranın %94'ü (kenarlarda az boşluk)
            for (int it = 0; it < 30; it++)
            {
                ApplyRaw(cam, size, c, tilt, 0f);
                float minX = 9f, maxX = -9f, minY = 9f, maxY = -9f;
                foreach (var p in pts)
                {
                    var v = cam.WorldToViewportPoint(p);
                    minX = Mathf.Min(minX, v.x); maxX = Mathf.Max(maxX, v.x);
                    minY = Mathf.Min(minY, v.y); maxY = Mathf.Max(maxY, v.y);
                }
                float scale = Mathf.Max((maxX - minX) / fill, (maxY - minY) / fill);
                float cx = (minX + maxX) / 2f - 0.5f, cy = (minY + maxY) / 2f - 0.5f;
                // Ekrandaki kaymayı zemindeki kaymaya çevir (dikeyde eğim yüzünden uzar)
                c.x += cx * 2f * size * cam.aspect * 0.8f;
                c.y += cy * 2f * size / cosT * 0.8f;
                size *= Mathf.Lerp(1f, scale, 0.8f);
                if (Mathf.Abs(scale - 1f) < 0.002f && Mathf.Abs(cx) < 0.002f && Mathf.Abs(cy) < 0.002f) break;
            }
            fitSize = Mathf.Max(minOrthoSize * 1.5f, size);
            fitCenter = c;
            fitKey = key; fitVar = true;
        }

        float SizeFor(Camera cam, float zoom)
        {
            float fit = FitSize(cam);
            return fit * Mathf.Pow(minOrthoSize / fit, zoom);
        }

        /// <summary>Arayüz kameranın haritaya düşen alanını söyler (sol panel ve üst bar hariç).</summary>
        public void SetViewport(Rect r) { viewportRect = r; }

        void LateUpdate()
        {
            var cam = Camera.main;
            if (cam == null || GameBootstrap.I == null) return;
            if (!GameBootstrap.I.Started)
            {
                cam.rect = new Rect(0, 0, 1, 1);
                return;
            }
            if (!initialized)
            {
                focus = targetFocus = MapCenter;
                yaw = targetYaw = 0f; // oyun hep düz (kuzey yukarı) başlar
                initialized = true;
            }

            cam.rect = viewportRect;
            // u119: en uzak yakınlık yine "bütün şehir sığar" (0). Zeminin ötesinde kamera arka planı (koyu kır tonu) görünür.
            if (targetZoom < 0f) targetZoom = 0f;
            float k = 1f - Mathf.Exp(-smooth * Time.unscaledDeltaTime);
            Zoom = Mathf.Lerp(Zoom, targetZoom, k);
            if (Mathf.Abs(Zoom - targetZoom) < 0.0005f) Zoom = targetZoom;
            targetFocus = ClampFocus(cam, targetFocus, targetZoom);
            focus = Vector2.Lerp(focus, targetFocus, k);
            yaw = Mathf.LerpAngle(yaw, targetYaw, k);
            angled = Mathf.MoveTowards(angled, flatMode ? 0f : 1f, Time.unscaledDeltaTime * 2.5f);
            focus = ZeminIcinde(cam, focus, Zoom);
            Apply(cam, Zoom, focus);
        }

        void Apply(Camera cam, float zoom, Vector2 f) => ApplyRaw(cam, SizeFor(cam, zoom), f, TiltDegrees(zoom), EffectiveYaw(zoom));

        void ApplyRaw(Camera cam, float size, Vector2 f, float tilt, float yawDeg)
        {
            // Perspektif: haritanın odak noktasında ortografikteki "size" kadar alan görünecek uzaklık
            float dist = 60f;
            if (UsePerspective)
            {
                cam.orthographic = false;
                cam.fieldOfView = fov;
                dist = size / Mathf.Tan(fov * 0.5f * Mathf.Deg2Rad);
                cam.nearClipPlane = Mathf.Max(0.05f, dist * 0.02f);
                // u65: büyük şehirde (144 × 134) eğik bakışta karşı kenar 200 kareden uzak olabilir
                cam.farClipPlane = dist + Mathf.Max(200f, (CityMap.Width + CityMap.Height) * 0.9f);
            }
            else
            {
                cam.orthographic = true;
                cam.orthographicSize = size;
                cam.nearClipPlane = 0.1f;
                cam.farClipPlane = 300f;
            }
            // Kamera +Z'ye bakar (harita XY düzleminde, binalar −Z yönünde yükselir).
            // Önce dikey eksen (Z) etrafında döner, sonra eğilir. Kuzey yukarıda: sadece eğik.
            var rot = Quaternion.Euler(0f, 0f, -yawDeg) * Quaternion.Euler(-tilt, 0f, 0f);
            cam.transform.rotation = rot;
            var ground = new Vector3(f.x, f.y, 0f);
            cam.transform.position = ground - rot * Vector3.forward * dist;
        }

        /// <summary>
        /// Uygulanan açı: 3D görünümde (eğik) seçilen açı tam uygulanır, yakınlaşıp uzaklaşırken dönmez.
        /// Binalar yere indikten sonra (düz 2D bölümde) açı yumuşakça sıfırlanır; en uzakta harita kuzey yukarıda.
        /// Seçilen açı unutulmaz: tekrar yakınlaşınca aynı yumuşaklıkla geri gelir.
        /// </summary>
        float EffectiveYaw(float zoom) => yaw;

        // ---------- u118: kamera sınırı (kır zemininin dışı görünmesin); u119: yalnız kaydırmayı sınırlar ----------
        // Kır zemini (City3D.KirZeminiKur) şehrin KirPay kare ötesine kadar. Kameranın zemindeki izi (görüş alanının dört
        // köşesinden z = 0 düzlemine ışın; eğik görünümde uzak kenar dahil) bu dikdörtgenin içinde kalmalı. İz odağa göre
        // kaydırmayla değişmez: önce izin genişliğine göre en uzak yakınlık, sonra odak bu dikdörtgende sınırlanır.
        const float ZeminPay = 3f;   // kenardaki tepeler ve yuvarlama için iç pay (kare)
        Rect ZeminRect => Rect.MinMaxRect(-City3D.KirPay - 0.5f + ZeminPay, -City3D.KirPay - 0.5f + ZeminPay,
                                          CityMap.Width - 0.5f + City3D.KirPay - ZeminPay, CityMap.Height - 0.5f + City3D.KirPay - ZeminPay);
        static readonly Vector2[] IzKose = { new Vector2(0f, 0f), new Vector2(1f, 0f), new Vector2(0f, 1f), new Vector2(1f, 1f), new Vector2(0.5f, 1f), new Vector2(0.5f, 0f) };
        (float en, Rect alan, bool persp, float egik, float yon, int w, int h) enAzKey;
        bool enAzVar;
        float enAzDeger;

        /// <summary>Odağa göre izin sınırları (min, max); ufuk görünüyorsa false.</summary>
        bool Iz(Camera cam, float zoom, out Vector2 min, out Vector2 max)
        {
            min = new Vector2(1e9f, 1e9f); max = -min;
            var f = new Vector2(CityMap.Width / 2f, CityMap.Height / 2f);
            Apply(cam, zoom, f);
            foreach (var v in IzKose)
            {
                var ray = cam.ViewportPointToRay(new Vector3(v.x, v.y, 0f));
                if (ray.direction.z <= 1e-4f) return false;   // ufuk: zemine hiç değmez
                float t = -ray.origin.z / ray.direction.z;
                var p = ray.origin + ray.direction * t;
                var o = new Vector2(p.x - f.x, p.y - f.y);
                min = Vector2.Min(min, o); max = Vector2.Max(max, o);
            }
            return true;
        }

        bool Sigar(Camera cam, float zoom)
        {
            if (!Iz(cam, zoom, out var mn, out var mx)) return false;
            var r = ZeminRect;
            return mx.x - mn.x <= r.width && mx.y - mn.y <= r.height;
        }

        /// <summary>İzin zemine sığdığı en uzak yakınlık (0 = sığdır görünümü). Ekran oranı, eğim, açı değişince yeniden.</summary>
        float EnAzZoom(Camera cam)
        {
            var key = (Mathf.Round(cam.aspect * 1000f), cam.rect, UsePerspective, Mathf.Round(angled * 100f), Mathf.Round(yaw), CityMap.Width, CityMap.Height);
            if (enAzVar && key == enAzKey) return enAzDeger;
            float sonuc = 0f;
            if (!Sigar(cam, 0f))
            {
                float lo = 0f, hi = tiltStart * 0.98f;
                if (!Sigar(cam, hi)) sonuc = hi;
                else
                {
                    for (int i = 0; i < 18; i++) { float m = (lo + hi) * 0.5f; if (Sigar(cam, m)) hi = m; else lo = m; }
                    sonuc = hi;
                }
            }
            Apply(cam, Zoom, focus);
            enAzKey = key; enAzVar = true;
            enAzDeger = sonuc;
            return sonuc;
        }

        /// <summary>
        /// Odağı sınırlar. Zemine sığan yakınlıkta (u118) iz kır zemininin içinde kalır. u119: daha uzakta iz zemine sığmaz;
        /// izin verilen aralık o yakınlıktaki aralıktan "bütün şehir" odağına (FitCenter) doğru yumuşakça daralır: en uzakta
        /// şehir ortada ve tam görünür, zeminin ötesinde koyu kır tonu arka plan. Aralık yakınlıkla sürekli değişir (sıçrama yok).
        /// </summary>
        Vector2 ZeminIcinde(Camera cam, Vector2 f, float zoom)
        {
            if (!Iz(cam, zoom, out var mn, out var mx)) { Apply(cam, Zoom, focus); return f; }
            float enAz = EnAzZoom(cam);
            var fc = FitCenter;
            Apply(cam, Zoom, focus);
            var r = ZeminRect;
            float x0 = r.xMin - mn.x, x1 = r.xMax - mx.x, y0 = r.yMin - mn.y, y1 = r.yMax - mx.y;
            float t = enAz > 1e-4f && zoom < enAz ? Mathf.SmoothStep(0f, 1f, zoom / enAz) : 1f;
            f.x = Mathf.Clamp(f.x, Mathf.Lerp(fc.x, Mathf.Min(x0, x1), t), Mathf.Lerp(fc.x, Mathf.Max(x0, x1), t));
            f.y = Mathf.Clamp(f.y, Mathf.Lerp(fc.y, Mathf.Min(y0, y1), t), Mathf.Lerp(fc.y, Mathf.Max(y0, y1), t));
            return f;
        }

        Vector2 ClampFocus(Camera cam, Vector2 f, float zoom) => ZeminIcinde(cam, ClampFocusEski(cam, f, zoom), zoom);

        Vector2 ClampFocusEski(Camera cam, Vector2 f, float zoom)
        {
            if (zoom < 0.02f) return FitCenter;
            if (angled > 0.01f || zoom > tiltStart || Mathf.Abs(Mathf.DeltaAngle(EffectiveYaw(zoom), 0f)) > 1f)
            {
                // Dönük/eğik görünümde harita sınırları içinde serbest
                return new Vector2(Mathf.Clamp(f.x, 0f, CityMap.Width - 1), Mathf.Clamp(f.y, 0f, CityMap.Height - 1));
            }
            float size = SizeFor(cam, zoom);
            float halfH = size, halfW = size * cam.aspect;
            float mapHalfW = (CityMap.Width + 1f) / 2f, mapHalfH = (CityMap.Height + 1f) / 2f;
            var c = MapCenter;
            float maxDx = Mathf.Max(0f, mapHalfW - halfW + 1f);
            float maxDy = Mathf.Max(0f, mapHalfH - halfH + 1f);
            return new Vector2(Mathf.Clamp(f.x, c.x - maxDx, c.x + maxDx), Mathf.Clamp(f.y, c.y - maxDy, c.y + maxDy));
        }

        /// <summary>Ekran noktasının (piksel) zemindeki (z = 0) karşılığı.</summary>
        public bool GroundPoint(Camera cam, Vector2 screenPx, out Vector2 world)
        {
            world = Vector2.zero;
            var ray = cam.ScreenPointToRay(new Vector3(screenPx.x, screenPx.y, 0f));
            if (Mathf.Abs(ray.direction.z) < 1e-5f) return false;
            float t = -ray.origin.z / ray.direction.z;
            var p = ray.origin + ray.direction * t;
            // Arazi tepeliyse ışını zemin yüksekliğine birkaç adımda yaklaştır (tepedeki kuryeye tıklama doğru yere düşsün)
            if (CityMap.Organik)
                for (int i = 0; i < 4; i++)
                {
                    float z = Arazi.Z(p.x, p.y);
                    t = (z - ray.origin.z) / ray.direction.z;
                    p = ray.origin + ray.direction * t;
                }
            world = new Vector2(p.x, p.y);
            return true;
        }

        /// <summary>Fare tekerleği: imlecin altındaki nokta yerinde kalacak şekilde yakınlaştırır.</summary>
        public void ZoomAt(float steps, Vector2 screenPx)
        {
            var cam = Camera.main;
            if (cam == null) return;
            float newZoom = Mathf.Clamp01(targetZoom + steps * 0.08f);
            if (Mathf.Approximately(newZoom, targetZoom)) return;
            if (GroundPoint(cam, screenPx, out var before))
            {
                // Hedef durumda aynı ekran noktasının nereye düştüğünü hesapla ve farkı kaydır
                Apply(cam, newZoom, targetFocus);
                if (GroundPoint(cam, screenPx, out var after)) targetFocus += before - after;
                Apply(cam, Zoom, focus);
            }
            // Yakınlaşırken açı hiç değişmez (sadece Q/E ve sağ tuşla döner).
            // Uzaklaşırken binalar yere inip harita düz 2D'ye geçince yumuşakça kuzey yukarı haline döner.
            if (newZoom < targetZoom && newZoom < tiltStart) Straighten();
            targetZoom = newZoom;
            if (targetZoom <= 0.001f) targetFocus = FitCenter;
        }

        public void ZoomStep(float steps)
        {
            var cam = Camera.main;
            if (cam == null) return;
            var r = cam.pixelRect;
            ZoomAt(steps, r.center);
        }

        /// <summary>Ekranda sürükleme (piksel): harita parmakla tutulmuş gibi kayar.</summary>
        public void DragPixels(Vector2 fromPx, Vector2 toPx)
        {
            var cam = Camera.main;
            if (cam == null) return;
            if (GroundPoint(cam, fromPx, out var a) && GroundPoint(cam, toPx, out var b))
            {
                targetFocus += a - b;
                focus += a - b; // sürüklerken gecikmesiz
            }
        }

        /// <summary>Klavyeyle kaydırma (ekranın yüzdesi kadar).</summary>
        public void Pan(Vector2 dir)
        {
            var cam = Camera.main;
            if (cam == null) return;
            float size = SizeFor(cam, targetZoom);
            // Ekrana göre: "yukarı" kameranın baktığı yön (döndürülmüşse ona göre)
            float a = -EffectiveYaw(Zoom) * Mathf.Deg2Rad;
            var d = new Vector2(dir.x * Mathf.Cos(a) - dir.y * Mathf.Sin(a), dir.x * Mathf.Sin(a) + dir.y * Mathf.Cos(a));
            targetFocus += d * size * 0.25f;
        }

        /// <summary>Kamerayı dikey eksen etrafında döndür (derece). Sadece yakın/eğik görünümde etkili.</summary>
        public void Rotate(float degrees)
        {
            targetYaw += degrees;
            SaveYaw();
        }

        /// <summary>Kuzeyi yukarı getir (döndürmeyi sıfırla).</summary>
        public void ResetRotation()
        {
            targetYaw = Mathf.Round(targetYaw / 360f) * 360f;
            SaveYaw();
        }

        void SaveYaw() { }

        /// <summary>Açıyı en yakın "kuzey yukarı" haline getirir (yumuşak, en kısa yönden döner).</summary>
        void Straighten()
        {
            targetYaw = Mathf.Round(targetYaw / 360f) * 360f;
        }

        /// <summary>Sağ tuşla sürükleme: yatay hareket döndürür.</summary>
        public void RotateDrag(float pixels)
        {
            targetYaw += pixels * 0.3f;
            yaw = targetYaw; // sürüklerken gecikmesiz
            SaveYaw();
        }

        public void ResetView()
        {
            targetZoom = 0f;   // u119: Tümü = bütün şehir sığar (u118'deki zemin sınırı şehri kırpıyordu)
            targetFocus = FitCenter;
            Straighten();
        }

        /// <summary>Hız ölçümü (Editor/HizOlcum): kamerayı beklemeden verilen yere ve yakınlığa koyar.</summary>
        public void OlcumYeri(Vector2 yer, float zoom)
        {
            targetZoom = Zoom = Mathf.Clamp01(zoom);
            targetFocus = focus = yer;
        }

        /// <summary>Hız ölçümü: kameranın baktığı yer.</summary>
        public Vector2 Odak => focus;

        /// <summary>Bir noktaya yakınlaştır (ör. kurye seçilince).</summary>
        public void FocusOn(Vector2 tile, float zoom)
        {
            targetFocus = tile;
            targetZoom = Mathf.Max(targetZoom, zoom);
        }

        /// <summary>
        /// Etiketin dünyadaki yeri: düz görünümde karenin biraz üstünde (+Y), eğik görünümde
        /// nesnenin tepesinde (−Z yönünde, yükseklik kadar).
        /// </summary>
        public static Vector3 LabelOffset(float upTopDown, float height)
        {
            float t = I != null ? I.Tilt01 : 0f;
            // Düz görünümde "yukarı" ekranın yukarısı: kamera döndürülmüşse ona göre
            var up = Quaternion.Euler(0f, 0f, I != null ? -I.EffectiveYaw(I.Zoom) : 0f) * new Vector3(0f, upTopDown, 0f);
            return Vector3.Lerp(up, new Vector3(0f, 0f, -height), t);
        }
    }
}
