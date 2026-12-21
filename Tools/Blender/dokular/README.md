# Blender dokuları

Blender betiklerinin kullandığı hazır görüntü dokuları (Unity oyunda kullanmaz; yalnız render).

| Dosya | Kaynak | Kullanan |
|---|---|---|
| `dunya_2048.jpg` | NASA Visible Earth, "Blue Marble: Land Surface, Shallow Water, and Shaded Topography" (2048 × 1024, eşdikdörtgen; NASA kamu malı) — `https://eoimages.gsfc.nasa.gov/images/imagerecords/57000/57752/land_shallow_topo_2048.jpg` | `ayarlar_sahne.py` (Ayarlar sahnesindeki masa küresi) |

`dunya_2048.jpg` yoksa `ayarlar_sahne.py` Blender'da çalışırken onu yalnız yukarıdaki https adresinden indirip buraya yazar
(30 sn zaman aşımı, 20 MB sınır, JPEG imzası denetlenir). İndirilemezse log'a UYARI yazar ve küre eski çizimiyle çizilir.
İndirilen dosyayı `.meta`'sıyla (Unity üretir) commit'le: sonraki üretimler internetsiz de aynı dokuyu kullanır.
