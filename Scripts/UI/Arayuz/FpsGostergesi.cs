using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u155: ekranın üst ortasında küçük kare hızı göstergesi (FPS ve kare süresi). Derlenmiş oyunda varsayılan açık, editörde
    /// kapalı (editörün kendi Stats penceresi var). Ayarlar > Harita > "Ekranda FPS göster" ile açılıp kapanır (PlayerPrefs).
    /// Ayrı bir UIDocument (oyun arayüzü ve yükleme ekranının üstünde); tıklamaları engellemez. Görünüm: Kurye.uss "fps-*".
    /// Yarım saniyede bir yazar: ortalama FPS ve o aralıktaki en uzun kare (takılmaları gösterir).
    /// </summary>
    public class FpsGostergesi : MonoBehaviour
    {
        const string Anahtar = "FpsGoster";
        static FpsGostergesi I;

        /// <summary>Göstergenin açık olup olmadığı (kalıcı ayar).</summary>
        public static bool Acik
        {
            // u323: değer saklanır (Update her karede soruyor, her seferinde PlayerPrefs okunuyordu)
            get { if (acikCache < 0) acikCache = PlayerPrefs.GetInt(Anahtar, Application.isEditor ? 0 : 1) == 1 ? 1 : 0; return acikCache == 1; }
            set { acikCache = value ? 1 : 0; PlayerPrefs.SetInt(Anahtar, acikCache); PlayerPrefs.Save(); }
        }
        static int acikCache = -1;

        PanelSettings panel;
        UIDocument doc;
        Label yazi;
        float sure, enUzun;
        int kare;
        string sinif;
        bool kosede;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { I = null; acikCache = -1; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (I != null) return;
            var go = new GameObject("FPS göstergesi (UI Toolkit)");
            DontDestroyOnLoad(go);
            I = go.AddComponent<FpsGostergesi>();
        }

        void OnDestroy() { if (I == this) I = null; }

        void Kur()
        {
            panel = ScriptableObject.CreateInstance<PanelSettings>();
            panel.name = "Kurye FPS";
            panel.scaleMode = PanelScaleMode.ScaleWithScreenSize;
            panel.referenceResolution = new Vector2Int(1920, 1080);
            panel.screenMatchMode = PanelScreenMatchMode.MatchWidthOrHeight;
            panel.match = 1f;
            panel.sortingOrder = 1100;   // yükleme perdesinin (1000) de üstünde
            panel.clearColor = false;
            var tema = Resources.Load<ThemeStyleSheet>("UI/Arayuz/Tema");
            if (tema != null) panel.themeStyleSheet = tema;
            var go = new GameObject("FPS Belgesi");
            go.SetActive(false);
            go.transform.SetParent(transform, false);
            doc = go.AddComponent<UIDocument>();
            doc.panelSettings = panel;
            go.SetActive(true);

            var kok = doc.rootVisualElement;
            kok.pickingMode = PickingMode.Ignore;
            var uss = Resources.Load<StyleSheet>("UI/Arayuz/Kurye");
            if (uss != null) kok.styleSheets.Add(uss);
            yazi = new Label(Dil.L("— FPS"));
            yazi.AddToClassList("fps-gosterge");
            yazi.pickingMode = PickingMode.Ignore;
            kok.Add(yazi);
        }

        void Update()
        {
            if (!Acik)
            {
                if (yazi != null && yazi.style.display != DisplayStyle.None) yazi.style.display = DisplayStyle.None;
                sure = 0f; kare = 0; enUzun = 0f;
                return;
            }
            if (doc == null) Kur();
            if (yazi.style.display != DisplayStyle.Flex) yazi.style.display = DisplayStyle.Flex;

            float dt = Time.unscaledDeltaTime;
            sure += dt;
            kare++;
            if (dt > enUzun) enUzun = dt;
            if (sure < 0.5f) return;

            float fps = kare / sure;
            yazi.text = Dil.F("{0:0} FPS · en uzun kare {1:0} ms", fps, enUzun * 1000f);
            // u323: üst çubuk düzeninde gösterge sol alt köşede (üst ortada çubuğun üstüne biniyordu; derlenmiş oyunda varsayılan açık).
            // u326: yalnız oyun içinde: ana menüde sol altta sürüm yazısı var (üstüne biniyordu), orada üst ortada kalır
            bool kose = GameUI.Ucd && GameBootstrap.I != null && GameBootstrap.I.Started;
            if (kose != kosede) { kosede = kose; yazi.EnableInClassList("fps-kose", kose); }
            string yeni = fps >= 50f ? "fps-iyi" : fps >= 30f ? "fps-orta" : "fps-kotu";
            if (yeni != sinif)
            {
                if (sinif != null) yazi.RemoveFromClassList(sinif);
                yazi.AddToClassList(yeni);
                sinif = yeni;
            }
            sure = 0f; kare = 0; enUzun = 0f;
        }
    }
}
