# Kurye Tycoon: Claude için çalışma kuralları

Bu repo bir Unity projesinin `Assets/KuryeTycoon` klasörüdür (Unity 6000.6.9f1, URP). Sahne dosyası yok; oyun
`RuntimeInitializeOnLoadMethod` ile kendini kurar. İnsanlar için kurallar `KATKI.md`'de, buradakiler onlara ek.
Ekipte birden fazla kişi kendi Claude'uyla çalışıyor; bu kurallar kimsenin işi diğerininkini ezmesin diye var.

## Ne zaman sorulur
- **Sor:** `main`'e giden her şey (PR açmak dahil), push, dosya ya da dal silmek, başkasının dalına dokunmak,
  10 MB'tan büyük dosya eklemek, denge değerini değiştirmek.
- **Sorma, yap:** kendi dalında kod yazmak, derlemek, commit'lemek, dosya okumak, test çalıştırmak.
- Kullanıcı bir kısmı beğenmediğinde yalnız o kısmı değiştir; beğenilen kısımları geri alma.

## Git
- **`main`'e asla doğrudan commit ya da push yapma.** Güncel `main`'den yeni dal aç (`<isim>/<konu>`, ör.
  `erman/sokak-donatilari`), commit'le, push'la, PR aç. Merge'ü bir insan yapar.
- Force push yok; başkasının dalını yeniden yazma.
- PR açmadan önce `main` ile çakışma var mı bak; varsa kendi dalında çöz.
- Sadece işle ilgili dosyaları commit'le. `Modeller/Malzemeler/*.mat`'ta yalnızca sayı yuvarlaması (`_Color`
  ondalıkları) değişmişse bu Unity'nin yeniden kaydetme gürültüsüdür, commit'leme.
- Commit mesajı ve PR açıklaması Türkçe: ne değişti, neden; denge değeri değiştiyse eski → yeni.
- Büyük ikili dosya yok: Git LFS kullanılmıyor (ikili dosyalar toplam ~50 MB). 10 MB'tan büyük bir dosya (ses, video,
  doku) eklemeden önce ekibe sor; `.gitattributes` ikili türleri işaretler, yeni türü oraya ekle.
- Unity'nin kendiliğinden değiştirdiği dosyaları (ör. `.mat` sayı yuvarlaması) başkasının işiyle aynı PR'a katma.

## Her değişiklikte
1. **`.meta`**: her yeni dosya ve klasörün `.meta`'sı commit'te olsun. Unity dışında oluşturduysan yeni GUID'li
   bir `.meta` yaz (`.cs` → `MonoImporter`, `.md` / `.txt` → `TextScriptImporter`, `.py` / `.sh` / klasör →
   `DefaultImporter`). Var olan GUID'leri asla değiştirme.
2. **`Scripts/Core/DebugReport.cs` → `CodeVersion`**: kod değiştiyse artır: `"YYYY-MM-DD uN (kısa açıklama)"`,
   N bir öncekinin bir fazlası. Hata raporları ve test özetleri hangi kodla oynandığını buradan bilir.
   Dallar paralel ilerlediği için numaralar çakışabilir: PR açmadan önce `main`'i dalına al ve `CodeVersion`'ı
   `main`'deki son numaranın bir fazlası yap (eski commit'lerin numaralarına dokunma).
3. **`KURULUM.md`**: ilgili yeri güncelle (yeni sistem → "Oyunda neler var" tablosuna satır; yeni menü ya da
   komut → nasıl çalıştırılır).
4. **Unity'de derleyip denemediysen** PR açıklamasına açıkça **"Unity'de derlenmedi"** yaz ve kısa bir kontrol
   listesi ekle (Console temiz mi, değişen ekranda neye bakılacak).

## Kod
- Tanımlar, yorumlar ve oyun metinleri Türkçe (mevcut kod gibi).
- Arayüz **UI Toolkit** ile yazılır (`Scripts/UI/Arayuz`, görünüm `Resources/UI/Arayuz/Kurye.uss`).
  **OnGUI'ye yeni çizim ekleme.** Metin ağırlıklı pencereler `UiYazici` ile; renkler `U` paletinden.
  Satır içi stil USS'i ezer.
- Oyun durumunu tutan yeni alan kayda girmeli: `KATKI.md` > Kayıt sistemi.
- Sahneye bir şey yazma; ayarlar `Resources` altındaki dosyalarda (ör. `Resources/Gorsel/Atmosfer.asset`).

## Denge ve Blender
- Denge değerini değiştiren PR, toplu testin önce/sonra sonucunu açıklamada verir. Denge bandı ve toplu test
  komutları: `KATKI.md` > Denge doğrulama.
- Blender modeli üretirken: `KATKI.md` > Blender modelleri.
