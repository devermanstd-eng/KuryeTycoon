using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Hedef şehir (u401, <see cref="HedefSehir"/>): hazır yerleşimi (bina, ağaç, park etmiş araç, lamba) şehre koyar. Dükkânların ve
    /// merkez ofisin satırına ayrılan arsalardaki binalar atlanır (oraya kendi binaları kurulmuştur).
    /// </summary>
    public partial class City3D
    {
        /// <summary>Kurulan hedef yapının zeminden ek yüksekliği (kare); AddPrefabIc okur.</summary>
        float hedefEk;

        void HedefYerlestir(bool[] dolu)
        {
            int konan = 0, atlanan = 0;
            foreach (var y in HedefSehir.Yerler)
            {
                bool dukkan = false;
                if (y.arsa0 >= 0)
                    for (int j = y.arsa0; j <= y.arsa1 && j < dolu.Length; j++) if (dolu[j]) { dukkan = true; break; }
                if (dukkan) { atlanan++; continue; }
                var s = HedefSehir.Al(y.sablon);
                if (s == null) continue;
                // tx −1: kırdaki yapı (köy, çiftlik), merkez ofisin karesine bağlı (kilitli semt gibi solmaz)
                var kare = y.tx < 0 ? CityMap.I.HQTile : new Vector2Int(y.tx, y.ty);
                // ön yüzün ortası (x, y); yeniOlcu: ölçek 1 = 14 m kare, yüz açısı aci − 90
                bool bina = y.arsa0 >= 0;
                hedefEk = y.ek;          // u406: yamaçta yapının tabanı (gömülmesin)
                AddPrefab(s, kare, y.olcek, y.aci - 90f, null, new Vector2(y.x - kare.x, y.y - kare.y), 0f, bina, true, true);
                hedefEk = 0f;
                konan++;
            }
            Debug.Log($"Kurye Tycoon · hedef şehir: {konan} nesne kondu, {atlanan} bina dükkân / merkez ofis arsasında olduğu için atlandı");
        }
    }
}
