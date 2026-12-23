using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace KuryeTycoon.EditorTools
{
    /// <summary>
    /// Blender'ı arka planda (pencere açmadan) çalıştırıp Tools/Blender/calistir_*.py betiklerini yürütür.
    /// Bitince "Blender Binalarını Prefab Yap" kendiliğinden çalışır. Blender'ın yeri bir kez seçilir ve hatırlanır.
    /// </summary>
    public static class BlenderCalistir
    {
        const string YolAnahtar = "KuryeTycoon.BlenderYolu";
        static Process surec;
        static string betikAdi;
        /// <summary>Blender bitince çalışacak menü (boşsa hiçbiri).</summary>
        static string sonrakiMenu;
        static readonly System.Text.StringBuilder cikti = new System.Text.StringBuilder();

        [MenuItem("Kurye Tycoon/Blender/Ağaçları üret (boyalı)")]
        static void Agaclar() => Calistir("calistir_anime.py");

        [MenuItem("Kurye Tycoon/Blender/Londra evleri ve dükkânları üret")]
        static void Londra() => Calistir("calistir_londra.py");

        /// <summary>Her bölgeye özel binalar (Bolge_*) ve sokak donatıları (Donati_*): Tools/Blender/bolge_modelleri.py.</summary>
        [MenuItem("Kurye Tycoon/Blender/Bölge modellerini ve donatıları üret")]
        static void Bolgeler() => Calistir("bolge_modelleri.py");

        /// <summary>
        /// Mahalle bakkalı ("Corner Shop" binası): içi modelli, çatısı ayrı obje (oyunda kamera yaklaşınca kalkar:
        /// Scripts/World/CatiKaldir.cs). Tools/Blender/bakkal.py → Modeller/Binalar/Dukkan_bakkal_1(.fbx, _Hafif.fbx).
        /// </summary>
        [MenuItem("Kurye Tycoon/Blender/Bakkalı üret (içi modelli, çatısı kalkan)")]
        static void Bakkal() => Calistir("bakkal.py");

        /// <summary>Yazılı tabelası olan binalar (dükkânlar, marketler, katalog: büro, sanayi, kamu). Tabela metni değişince yeter.</summary>
        [MenuItem("Kurye Tycoon/Blender/Tabelalı binaları üret (dükkân, market, katalog)")]
        static void Tabelalar() => Calistir("calistir_tabela.py");

        [MenuItem("Kurye Tycoon/Blender/Londra blokları üret")]
        static void Bloklar() => Calistir("calistir_blok.py");

        /// <summary>
        /// Stilize varlıklar (kurye, bisiklet, kargo bisikleti, paket dolabı, ağaçlar, sokak lambası, Başkent binaları)
        /// → Art/Stilize; bitince "Stilize Prefabları Kur" malzemeleri ve Prefabs/Stilize'yi kurar.
        /// </summary>
        [MenuItem("Kurye Tycoon/Blender/Stilize varlıkları üret")]
        static void Stilize() => Calistir("varlik_uretici.py", StilizeVarlikKurucu.MenuYolu);

        /// <summary>
        /// HUD 3D simgeleri (u121): düz altın paralar (ic_kasa, ic_sirket) ve düz zarf (ic_mesaj). Tools/Blender/hud_simgeler.py
        /// Resources/UI/Ikonlar/Hud3D'deki dosyaların üstüne 256 px yazar (.meta / GUID değişmez). Prefab adımı yok.
        /// </summary>
        [MenuItem("Kurye Tycoon/Blender/HUD simgelerini üret (paralar, zarf)")]
        static void HudSimgeleri() => Calistir("hud_simgeler.py", null);

        /// <summary>u177: yalnız kasa simgesi (tek renk altın paralar, altta yeşil banknot destesi) → ic_kasa.png.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kasa simgesini üret (paralar ve banknotlar)")]
        static void KasaSimgesi() => Calistir("hud_simgeler.py", null, "kasa");

        /// <summary>
        /// Gelişim ağacının 3D simgeleri (u141): Tools/Blender/gelisim_simgeler.py (hud_simgeler.py'nin sahnesi ve
        /// malzemeleriyle) → Resources/UI/Ikonlar/Hud3D/ic_ag_*.png (256 px). Prefab adımı yok.
        /// </summary>
        [MenuItem("Kurye Tycoon/Blender/Gelişim ve arayüz simgelerini üret")]
        static void GelisimSimgeleri() => Calistir("gelisim_simgeler.py", null);

        /// <summary>
        /// Yazı tura parası (u172): Tools/Blender/para_yazitura.py → Resources/UI/YaziTura/para_00..23.png (24 karelik dönme,
        /// 256 px). Faturalar'daki "Çift ya da hiç" bu kareleri oynatır (UiYaziTura.cs). Prefab adımı yok.
        /// </summary>
        [MenuItem("Kurye Tycoon/Blender/Yazı tura parasını üret")]
        static void YaziTuraParasi() => Calistir("para_yazitura.py", null);

        /// <summary>Ödül duvarı (u189): Tools/Blender/odul_duvari.py → Resources/UI/OdulDuvari/*.png (duvar, ödüller, boş izler,
        /// levha). Yerleşim Resources/UI/OdulDuvari/yerlesim.txt'ten. Prefab adımı yok.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarını üret (Ustalık albümü)")]
        static void OdulDuvari() => Calistir("odul_duvari.py", null);

        /// <summary>u222: ödül duvarının yalnız plaketleri (Operasyon sayfası: duvar kırpıntısı ve yakın çekim); sahne ve ışık
        /// katmanları yeniden render edilmez (KURYE_ODUL_SADECE).</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız plaketler")]
        static void OdulDuvariPlaketler()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_SADECE", "firtina,azkisi,sicak,aksam" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>u392: kabarık simgeli yedi ödül (siyah yama düzeltmesi: firtina, azkisi, sicak, aksam, dipten, gece, rakip);
        /// yalnız odul_* ve yakin_* görselleri. Klasik ve toon ayrı menü.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız kabarık simgeli ödüller")]
        static void OdulDuvariKabarik()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_SADECE", "firtina,azkisi,sicak,aksam,dipten,gece,rakip" } };
            Calistir("odul_duvari.py", null);
        }

        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız kabarık simgeli ödüller (toon)")]
        static void OdulDuvariKabarikToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_SADECE", "firtina,azkisi,sicak,aksam,dipten,gece,rakip" }, { "KURYE_ODUL_STIL", "toon" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>Ödül duvarının yalnız odası: sahne.png, ışık katmanları (isik_*.png), ışık anahtarının kapalı yaması
        /// (anahtar_kapali.png) ve canlılık yerleri (canli.json). Ödüller, izler ve yakın çekimler yeniden render edilmez
        /// (panoların dışındaki çevre değişince yeter; tam üretimin ~üçte biri sürer). KURYE_ODUL_SADECE=sahne.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız sahne ve ışıklar")]
        static void OdulDuvariSahne()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_SADECE", "sahne" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>Ödül duvarının yalnız canlılık yerleri (canli.json; render yok, birkaç saniye). KURYE_ODUL_SADECE=canli.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız canlılık yerleri (render'sız)")]
        static void OdulDuvariCanli()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_SADECE", "canli" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>Ödül duvarının yalnız ışık anahtarının kapalı yaması (anahtar_kapali.png) ve canlılık yerleri (canli.json).
        /// Göstergenin plakaya vuran ışığı ayarlanınca (cfg.json > gosterge_isik) bütün sahneyi yeniden çizmeden yeter.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız anahtar yaması")]
        static void OdulDuvariAnahtar()
        {
            // Yalnız anahtar_kapali.png (sahnenin ~60 piksellik kırpıntısı: tam üretimin çok küçük bir parçası). KURYE_ODUL_SADECE=anahtar.
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_SADECE", "anahtar" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>Ödül duvarının yalnız fare kareleri (fare.png: 12 küçük kare) ve canlılık yerleri (canli.json).
        /// Tam üretim (Ödül duvarını üret) bunu da çizer. KURYE_ODUL_SADECE=fare.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız fare kareleri")]
        static void OdulDuvariFare()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_SADECE", "fare" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>Ödül duvarının yalnız kedi kareleri, KLASİK render (Resources/UI/OdulDuvari/kedi.png: 20 kare; uzun tüylü
        /// sarman yavru, saç parçacığıyla) ve canlılık yerleri (canli.json: kedi, örümceğin yerleri). Model:
        /// Tools/Blender/odul_kedi.py; Blender'sız poz önizlemesi: python3 Tools/kedi_onizleme.py. Sahne ve ödüller yeniden
        /// çizilmez. KURYE_ODUL_SADECE=kedi. Arayüz: UiAlbumKedi.cs (kedi.png yokken eski vektör kuyruk / pati).</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız kedi kareleri (klasik)")]
        static void OdulDuvariKedi()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_SADECE", "kedi" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>Ödül duvarının yalnız kedi kareleri, TOON render (Resources/UI/OdulDuvariToon/kedi.png; tüy yok: kabuk tüy
        /// kalınlığı kadar şişirilir, düz renk + sert ışık kademeleri; Tools/Blender/toon_gecis.py). Önce "Ödül duvarını üret
        /// (toon deneme)" en az bir kez çalışmış olmalı (eşikler ~/FoxCourier/hud_icons_final/odul_duvari_toon/ altından).
        /// KURYE_ODUL_SADECE=kedi, KURYE_ODUL_STIL=toon.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız kedi kareleri (toon)")]
        static void OdulDuvariKediToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_STIL", "toon" }, { "KURYE_ODUL_SADECE", "kedi" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>u190: Rozet kutusu (rozet panosu): Tools/Blender/rozet_kutusu.py → Resources/UI/RozetKutusu/kutu.png,
        /// rozet_*.png, nesne_*.png. Yerleşim Resources/UI/RozetKutusu/yerlesim.json'dan (UiRozetPanosu.cs ile ortak). Prefab adımı yok.</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet kutusunu üret (rozet panosu)")]
        static void RozetKutusu() => Calistir("rozet_kutusu.py", null);

        /// <summary>u219: rozet panosunun yalnız masa sahnesi ve kutusu (rozet / nesne resimleri ve yakın çekimleri yeniden
        /// render edilmez; KURYE_HUD_SADECE=kutu). Masa malzemesi ya da ışık değişince birkaç dakikada biter.</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet panosu: yalnız masa ve kutu")]
        static void RozetKutusuSahne() => Calistir("rozet_kutusu.py", null, "kutu");

        /// <summary>u220: rozet panosunun yalnız rozet ve marka geliştirmesi resimleri (yuvadaki küçük kare, odak görünümünün
        /// büyük ve parlak kareleri); masa sahnesi ve kutu render edilmez (KURYE_HUD_SADECE=rozetler,nesneler).</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet panosu: yalnız rozetler ve geliştirmeler")]
        static void RozetKutusuSimgeler() => Calistir("rozet_kutusu.py", null, "rozetler,nesneler");

        /// <summary>u232: yalnız şanslı zar rozeti (altı nokta) ile kurye ağı ve hazır sistemler geliştirmeleri (yeni modeller);
        /// diğer rozet ve geliştirme resimleri dokunulmadan kalır (KURYE_HUD_SADECE=sansli_zar,kurye_agi,hazir_sistemler).</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet panosu: yalnız şanslı zar, kurye ağı, hazır sistemler")]
        static void RozetKutusuUcParca() => Calistir("rozet_kutusu.py", null, "sansli_zar,kurye_agi,hazir_sistemler");

        /// <summary>u219: sahneleri arka arkaya üretir (biri bitince Unity yenilenir, sıradaki başlar): rozet masası (yalnız kutu ve
        /// sahne) → ödül duvarı → kurulum sahnesi → ana menü garajı. Kurulum, rozet panosunun masa / telefon / fincanını; ana menü de
        /// kurulumun modellerini kullandığı için bu sıra. Bir adım hata verirse zincir durur.</summary>
        [MenuItem("Kurye Tycoon/Blender/Sahneleri sırayla üret (rozet masası, ödül duvarı, kurulum, ana menü)")]
        static void SahneZinciri() => Calistir("rozet_kutusu.py", "Kurye Tycoon/Blender/Zincir/2 Ödül duvarı", "kutu");
        [MenuItem("Kurye Tycoon/Blender/Zincir/2 Ödül duvarı")]
        static void Zincir2() => Calistir("odul_duvari.py", "Kurye Tycoon/Blender/Zincir/3 Kurulum");
        [MenuItem("Kurye Tycoon/Blender/Zincir/3 Kurulum")]
        static void Zincir3() => Calistir("kurulum_sahne.py", "Kurye Tycoon/Blender/Zincir/4 Ana menü garajı");
        [MenuItem("Kurye Tycoon/Blender/Zincir/4 Ana menü garajı")]
        static void Zincir4() => Calistir("ana_menu_garaj.py", null);

        /// <summary>u206: rozet kutusunun bütün renk temalarını (rozet_kutusu.py > TEMALAR) karşılaştırmak için küçük ve hızlı
        /// önizlemeler: KURYE_KUTU_ONIZLEME=1 ile çalışır, oyunun dosyalarına (Resources/UI/RozetKutusu) dokunmaz. Çıktı:
        /// ~/FoxCourier/hud_icons_final/rozet_kutusu/onizleme/&lt;tema&gt;.png ve Tools/Blender/_onizleme/&lt;tema&gt;.png (git'e girmez).
        /// Seçilen tema tam kalite için cfg.json'da "kutu_tema" ile (ya da KURYE_KUTU_TEMA) verilip "Rozet kutusunu üret" çalıştırılır.</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet kutusu tema önizlemeleri (tüm temalar)")]
        static void RozetKutusuOnizleme()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_KUTU_ONIZLEME", "1" } };
            Calistir("rozet_kutusu.py", null);
        }

        /// <summary>Rozet panosunun TOON denemesi (düz renkli, dört sert ışık kademesi, lacivert-mor gölgeler; ana menü garajının
        /// toon denemesiyle aynı yöntem): aynı betik, aynı kutu / masa / rozetler / geliştirmeler, KURYE_ROZET_STIL=toon ile. Çıktı
        /// AYRI klasöre yazılır: Resources/UI/RozetKutusuToon/ (dosya adları aynı: sahne.png, kutu.png, rozet_*.png, nesne_*.png,
        /// kimlik_*.png, yazilar.json, yerlesim.json); orijinal render'a (Resources/UI/RozetKutusu/) dokunmaz. Oyunda toon seçiliyken
        /// (Kurye Tycoon > Deneme: Fırça efekti > Garaj: toon render; AnaMenuGaraj.ToonEtkin) UiRozetPanosu.cs bu klasörü gösterir,
        /// dosya yoksa orijinale düşer. Ayar: ~/FoxCourier/hud_icons_final/rozet_kutusu_toon/cfg.json.</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet kutusunu üret (toon deneme)")]
        static void RozetKutusuToon() => RozetKutusuToonCalistir(null);

        /// <summary>Toon rozet panosunun yalnız masa sahnesi ve kutusu (KURYE_HUD_SADECE=kutu): palet / eşik ayarı denerken.</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet panosu (toon deneme): yalnız masa ve kutu")]
        static void RozetKutusuToonSahne() => RozetKutusuToonCalistir("kutu");

        /// <summary>Toon rozet panosunun yalnız rozet ve marka geliştirmesi resimleri (KURYE_HUD_SADECE=rozetler,nesneler).</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet panosu (toon deneme): yalnız rozetler ve geliştirmeler")]
        static void RozetKutusuToonSimgeler() => RozetKutusuToonCalistir("rozetler,nesneler");

        static void RozetKutusuToonCalistir(string sadece)
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ROZET_STIL", "toon" } };
            Calistir("rozet_kutusu.py", null, sadece);
        }

        /// <summary>Rozet masasında tıklanınca yuvarlanan kalemin katmanı (KURYE_ROZET_SADECE=kalem; birkaç dakika): sahne kurulur
        /// ama sahne.png çizilmez, yalnız kalemin çevresindeki küçük dikdörtgen çizilir → Resources/UI/RozetKutusu/kalem.png
        /// (kalem + gölgesi, saydam), kalem_yok.png (kalemsiz masa yaması), kalem_yer.json. Diğer dosyalar değişmez. Dosyalar
        /// yoksa kalem oynamaz (UiRozetMasaCanli.cs). sahne.png yeniden üretilirse bu da yeniden çalıştırılmalı.</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet panosu: yalnız kalem katmanı")]
        static void RozetKutusuKalem()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ROZET_SADECE", "kalem" } };
            Calistir("rozet_kutusu.py", null);
        }

        /// <summary>Kalem katmanının toon hali (Resources/UI/RozetKutusuToon/). Diskteki toon sahne.png'ye uydurulur: önce toon sahne
        /// üretilmiş olmalı.</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet panosu (toon deneme): yalnız kalem katmanı")]
        static void RozetKutusuToonKalem()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ROZET_STIL", "toon" }, { "KURYE_ROZET_SADECE", "kalem" } };
            Calistir("rozet_kutusu.py", null);
        }

        /// <summary>Bir sonraki Calistir çağrısında Blender'a verilecek ek ortam değişkenleri (çağrı bunları alır ve sıfırlar).</summary>
        static System.Collections.Generic.Dictionary<string, string> ekOrtam;

        /// <summary>u192: "Order Please" giriş ekranı: Tools/Blender/ana_menu.py → Resources/UI/AnaMenu/logo.png (saydam 3D logo),
        /// arka.png (2048×1152 akşamüstü sokak) ve u196'dan beri arka_bulanik.png (1024×576; Kayıtlı oyunlar ve Ayarlar'ın arka planı).
        /// UiAnaMenu.cs ve yükleme ekranı bunları gösterir; yoksa eski düz görünüm. Prefab adımı yok.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ana menü görsellerini üret (logo ve arka plan)")]
        static void AnaMenu() => Calistir("ana_menu.py", null);

        /// <summary>u247: temalı logo ("ORDER PLEASE!": O hamburger, P konum iğnesi, A pizza dilimi, S yol, ! ketçap şişesi): aynı betik,
        /// KURYE_LOGO=tema ile yalnız logoyu çizer (arka plan sahnesi kurulmaz; birkaç dakika). Çıktı:
        /// Resources/UI/AnaMenu/logo_tema.png (normal; varsa menü ve yükleme ekranı logo.png yerine bunu gösterir) ve
        /// Resources/UI/AnaMenuToon/logo.png (aynı tasarımın toon hâli; toon garajda gösterilir). Eski logo.png'ye dokunmaz;
        /// eskiye dönmek için: Kurye Tycoon > Deneme: Fırça efekti > Logo: eski. Prefab adımı yok.</summary>
        [MenuItem("Kurye Tycoon/Blender/Logoyu üret (temalı harfler)")]
        static void LogoTema()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_LOGO", "tema" } };
            Calistir("ana_menu.py", null);
        }

        /// <summary>Ana menünün garaj arka planı (kurulum ekranı ve ödül duvarıyla aynı garaj: kepenkli duvar, akşam güneşi):
        /// Tools/Blender/ana_menu_garaj.py → Resources/UI/AnaMenu/garaj.png (1920×1080), garaj_bulanik.png (Kayıtlı oyunlar ve
        /// Ayarlar'ın arka planı), garaj_katman_ana.png / garaj_katman_ikincil.png (son oyunun şirket rengine boyanır),
        /// garaj_floresan.png (floresan sönükken; kırpışma) ve garaj_yerlesim.json. UiAnaMenuGaraj.cs gösterir (AnaMenuGaraj.Kullan);
        /// garaj.png yoksa eski sokak görünümü. Malzemeler ve modeller kurulum_sahne.py'den. Prefab adımı yok.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajını üret (giriş ekranı arka planı)")]
        static void AnaMenuGaraji() => Calistir("ana_menu_garaj.py", null);

        /// <summary>Ana menü garajının TOON denemesi (düz renkli, sert kademeli ışık; "Crossroad" tarzı): aynı betik, aynı sahne,
        /// KURYE_GARAJ_STIL=toon ile. Çıktı AYRI klasöre yazılır: Resources/UI/AnaMenuToon/ (dosya adları aynı: garaj.png,
        /// garaj_bulanik.png, garaj_katman_*.png, garaj_floresan.png, garaj_isik_*.png, garaj_yerlesim.json); orijinal render'a
        /// (Resources/UI/AnaMenu/) dokunmaz. Oyunda hangisinin gösterileceği: Kurye Tycoon > Deneme: Fırça efekti > Garaj: toon
        /// render / orijinal render (AnaMenuGaraj.Stil). Ayar: ~/FoxCourier/hud_icons_final/ana_menu_garaj_toon/cfg.json.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajını üret (toon deneme)")]
        static void AnaMenuGarajiToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_GARAJ_STIL", "toon" } };
            Calistir("ana_menu_garaj.py", null);
        }

        /// <summary>Ödül duvarının TOON denemesi (ana menü garajının toon haliyle aynı tarz: düz renk, sert ışık kademeleri,
        /// lacivert gölgeler): aynı betik, aynı sahne, KURYE_ODUL_STIL=toon ile. Bütün çıktılar AYNI adlarla AYRI klasöre yazılır:
        /// Resources/UI/OdulDuvariToon/ (sahne.png, isik_*.png, odul_* / bos_* / yakin_* / parlama_*, levha*, fare*, anahtar ve
        /// kupa yamaları, canli.json, belgeler.json); orijinal render'a (Resources/UI/OdulDuvari/) dokunmaz, yerlesim.txt oradan
        /// okunur. Oyunda toon açıkken (Kurye Tycoon > Deneme: Fırça efekti > Garaj: toon render; AnaMenuGaraj.ToonEtkin) ödül
        /// duvarı bu klasörü kullanır; dosya yoksa orijinaline düşer. Ayar: ~/FoxCourier/hud_icons_final/odul_duvari_toon/cfg.json.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarını üret (toon deneme)")]
        static void OdulDuvariToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_STIL", "toon" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>u382: ödül duvarının yalnız ÜST KISMI (sahnenin parçası olan başlık eşyaları: duvara vidalı ceviz + pirinç onur
        /// levhası, zincirle sarkan pirinç Geri plakası, kancaya asılı "?" kargo etiketi ve iri açıklama etiketi), TOON render.
        /// sahne.png, ışık katmanları ve ödüller yeniden çizilmez: sahnenin küçük bir dikdörtgeni beş kez + iri etiket bir kez
        /// (tam üretimin küçük bir kesri; birkaç dakika). Çıktı: Resources/UI/OdulDuvariToon/ust.png, ust_isik.png,
        /// ust_parlak.png, ust_sonuk.png (u385: Geri = acil çıkış tabelası; ışığı kesikken farkı), ust_kart.png ve canli.json > ust. Önce "Ödül duvarını üret (toon deneme)" en az bir kez çalışmış
        /// olmalı (diskteki sahne.png ve ~/FoxCourier/hud_icons_final/odul_duvari_toon/ altındaki taban geçişleri kullanılır).
        /// KURYE_ODUL_SADECE=ust, KURYE_ODUL_STIL=toon. Arayüz: UiAlbumUstSahne.cs (GameUI.OdUstStil = 3).</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız üst kısım (toon; levha, Geri, ?)")]
        static void OdulDuvariUstToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_STIL", "toon" }, { "KURYE_ODUL_SADECE", "ust" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>u382: ödül duvarının yalnız üst kısmı, KLASİK render (Resources/UI/OdulDuvari/ust*.png ve canli.json > ust).
        /// Diskteki klasik sahne.png güncel olmalı. KURYE_ODUL_SADECE=ust. Bkz. toon olanı.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız üst kısım (klasik; levha, Geri, ?)")]
        static void OdulDuvariUstKlasik()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_SADECE", "ust" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>Ödül duvarında "?"ye tıklayınca ortada açılan odak kartının YENİ hali: gerçek 3B kraft kargo etiketi (kalın
        /// pahlı karton, köşeleri kıvrık, pirinç kuşgözü, arkadan gelen bükülmüş sicim; yazı alanı düz ve boş), TOON render.
        /// Yalnız o çizilir (sahnenin küçük bir kırpıntısı, 3 kat çözünürlükte; birkaç dakika). Çıktı:
        /// Resources/UI/OdulDuvariToon/ust_kart2.png ve canli.json > ust > kart2 / kart2Yazi. Eski ust_kart.png'ye dokunmaz
        /// (arayüzde yedek: GameUI.OdYrdYeniKart = false). Önce "Ödül duvarını üret (toon deneme)" en az bir kez çalışmış
        /// olmalı (toon eşikleri ~/FoxCourier/hud_icons_final/odul_duvari_toon/toon_esik.json'dan okunur).
        /// KURYE_ODUL_SADECE=ust_kart2, KURYE_ODUL_STIL=toon. Arayüz: UiAlbumYardimOdak.cs.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız soru kartı (toon; 3B kraft etiket)")]
        static void OdulDuvariSoruKartiToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_STIL", "toon" }, { "KURYE_ODUL_SADECE", "ust_kart2" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>Aynı 3B kraft soru kartının KLASİK render'ı (Resources/UI/OdulDuvari/ust_kart2.png ve canli.json > ust >
        /// kart2 / kart2Yazi). KURYE_ODUL_SADECE=ust_kart2. Bkz. toon olanı.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ödül duvarı: yalnız soru kartı (klasik; 3B kraft etiket)")]
        static void OdulDuvariSoruKartiKlasik()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_ODUL_SADECE", "ust_kart2" } };
            Calistir("odul_duvari.py", null);
        }

        /// <summary>Ana menü garajının yalnız kar yamaları (garaj_isik_kar.png, garaj_isik_kar_gece.png): sahne kurulur ama taban
        /// (garaj.png), şirket katmanları, floresan ve öbür yamalar yeniden render edilmez (KURYE_GARAJ_SADECE; virgülle başka
        /// yama kodları da verilebilir). Diskteki garaj.png ile aynı boyda çalışır ve garaj_yerlesim.json'a yalnız kodları ekler;
        /// önce "Ana menü garajını üret" en az bir kez çalışmış olmalı.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı: yalnız kar katmanları")]
        static void AnaMenuGarajiKar()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_GARAJ_SADECE", "kar,kar_gece" } };
            Calistir("ana_menu_garaj.py", null);
        }

        /// <summary>Ana menü garajının yalnız yerleşimi (RENDER YOK, bir iki dakika): yalnız kurulum duvarındaki askı (mont) ve çanta
        /// kurulur, hiçbir resim yeniden çizilmez; Resources/UI/AnaMenu/garaj_yerlesim.json'un armalar ve yazilar dizileri yeniden
        /// hesaplanır, geri kalanı aynı kalır (KURYE_GARAJ_SADECE=yerlesim). Işık diskteki garaj_katman_*.png'den okunur. Önce
        /// "Ana menü garajını üret" en az bir kez çalışmış olmalı.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı: yalnız yerleşim (render yok)")]
        static void AnaMenuGarajiYerlesim()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_GARAJ_SADECE", "yerlesim" } };
            Calistir("ana_menu_garaj.py", null);
        }

        // ---- Ana menü garajının canlı nesneleri (sallanan mont / tabela; UiAnaMenuEtkilesim.cs) ve kareleri (pedal, zil, çanta kapağı)
        /// <summary>
        /// Ana menü garajının yalnız canlı nesneleri (~10–20 dk): sahne kurulur ama garaj.png, şirket katmanları ve ışık yamaları
        /// yeniden render edilmez (diskten okunur); yalnız nesnelerin çevresindeki küçük dikdörtgenler çizilir ve
        /// Resources/UI/AnaMenu/Canli/ (toon: AnaMenuToon/Canli/) + garaj_yerlesim.json > canli / canliKare yazılır. Işık
        /// varyantlarının katmanları diskteki garaj_isik_*.png yamalarından kesilir (render yok). KURYE_GARAJ_SADECE=canli (mont,
        /// tabela ve kareler), kare (yalnız pedal, zil ve çanta kapağının kareleri: Blender'da oynatılıp çizilir; u253), canli_mont,
        /// canli_tabela. Önce "Ana menü garajını üret" (ya da toon'u) en az bir kez çalışmış olmalı.
        /// </summary>
        static void AnaMenuGarajiCanli(string kodlar, bool toon)
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_GARAJ_SADECE", kodlar } };
            if (toon) ekOrtam["KURYE_GARAJ_STIL"] = "toon";
            Calistir("ana_menu_garaj.py", null);
        }
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı: yalnız canlı nesneler (mont, tabela, pedal, zil, çanta)")]
        static void AnaMenuGarajiCanliHepsi() => AnaMenuGarajiCanli("canli", false);
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı (toon deneme): yalnız canlı nesneler (mont, tabela, pedal, zil, çanta)")]
        static void AnaMenuGarajiCanliHepsiToon() => AnaMenuGarajiCanli("canli", true);
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı: yalnız canlı nesne/Bütün kareler (pedal, zil, çanta, lamba, dizüstü)")]
        static void AnaMenuGarajiKare() => AnaMenuGarajiCanli("kare", false);
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı: yalnız canlı nesne/Lamba ve dizüstü kareleri")]
        static void AnaMenuGarajiKareLamba() => AnaMenuGarajiCanli("kare_lamba,kare_dizustu", false);
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı: yalnız canlı nesne/Mont")]
        static void AnaMenuGarajiCanliMont() => AnaMenuGarajiCanli("canli_mont", false);
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı: yalnız canlı nesne/Tabela")]
        static void AnaMenuGarajiCanliTabela() => AnaMenuGarajiCanli("canli_tabela", false);
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı (toon deneme): yalnız canlı nesne/Bütün kareler (pedal, zil, çanta, lamba, dizüstü)")]
        static void AnaMenuGarajiKareToon() => AnaMenuGarajiCanli("kare", true);
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı (toon deneme): yalnız canlı nesne/Lamba ve dizüstü kareleri")]
        static void AnaMenuGarajiKareLambaToon() => AnaMenuGarajiCanli("kare_lamba,kare_dizustu", true);
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı (toon deneme): yalnız canlı nesne/Çanta kareleri")]
        static void AnaMenuGarajiKareCantaToon() => AnaMenuGarajiCanli("kare_canta", true);
        /// <summary>23.12: yalnız sabah yaması (toon). Sabah yaması değişince ardından "Bütün kareler" ve "yalnız canlı
        /// nesneler" de çalıştırılmalı: onların sabah varyantları bu yamadan kesilir.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı (toon deneme): yalnız sabah yaması")]
        static void AnaMenuGarajiSabahToon() => AnaMenuGarajiCanli("sabah", true);
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı (toon deneme): yalnız canlı nesne/Mont")]
        static void AnaMenuGarajiCanliMontToon() => AnaMenuGarajiCanli("canli_mont", true);
        [MenuItem("Kurye Tycoon/Blender/Ana menü garajı (toon deneme): yalnız canlı nesne/Tabela")]
        static void AnaMenuGarajiCanliTabelaToon() => AnaMenuGarajiCanli("canli_tabela", true);

        /// <summary>"Kurye Şirketini Kur" (yeni oyun) ekranının 3D sahnesi: Tools/Blender/kurulum_sahne.py → Resources/UI/Kurulum/sahne.png
        /// (garaj ofisi, 1920×1080), katman_ana.png / katman_ikincil.png (şirket rengine boyanan parçalar) ve yerlesim.json (betik yazar).
        /// UiKurulumSahne.cs bunları gösterir; yoksa eski düz görünüm. Prefab adımı yok.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kurulum sahnesini üret (yeni oyun ekranı)")]
        static void KurulumSahnesi() => Calistir("kurulum_sahne.py", null);

        /// <summary>Kurulum sahnesinin yalnız yerleşimi (RENDER YOK, bir iki dakika): yalnız askı (mont) ve çanta kurulur, hiçbir
        /// resim yeniden çizilmez; Resources/UI/Kurulum/yerlesim.json'un armalar (çanta önü / yanı, mont göğsü) ve yazilar (şirket
        /// adının çantaya ve monta basıldığı yerler) dizileri yeniden hesaplanır, geri kalanı aynı kalır (KURYE_KURULUM_SADECE=yerlesim).
        /// Işık diskteki katman_*.png'den okunur. Önce "Kurulum sahnesini üret" en az bir kez çalışmış olmalı. Montun ya da
        /// çantanın modeli / kamera değiştiyse bu yetmez: tam üretim gerekir (betik günlükte uyarır).</summary>
        [MenuItem("Kurye Tycoon/Blender/Kurulum sahnesi: yalnız yerleşim (render yok)")]
        static void KurulumSahnesiYerlesim()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_KURULUM_SADECE", "yerlesim" } };
            Calistir("kurulum_sahne.py", null);
        }

        /// <summary>Kurulum sahnesinin yalnız çanta ve kupa yamaları (KURYE_KURULUM_ETKILESIM=canta,kupa): sahne.png ve katmanlar
        /// YENİDEN ÇİZİLMEZ (diskten okunur); yalnız çantanın kapak kareleri (e_canta_*.png + _ana / _ikincil) ve zorluğa göre
        /// değişen kupanın kareleri (e_kupa_*.png) çizilir, yerlesim.json'daki kayıtları yenilenir. Bütün sahneyi ve pedal
        /// karelerini yeniden çizmemek için; diskteki sahne.png güncel betikle üretilmiş olmalı (kamera / nesne yerleri aynı).</summary>
        [MenuItem("Kurye Tycoon/Blender/Kurulum sahnesi: yalnız çanta ve kupa yamaları")]
        static void KurulumSahnesiCantaKupa()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_KURULUM_ETKILESIM", "canta,kupa" } };
            Calistir("kurulum_sahne.py", null);
        }

        /// <summary>Kurulum sahnesinin TOON denemesi (düz renkli, dört sert ışık kademesi, lacivert-mor gölgeler; ana menü garajının
        /// toon'uyla aynı yöntem): aynı betik, aynı sahne, KURYE_KURULUM_STIL=toon ile. Çıktı AYRI klasöre yazılır:
        /// Resources/UI/KurulumToon/ (dosya adları aynı: sahne.png, katman_ana / katman_ikincil.png, e_&lt;kod&gt;_&lt;k&gt;*.png yamaları,
        /// yerlesim.json); orijinal render'a (Resources/UI/Kurulum/) dokunmaz. Oyunda toon açıkken (Kurye Tycoon > Deneme: Fırça
        /// efekti > Garaj: toon render; AnaMenuGaraj.ToonEtkin) kurulum ekranı bu klasörü gösterir, klasör boşsa orijinali
        /// (KurulumSahneGorselleri). Toz hacmi olmadığı için orijinalden kısa sürer ama her kare iki çizimdir (renk + ışık).
        /// Ayar: ~/FoxCourier/hud_icons_final/kurulum_sahne_toon/cfg.json.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kurulum sahnesini üret (toon deneme)")]
        static void KurulumSahnesiToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_KURULUM_STIL", "toon" } };
            Calistir("kurulum_sahne.py", null);
        }

        /// <summary>u267: toon Kurulum ekranının form panoları (sahneler gibi 3B model + toon): Tools/Blender/kurulum_form.py →
        /// Resources/UI/KurulumToon/form_pano.png (9 dilimli; KurulumToon.uss) ve form_klips.png. Mazonit pano, iki kâğıt (üstteki
        /// basılı form, köşesi katlanmış), metal kıskaç; Cycles + toon_gecis.py kademeleri. Birkaç dakika.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kurulum form panolarını üret (toon)")]
        static void KurulumFormPanolari() => Calistir("kurulum_form.py", null);

        /// <summary>u391: Kurulum ekranının evrak görünümünün (UiKurulumEvrak.cs) kâğıtları ve kırtasiyesi GERÇEK 3B modelden:
        /// Tools/Blender/kurulum_evrak_3b.py → Resources/UI/KurulumEvrak/ (kagit, kagit_2, kagit_3, kagit_kivrik, kart, atas, zimba,
        /// delik, lif; aynı adlar, aynı tuval ve 9 dilimler: KurulumEvrak.uss değişmez, .meta / GUID değişmez). Hafif kalkmış
        /// köşeler ve kenarlar, gerçekten kıvrık köşe, lifli kâğıt, tel ataş ve zımba, gerçek delik, yakalanan gerçek gölge;
        /// kurulum sahnesinin ışığı (sıcak güneş soldan, serin gök), klasik sahne gibi AgX. Yazı yok. Bir iki dakika.
        /// Kalem / mürekkep işaretleri 2B kalır (python3 Tools/kurulum_evrak.py).</summary>
        [MenuItem("Kurye Tycoon/Blender/Kurulum evrakını üret (3B kâğıtlar)")]
        static void KurulumEvrak3B() => Calistir("kurulum_evrak_3b.py", null);

        /// <summary>Aynısının toon seti (KURYE_EVRAK_STIL=toon) → Resources/UI/KurulumEvrak/Toon/: toon_gecis.py pass'leri, dört sert
        /// ışık kademesi (kurulum sahnesinin toon renkleri), koyu kontur, gerçek gölgenin sert eşiklenmişi. Toon kurulum ekranı bu
        /// klasörü kullanır (KurulumEvrak.uss > ".evrak.toon"). İki dört dakika.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kurulum evrakını üret (3B kâğıtlar, toon)")]
        static void KurulumEvrak3BToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_EVRAK_STIL", "toon" } };
            Calistir("kurulum_evrak_3b.py", null);
        }

        /// <summary>u276: toon arayüz eşyaları (rozet panosu ve ödül duvarı): kurulum_form.py, KURYE_FORM_SADECE=esya →
        /// Resources/UI/ArayuzToon/ (not_kagidi, etiket_kraft / _sari / _kirmizi, yildiz_jeton). Bir iki dakika.</summary>
        [MenuItem("Kurye Tycoon/Blender/Arayüz eşyalarını üret (toon: not kâğıdı, etiketler, jeton)")]
        static void ArayuzEsyalari()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_FORM_SADECE", "esya" } };
            Calistir("kurulum_form.py", null);
        }

        /// <summary>u392: rozet panosunun yeni eşyaları (yalnız bunlar; öbür arayüz eşyaları yeniden üretilmez): "Puanları geri al"
        /// sıfırlama kutusu ve düğmesi, "Şirketi kurmaya geç" koçanı / ok pulu / pirinç levhası / onay kâğıdı. kurulum_form.py,
        /// KURYE_FORM_SADECE=esya + KURYE_ESYA_SADECE=… → Resources/UI/ArayuzToon/ (Tools/rozet_sifirla_kutusu.py'nin PIL
        /// çıktılarının üstüne yazar; ölçüler aynı). Bir iki dakika.</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet panosu eşyalarını üret (toon: sıfırlama kutusu, kur koçanı)")]
        static void RozetPanosuEsyalari()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string>
            {
                { "KURYE_FORM_SADECE", "esya" },
                { "KURYE_ESYA_SADECE", "sifirla_kutu,sifirla_dugme,kur_kocan,kur_ok,kur_plaka,onay_kagidi" }
            };
            Calistir("kurulum_form.py", null);
        }

        /// <summary>u393: rozet panosunun ikinci tur eşya ÖNİZLEMELERİ (yalnız bunlar çizilir): "Puanları geri al" için iki renkli
        /// silgi (silgi_sifirla.png) ve kum saati + yapışkan not (kum_saati.png); "Şirketi kurmaya geç" için kraft kuruluş dosyası
        /// (kur_dosya.png) ve araç anahtarı + etiket (kur_anahtar.png). kurulum_form.py, KURYE_FORM_SADECE=esya +
        /// KURYE_ESYA_SADECE=… → Resources/UI/ArayuzToon/. Oyunda görünmeleri için UiRozetToonArayuz.cs > RpSifirlaSecim /
        /// RpKurSecim değiştirilir (varsayılanlar eski görünüm). Bir iki dakika.</summary>
        [MenuItem("Kurye Tycoon/Blender/Rozet panosu: yeni eşya önizlemeleri (silgi, kum saati, dosya, anahtar)")]
        static void RozetPanosuOnizleme()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string>
            {
                { "KURYE_FORM_SADECE", "esya" },
                { "KURYE_ESYA_SADECE", "silgi_sifirla,kum_saati,kur_dosya,kur_anahtar" }
            };
            Calistir("kurulum_form.py", null);
        }

        /// <summary>u325: yeni şehir, adım 1: doğa örneği (nehir, kıyılar, tepeli çayır, tarlalar, orman kenarı, kayalar, sazlar;
        /// menü sahneleriyle aynı toon). kurulum_form.py, KURYE_FORM_SADECE=doga → &lt;proje&gt;/YeniSehirOnizleme/doga.png
        /// (Assets dışında; oyuna girmez, hedef görüntü). Birkaç dakika.</summary>
        [MenuItem("Kurye Tycoon/Blender/Yeni şehir: doğa örneği (toon)")]
        static void YeniSehirDoga()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_FORM_SADECE", "doga" } };
            Calistir("kurulum_form.py", null);
        }

        /// <summary>Kurulum sahnesinin yalnız mont katmanı (u250; KURYE_KURULUM_SADECE=mont; birkaç dakika): sahne kurulur ama
        /// sahne.png, katman_*.png ve etkileşim kareleri YENİDEN ÇİZİLMEZ; yalnız montun çevresindeki küçük dikdörtgen birkaç kez
        /// çizilir: mont_arka.png (montsuz duvar), mont_golge.png, mont_katman(_ana / _ikincil).png, mont_kask.png ve yerlesim.json'a
        /// "montKatman" eklenir. Arayüz bunlarla montu duvardan ayrı sallar (UiKurulumMont.cs); yoksa sahneyi eğen eski yol.
        /// Diskteki sahne.png bu betiğin tam üretimiyle aynı olmalı (kamera / nesne yerleri değişmediyse öyledir).</summary>
        [MenuItem("Kurye Tycoon/Blender/Kurulum sahnesi: yalnız mont katmanı")]
        static void KurulumSahnesiMont()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_KURULUM_SADECE", "mont" } };
            Calistir("kurulum_sahne.py", null);
        }

        /// <summary>Aynısı toon denemesi için (Resources/UI/KurulumToon/; eşikler ve tabanın ışık çizimi toon tam üretiminden:
        /// önce "Kurulum sahnesini üret (toon deneme)" en az bir kez çalışmış olmalı). Gölge kademeli değil, montun biçiminden
        /// küçük yumuşak lacivert-mor gölge.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kurulum sahnesi (toon deneme): yalnız mont katmanı")]
        static void KurulumSahnesiToonMont()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_KURULUM_STIL", "toon" }, { "KURYE_KURULUM_SADECE", "mont" } };
            Calistir("kurulum_sahne.py", null);
        }

        /// <summary>Ana menüdeki Ayarlar ekranının sahnesi (garajın atölye köşesi: ayar defteri, tezgâh, alet panoları):
        /// Tools/Blender/ayarlar_sahne.py → Resources/UI/Ayarlar/sahne.png (2400×1080; ortadaki 16:9'da her şey görünür),
        /// vurgu_dil / _sehir / _ses / _ekran / _grafik / _klavye.png (seçili sekmenin nesnesine düşen ışığın yamaları) ve yerlesim.json
        /// (betik yazar). UiAyarlarSahne.cs gösterir; sahne.png yoksa Ayarlar eski cam panelle kurulur. Malzemeler ve yardımcılar
        /// ana_menu_garaj.py ve kurulum_sahne.py'den. Prefab adımı yok.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ayarlar sahnesini üret")]
        static void AyarlarSahnesi() => Calistir("ayarlar_sahne.py", null);

        /// <summary>Ayarlar sahnesinin yalnız yerleşimi (RENDER YOK, birkaç saniye): hiçbir şey kurulmaz ve çizilmez;
        /// Resources/UI/Ayarlar/yerlesim.json betikteki sabitlerden (kamera, tahta, tezgâh, nesne yerleri) yeniden hesaplanır
        /// (KURYE_AYARLAR_SADECE=yerlesim; boy diskteki sahne.png'den). Sahnenin kendisi değiştiyse bu yetmez: tam üretim gerekir.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ayarlar sahnesi: yalnız yerleşim (render yok)")]
        static void AyarlarSahnesiYerlesim()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_AYARLAR_SADECE", "yerlesim" } };
            Calistir("ayarlar_sahne.py", null);
        }

        /// <summary>Ayarlar sahnesinin TOON denemesi (ana menü garajındaki toon tarzı: düz renk, dört sert ışık kademesi, lacivert-mor
        /// gölgeler, kademelenmiş desenler): aynı betik, aynı sahne, KURYE_AYARLAR_STIL=toon ile. Çıktı AYRI klasöre yazılır:
        /// Resources/UI/AyarlarToon/ (dosya adları aynı: sahne.png, vurgu_&lt;kod&gt;.png, yerlesim.json); orijinal render'a
        /// (Resources/UI/Ayarlar/) dokunmaz. Oyunda toon stili açıkken (AnaMenuGaraj.ToonEtkin: Ayarlar > Grafik > Görünüm > Çizim
        /// tarzı ya da Kurye Tycoon > Deneme: Fırça efekti > Garaj: toon render) UiAyarlarSahne.cs bunları gösterir; klasörde
        /// sahne.png yoksa orijinal render. Ayar: ~/FoxCourier/hud_icons_final/ayarlar_sahne_toon/cfg.json.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ayarlar sahnesini üret (toon deneme)")]
        static void AyarlarSahnesiToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_AYARLAR_STIL", "toon" } };
            Calistir("ayarlar_sahne.py", null);
        }

        /// <summary>Ayarlar sahnesinin canlı aletleri (HIZLI, ~5–10 dk): sahne kurulur ama tam kare ve vurgu yamaları çizilmez; yalnız
        /// delikli panodaki asılı aletlerin katmanları ve yamaları (alet_&lt;n&gt;.png, alet_&lt;n&gt;_yok.png), kırmızı alet çantasının
        /// kapak kareleri (kutu_&lt;k&gt;.png) ve aletler.json yazılır (KURYE_AYARLAR_SADECE=aletler). sahne.png, vurgu yamaları ve
        /// yerlesim.json değişmez; diskteki sahne.png aynı betikle üretilmiş olmalı. UiAyarlarAletler.cs gösterir (dosyalar yoksa
        /// aletler sallanmaz, çanta açılmaz). Tam üretim (Ayarlar sahnesini üret) bunları da yazar.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ayarlar sahnesi: yalnız asılı aletler ve alet kutusu")]
        static void AyarlarSahnesiAletler()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_AYARLAR_SADECE", "aletler" } };
            Calistir("ayarlar_sahne.py", null);
        }

        /// <summary>Aynısının toon denemesi (Resources/UI/AyarlarToon/; önce "Ayarlar sahnesini üret (toon deneme)" bir kez çalışmış
        /// olmalı: kademe eşikleri ve tabanın ışık çizimi onun yazdığı dosyalardan).</summary>
        [MenuItem("Kurye Tycoon/Blender/Ayarlar sahnesi: yalnız asılı aletler ve alet kutusu (toon deneme)")]
        static void AyarlarSahnesiAletlerToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_AYARLAR_SADECE", "aletler" }, { "KURYE_AYARLAR_STIL", "toon" } };
            Calistir("ayarlar_sahne.py", null);
        }

        /// <summary>Ayarlar sahnesinde yalnız Grafik nesnesi (masadaki kamera) değiştiyse (HIZLI, tahminen ~4–8 dk; tam üretim 25+ dk):
        /// sahne kurulur, yalnız kameranın bölgesi (Grafik'in vurgu yamasının dikdörtgeni) yeniden çizilir ve diskteki sahne.png'ye
        /// kenarı yumuşak yama gibi işlenir; o dikdörtgenle kesişen vurgu yamaları (vurgu_ekran / _grafik / _klavye.png) ve
        /// yerlesim.json yeniden yazılır (KURYE_AYARLAR_SADECE=kamera). Küre atlasları, asılı aletler ve alet çantası değişmez.
        /// Kamera stilini betikteki AYS_KAMERA_STIL seçer ("aksiyon" = aksiyon kamerası, "eski" = önceki fotoğraf makinesi).
        /// Diskteki sahne.png aynı betikle üretilmiş olmalı; eski dosyalar ~/FoxCourier/hud_icons_final/ayarlar_sahne/
        /// kamera_yedek_&lt;tarih&gt;/ altına kopyalanır. Yama kenarında iz kalırsa tam üretim (Ayarlar sahnesini üret).</summary>
        [MenuItem("Kurye Tycoon/Blender/Ayarlar sahnesi: yalnız kamera")]
        static void AyarlarSahnesiKamera()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_AYARLAR_SADECE", "kamera" } };
            Calistir("ayarlar_sahne.py", null);
        }

        /// <summary>Aynısının toon denemesi (Resources/UI/AyarlarToon/; önce "Ayarlar sahnesini üret (toon deneme)" bu bilgisayarda
        /// en az bir kez çalışmış olmalı: kademe eşikleri (toon_esik.json) ve tabanın ışık çizimi (toon_isik_taban.png) onun
        /// yazdığı dosyalardan; yoksa betik hiçbir dosyaya dokunmadan durur ve Blender günlüğüne HATA yazar).</summary>
        [MenuItem("Kurye Tycoon/Blender/Ayarlar sahnesi: yalnız kamera (toon deneme)")]
        static void AyarlarSahnesiKameraToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_AYARLAR_SADECE", "kamera" }, { "KURYE_AYARLAR_STIL", "toon" } };
            Calistir("ayarlar_sahne.py", null);
        }

        /// <summary>"Kayıtlı oyunlar" ekranının sahnesi (ana menü ve kurulumla aynı garajın bir köşesi: ahşap panoda üç klips pano =
        /// üç kayıt yuvası): Tools/Blender/kayitlar_sahne.py → Resources/UI/Kayitlar/sahne.png (1920×1080), yuva başına
        /// katman_yuva&lt;N&gt;_ana.png / katman_yuva&lt;N&gt;_ikincil.png (o yuvadaki kaydın şirket rengine boyanır) ve yerlesim.json
        /// (betik yazar: kâğıtların ve bantların resimdeki yeri). UiKayitlarSahne.cs gösterir; sahne.png yoksa bugünkü cam kartlı
        /// ekran. Malzemeler ana_menu_garaj.py / kurulum_sahne.py'den. Prefab adımı yok.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kayıtlar sahnesini üret")]
        static void KayitlarSahnesi() => Calistir("kayitlar_sahne.py", null);

        /// <summary>Kayıtlar sahnesinin yalnız yerleşimi (RENDER YOK, saniyeler): sahne kurulmaz, hiçbir resim yeniden çizilmez;
        /// Resources/UI/Kayitlar/yerlesim.json'un kâğıt / bant dikdörtgenleri ve güvenli alanı betikteki sabitlerden yeniden
        /// hesaplanır, katmanlar dizisi ve bant ışıkları aynı kalır (KURYE_KAYITLAR_SADECE=yerlesim). Klips panoların yeri ya da
        /// kamera değiştiyse bu yetmez: tam üretim gerekir.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kayıtlar sahnesi: yalnız yerleşim (render yok)")]
        static void KayitlarSahnesiYerlesim()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_KAYITLAR_SADECE", "yerlesim" } };
            Calistir("kayitlar_sahne.py", null);
        }

        /// <summary>Kayıtlar sahnesinin TOON denemesi (ana menü garajındaki toon görünüm: düz renk, dört sert ışık kademesi, lacivert-mor
        /// gölgeler, kademelenmiş desenler): aynı betik, aynı sahne, KURYE_KAYITLAR_STIL=toon ile. Çıktı AYRI klasöre yazılır:
        /// Resources/UI/KayitlarToon/ (dosya adları aynı: sahne.png, katman_yuva*_*.png, anahtar_*.png, yama_*.png, takvim_*.png,
        /// yerlesim.json); orijinal render'a (Resources/UI/Kayitlar/) dokunmaz. Oyunda toon garaj seçiliyken (Kurye Tycoon >
        /// Deneme: Fırça efekti > Garaj: toon render; AnaMenuGaraj.ToonEtkin) Kayıtlı oyunlar ekranı bu klasörden okur; klasör
        /// boşsa orijinal render'la (ama toon arayüzle) açılır. Ayar: ~/FoxCourier/hud_icons_final/kayitlar_sahne_toon/cfg.json.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kayıtlar sahnesini üret (toon deneme)")]
        static void KayitlarSahnesiToon()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_KAYITLAR_STIL", "toon" } };
            Calistir("kayitlar_sahne.py", null);
        }

        /// <summary>Kayıtlar sahnesinin yalnız kasket katmanı (KURYE_KAYITLAR_SADECE=sapka; birkaç dakika): sahne kurulur ama sahne.png,
        /// katmanlar ve anahtarlar YENİDEN ÇİZİLMEZ; yalnız kasketin çevresindeki dikdörtgen birkaç kez çizilir: sapka_arka.png
        /// (kasketsiz duvar) ve sapka_katman.png (kasket + gölgesi). yerlesim.json yeniden yazılır (canli &gt; sapka ve sigorta eklenir;
        /// katmanlar ve bant ışıkları diskten). Arayüz bunlarla kasketi askısında sallar (UiKayitlarDokunus.cs); yoksa kasket durur.
        /// Diskteki sahne.png bu betiğin tam üretimiyle aynı olmalı.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kayıtlar sahnesi: yalnız kasket katmanı")]
        static void KayitlarSahnesiSapka()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_KAYITLAR_SADECE", "sapka" } };
            Calistir("kayitlar_sahne.py", null);
        }

        /// <summary>Aynısı toon denemesi için (Resources/UI/KayitlarToon/; eşikler toon tam üretiminden: önce "Kayıtlar sahnesini üret
        /// (toon deneme)" en az bir kez çalışmış olmalı). Gölge kademeli değil, kasketin biçiminden küçük yumuşak lacivert gölge.</summary>
        [MenuItem("Kurye Tycoon/Blender/Kayıtlar sahnesi (toon deneme): yalnız kasket katmanı")]
        static void KayitlarSahnesiToonSapka()
        {
            ekOrtam = new System.Collections.Generic.Dictionary<string, string> { { "KURYE_KAYITLAR_STIL", "toon" }, { "KURYE_KAYITLAR_SADECE", "sapka" } };
            Calistir("kayitlar_sahne.py", null);
        }

        /// <summary>u202: ana menünün hareketli 3D sahnesi (AnaMenuKosu.cs) için yakın plan modeller: Tools/Blender/menu_kosu_modeller.py →
        /// Resources/MenuKosu/*.fbx (KuryeScooter, Bina_1..5, Bina_Park, Yol_A/B/Gecit, Araba_1..3, Donati_*) ve doku_*.png.
        /// FBX doğrudan Resources'tan yüklenir; prefab adımı yok. Modeller yoksa menü eski harita modelleriyle kurulur.</summary>
        [MenuItem("Kurye Tycoon/Blender/Ana menü sahnesinin modellerini üret (scooter, cepheler, yol)")]
        static void MenuKosuModelleri() => Calistir("menu_kosu_modeller.py", null);

        // u401: Blender çoktan kapandığı hâlde Mono'nun HasExited'i false dönerse ilerleme çubuğu sonsuza dek kalıyordu
        // (23.12: render 06:01'de bitti, çubuk 13:30'da hâlâ açıktı). İşlem kimliği artık yoksa bitmiş say.
        static bool SurecKayip()
        {
            try { var p = Process.GetProcessById(surec.Id); return p == null || p.HasExited; }
            catch (Exception) { return true; }
        }

        // u401: kod yeniden yüklenince izleme (surec, Izle) sıfırlanır ama açık kalan ilerleme çubuğunu kimse kapatmazdı.
        [InitializeOnLoadMethod]
        static void Yuklenince() { if (surec == null) EditorUtility.ClearProgressBar(); }

        [MenuItem("Kurye Tycoon/Blender/Takılı ilerleme çubuğunu kapat")]
        static void CubuguKapat()
        {
            EditorApplication.update -= Izle;
            try { if (surec != null && !surec.HasExited) Debug.LogWarning("Kurye Tycoon: Blender hâlâ çalışıyor görünüyordu; izleme bırakıldı (işlem kapatılmadı)."); }
            catch (Exception) { }
            surec = null;
            EditorUtility.ClearProgressBar();
            Debug.Log("Kurye Tycoon: Blender ilerleme çubuğu kapatıldı.");
        }

        [MenuItem("Kurye Tycoon/Blender/Blender yerini değiştir")]
        static void YerSec()
        {
            string y = Sec(Mac ? "Blender.app'i seçin" : "blender.exe dosyasını seçin");
            if (y != null) EditorPrefs.SetString(YolAnahtar, y);
        }

        static bool Mac => Application.platform == RuntimePlatform.OSXEditor;

        /// <summary>Dosya penceresinden Blender'ı seçtirir. Mac'te Blender bir .app paketi: "exe" süzgeciyle seçilemiyordu,
        /// "app" ile seçilir ve içindeki çalıştırılabilir dosyaya (Contents/MacOS/Blender) çevrilir.</summary>
        static string Sec(string baslik)
        {
            string y = EditorUtility.OpenFilePanel(baslik, Mac ? "/Applications" : "", Mac ? "app" : "exe");
            if (string.IsNullOrEmpty(y)) return null;
            if (y.EndsWith(".app", StringComparison.OrdinalIgnoreCase)) y = Path.Combine(y, "Contents/MacOS/Blender");
            if (File.Exists(y)) return y;
            Debug.LogError("Kurye Tycoon: seçilen yerde Blender yok: " + y);
            return null;
        }

        static string BlenderBul()
        {
            string kayitli = EditorPrefs.GetString(YolAnahtar, "");
            if (File.Exists(kayitli)) return kayitli;
            var adaylar = new[]
            {
                @"D:\steam\steamapps\common\Blender\blender.exe",
                @"D:\Steam\steamapps\common\Blender\blender.exe",
                @"D:\SteamLibrary\steamapps\common\Blender\blender.exe",
                @"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
                @"C:\Program Files\Steam\steamapps\common\Blender\blender.exe",
                "/Applications/Blender.app/Contents/MacOS/Blender",
            }.ToList();
            string ev = Environment.GetEnvironmentVariable("HOME");
            if (!string.IsNullOrEmpty(ev))
            {
                adaylar.Add(Path.Combine(ev, "Applications/Blender.app/Contents/MacOS/Blender"));
                adaylar.Add(Path.Combine(ev, "Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender"));
            }
            const string vakif = @"C:\Program Files\Blender Foundation";
            if (Directory.Exists(vakif))
                adaylar.InsertRange(0, Directory.GetDirectories(vakif).OrderByDescending(d => d).Select(d => Path.Combine(d, "blender.exe")));
            var bulunan = adaylar.FirstOrDefault(File.Exists);
            if (bulunan != null) { EditorPrefs.SetString(YolAnahtar, bulunan); return bulunan; }
            string secilen = Sec(Mac ? "Blender bulunamadı: Blender.app'i seçin" : "blender.exe bulunamadı: lütfen seçin");
            if (secilen != null) { EditorPrefs.SetString(YolAnahtar, secilen); return secilen; }
            EditorUtility.DisplayDialog("Blender",
                "Blender bulunamadı. blender.org'dan indirip kur (Mac'te Apple Silicon sürümü, Uygulamalar klasörüne), " +
                "bir kez normal aç, sonra menüyü tekrar çalıştır.", "Tamam");
            return null;
        }

        static void Calistir(string betik, string sonraki = "Kurye Tycoon/Blender Binalarını Prefab Yap") => Calistir(betik, sonraki, null);

        static void Calistir(string betik, string sonraki, string hudSadece)
        {
            if (surec != null && !surec.HasExited)
            {
                EditorUtility.DisplayDialog("Blender", "Blender zaten çalışıyor (" + betikAdi + "). Bitmesini bekleyin.", "Tamam");
                return;
            }
            string blender = BlenderBul();
            if (blender == null) return;
            string yol = Path.GetFullPath(Path.Combine(Application.dataPath, "KuryeTycoon/Tools/Blender", betik));
            if (!File.Exists(yol)) { Debug.LogError("Kurye Tycoon: betik yok: " + yol); return; }

            // Betik konsol için yazıldı (exec ile); arka planda da aynı şekilde çalıştır
            string sarici = Path.Combine(Path.GetTempPath(), "kurye_blender_" + Path.GetFileNameWithoutExtension(betik) + ".py");
            File.WriteAllText(sarici,
                "import sys, traceback\n" +
                "try:\n" +
                "    exec(open(r\"" + yol + "\", encoding=\"utf-8\").read())\n" +
                "except Exception:\n" +
                "    traceback.print_exc()\n" +
                "    sys.exit(1)\n");

            cikti.Clear();
            betikAdi = betik;
            sonrakiMenu = sonraki;
            var bilgi = new ProcessStartInfo(blender, "-b --factory-startup -P \"" + sarici + "\"")
            {
                UseShellExecute = false,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                CreateNoWindow = true,
            };
            // Betik çıktı klasörünü buradan bulur (sarıcıyla çalıştığı için kendi yerini bilemez)
            bilgi.EnvironmentVariables["KURYE_TYCOON_KOK"] = Path.GetFullPath(Path.Combine(Application.dataPath, "KuryeTycoon"));
            // u177: hud_simgeler.py yalnız bu simgeleri çizsin (virgülle; ör. "kasa")
            if (!string.IsNullOrEmpty(hudSadece)) bilgi.EnvironmentVariables["KURYE_HUD_SADECE"] = hudSadece;
            // u206: çağıranın verdiği ek ortam değişkenleri (ör. KURYE_KUTU_ONIZLEME); bir kez kullanılır
            if (ekOrtam != null) foreach (var kv in ekOrtam) bilgi.EnvironmentVariables[kv.Key] = kv.Value;
            ekOrtam = null;
            surec = new Process { StartInfo = bilgi, EnableRaisingEvents = true };
            surec.OutputDataReceived += (s, e) => { if (e.Data != null) lock (cikti) cikti.AppendLine(e.Data); };
            surec.ErrorDataReceived += (s, e) => { if (e.Data != null) lock (cikti) cikti.AppendLine(e.Data); };
            surec.Start();
            surec.BeginOutputReadLine();
            surec.BeginErrorReadLine();
            Debug.Log("Kurye Tycoon: Blender arka planda çalışıyor: " + betik + " (" + blender + ")");
            EditorApplication.update += Izle;
        }

        static void Izle()
        {
            if (surec == null) { EditorApplication.update -= Izle; return; }
            if (!surec.HasExited && !SurecKayip())
            {
                EditorUtility.DisplayProgressBar("Blender", betikAdi + " çalışıyor... (bu birkaç dakika sürebilir)", 0.5f);
                return;
            }
            EditorApplication.update -= Izle;
            EditorUtility.ClearProgressBar();
            int kod = surec.ExitCode;
            surec.WaitForExit();
            string metin;
            lock (cikti) metin = cikti.ToString();
            surec = null;
            try
            {
                string logKlasor = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Logs"));
                Directory.CreateDirectory(logKlasor);
                File.WriteAllText(Path.Combine(logKlasor, "blender_son.txt"), metin);
            }
            catch (Exception) { }
            string son = string.Join("\n", metin.Split('\n').Reverse().Take(25).Reverse());
            if (kod != 0 || metin.Contains("Traceback (most recent call last)"))
            {
                Debug.LogError("Kurye Tycoon: Blender hata verdi (" + betikAdi + "):\n" + metin);
                EditorUtility.DisplayDialog("Blender", "Blender hata verdi. Ayrıntı Console'da.\n\n" + son, "Tamam");
                return;
            }
            Debug.Log("Kurye Tycoon: Blender bitti (" + betikAdi + "):\n" + son);
            AssetDatabase.Refresh();
            if (!string.IsNullOrEmpty(sonrakiMenu)) EditorApplication.ExecuteMenuItem(sonrakiMenu);
        }
    }
}
