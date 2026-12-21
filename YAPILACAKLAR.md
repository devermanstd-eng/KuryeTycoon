# Yapılacaklar: deneme dalı (`denizhan/yeni-gorunum`)

Son durum: 21 Aralık 2026, kod sürümü **u326**. Dal `main`'in (5dc4e989) 60 commit ilerisinde, gerisinde değil.
Ne yapıldığı `KURULUM.md`'de (u279–u326 satırları) ve commit mesajlarında yazılı.

## Görev dağılımı (Erman'la anlaşıldı)
- **Erman:** bütün arayüz (`Scripts/UI`, `Resources/UI`). Milki Delivery tarzında "tatlı" bir görünüme geçiyor.
  Bu daldaki arayüz işini temel alıp almayacağına o karar verecek.
- **Denizhan:** oyunun içi (`Scripts/World`, gölgelendiriciler, harita, kamera, kurye hareketi, M2 performansı).
- Aynı dalda ikisi birden çalışmaz: herkes `main`'den kendi dalını açar, PR ile birleşir.

## 1. Harita ve performansı ayrı PR yap (ilk iş)
Dalda arayüz ve dünya işleri karışık. Dünya kısmını `main`'den açılan yeni bir dala (`denizhan/harita`) taşı:
- **Dünya dosyaları:** `Scripts/World/*`, `Scripts/World/Atolye/*`, `Resources/Gorsel/*.shader`, `Resources/Atolye/*`,
  `Tools/Blender/pastel_parcalar.py`, `Scripts/Couriers/Courier.cs` + `CourierManager.cs` (kısa ad önbelleği),
  `Scripts/Data/*` (marka dükkânlar), `Editor/GorselKontrol.cs`, `Editor/GorselProfilOlcumu.cs`, `Editor/PerformansOlcumu.cs`.
- **Dikkat, arayüze bağlı yerler:** yeni görünümün ayar düğmeleri `Scripts/UI` içinde; kendi filonun haritada
  vurgulanması `UiHaritaEtiketleri.cs`'te; `Editor/KaliteTuru.cs` + `Scripts/UI/KaliteTuruUI.cs` arayüz tarafını kullanıyor.
  Bunları ya dünya PR'ına küçük parçalar hâlinde al ya da arayüz dalında bırak.
- Yeni dalı Unity'de derle (Console temiz), Play'de haritaya bak, sonra PR aç. PR açıklaması Türkçe, önce/sonra görselli.

## 2. Performans (M2)
Yapıldı: kısa ad önbelleği, ekran dışı etiketler (u321); yakın çekimde fırça 49 → 25 örnek, ot gölgesi yalnız yakında,
PlayerPrefs önbellekleri (u323). **Ölçülmedi:** önce Unity öndeyken *Kurye Tycoon > Performans Ölçümü*, asıl ölçüm Mac build'inde.
Kalan (denetimdeki sıra):
1. YeniGorunum fırça + bitiriş geçişi ekranın tam çözünürlüğünde çiziliyor: ölçekli çözünürlükte çiz.
2. Yeni görünümde kalite hep "Yüksek" sayılıyor (Otomatik / Düşük / Orta etkisiz): kademeli düşürme ekle.
3. SSAO yüksek ve küçültmesiz, yumuşak gölge yüksek (4096): M2 tabanında düşür.
4. Gelişim ağacı tam ekranken şehir arkada boşuna çiziliyor.
5. `Hava3D` bulut başına her kare `Darken`; parçacıklar örneklemesiz.
6. `CharacterVisuals` her kare `GetComponentInChildren` / `Find`; `GameUI.HandleMapMouse` her IMGUI olayında; `UiBildirim` her karede regex.

## 3. Harita
- Yakın çekimde zemin düz bej: derz / döşeme deseni (`OrganikZemin.cs`).
- Kilitli bölgeler başta çok soluk (`CityMap.LockedTint`): biraz renk kalsın.
- Gece uzak görünümde şehir ışığı yok.

## 4. Ses (seçim bekliyor)
- Üstüne gelme sesi: 4 aday dinlendi (kâğıt, ahşap, yumuşak pop, hava), seçilmedi. Ya da Kenney "Interface Sounds" (CC0).
  Dosya `Resources/Ses/Efekt/Ustunde.wav` olarak konursa koddan üretilen sesin yerine çalar.
- Müzik: koddan üretilen müzik yerine insan yapımı bir paket (ör. Lufus "Cozy Casual", itch.io). Dosyalar
  `Resources/Ses/Muzik/` altına; gece parçaları için `Muzik.cs`'teki seçim kuralına bak.

## Çalışma kuralları (hatırlatma)
- `CLAUDE.md` geçerli: `main`'e doğrudan commit yok, her kod değişikliğinde `CodeVersion` artar, `KURULUM.md` güncellenir.
- Unity'nin kendiliğinden değiştirdiği `.mat` / `.meta` / `KuryeURP.asset` (Play açıkken) commit'lenmez.
- İstekleri küçük tut: tek alan, tek hedef; her adımdan sonra Unity'de bak.
