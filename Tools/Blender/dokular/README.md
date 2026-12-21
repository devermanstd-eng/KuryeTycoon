# Blender dokuları

Blender betiklerinin kullandığı hazır görüntü dokuları (Unity oyunda kullanmaz; yalnız render).

| Dosya | Kaynak | Kullanan |
|---|---|---|
| `dunya_2048.png` | NASA Scientific Visualization Studio, "Blue Marble – A Seamless Image Mosaic of the Earth" (2048 × 1024, eşdikdörtgen; NASA kamu malı) — `https://assets.science.nasa.gov/dynamicimage/assets/science/cds/svs/a000000/a002900/a002915/bluemarble-2048.png` (eski adres: `https://svs.gsfc.nasa.gov/vis/a000000/a002900/a002915/bluemarble-2048.png`) | `ayarlar_sahne.py` (Ayarlar sahnesindeki masa küresi) |

Doku yoksa `ayarlar_sahne.py` Blender'da çalışırken `AYS_DUNYA_KAYNAKLAR`'daki adresleri sırayla dener (NASA SVS PNG,
Wikimedia Commons'taki NASA "Land shallow topo" 1920 px, eski NASA Visible Earth JPG) ve ilk inen dosyayı buraya
`dunya_2048.png` / `.jpg` olarak yazar (30 sn zaman aşımı, 20 MB sınır, PNG / JPEG imzası denetlenir). Hiçbiri inmezse
log'a UYARI yazar ve küre eski çizimiyle çizilir. Dosya `.meta`'sıyla repoda: sonraki üretimler internetsiz de aynı dokuyu kullanır.
