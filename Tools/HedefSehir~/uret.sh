#!/bin/sh
# Resources/YeniSehir/hedef_sehir.bytes'ı yeniden üretir (g++ ve python3 yeter; ~10 sn). Önizleme: ./uret.sh resim 835 700 300 47
set -e
cd "$(dirname "$0")"; G="${TMPDIR:-/tmp}/hedef_sehir"; mkdir -p "$G"
python3 veri.py ../.. "$G/veri.txt"
sed 's/inout float/inout_float/' ../../Resources/Gorsel/HedefToon.hlsl > "$G/hedeftoon_cpp.inc"
sed 's/inout float/inout_float/' ../../Resources/Gorsel/HedefDetay.hlsl > "$G/hedefdetay_cpp.inc"
g++ -O3 -march=native -ffast-math -fopenmp -DHLSL -I"$G" -I. -w render.cpp uret.cpp -o "$G/uret"
if [ "$1" = resim ]; then TX=$2 TZ=$3 DI=$4 PI=$5 "$G/uret" "$G/veri.txt" - "$G/resim.ppm"; echo "$G/resim.ppm"; exit; fi
"$G/uret" "$G/veri.txt" "$G/h.ham"
python3 bol.py "$G/h.ham" ../../Resources/YeniSehir   # sıkıştırır; 9 MB'tan büyükse _2, _3 … parçalarına böler
cp "$G/h.ham.merkez" ../../Resources/YeniSehir/hedef_merkez.json
gzip -9 -n -c "$G/h.ham.yol" > ../../Resources/YeniSehir/hedef_yol.bytes
cp "$G/h.ham.reklam" ../../Resources/YeniSehir/hedef_reklam.bytes
ls -la ../../Resources/YeniSehir/hedef_*.bytes
