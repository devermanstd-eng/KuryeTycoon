#!/bin/bash
# Saatin gökyüzü katmanlarını çizer (ham/), sonra paket.py PNG'leri yazar.   bash hepsi.sh ../../Resources/UI/Ikonlar/Krem/Saat   (g++, libpng, numpy, scipy, Pillow)
H="$(realpath -m "${1:-.}")"; cd "$(dirname "$0")"; mkdir -p ham
[ -x hacim ] || g++ -O3 -march=native -ffast-math -fopenmp -w hacim.cpp -o hacim
[ -x parca ] || g++ -O3 -march=native -ffast-math -fopenmp -w parca.cpp -o parca -lpng -lz
./parca ay 144 3; ./hacim D 60 2.5; ./hacim T 100 2.5; ./hacim A 200 2.5; ./hacim B 200 2.5; ./hacim C 200 2.5
./parca yigin 100 2.5; ./parca cerceve 225 2.5
[ -z "$1" ] || python3 paket.py "$H"; echo TAMAM
