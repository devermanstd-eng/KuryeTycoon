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
            get => PlayerPrefs.GetInt(Anahtar, Application.isEditor ? 0 : 1) == 1;
            set { PlayerPrefs.SetInt(Anahtar, value ? 1 : 0); PlayerPrefs.Save(); }
        }

        PanelSettings panel;
        UIDocument doc;
        Label yazi;
        float sure, enUzun;
        int kare;
        string sinif;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void OyunBasi() { I = null; }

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
