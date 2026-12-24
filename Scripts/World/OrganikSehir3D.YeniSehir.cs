using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u362 (C4-3): yeni şehrin yolları ve kaldırımları (Resources/YeniSehir/oyun.json çokgenleri; kaynağı yerlesim.json > seritler).
    /// Yalnız yüzeyler: taşıt yolu, kaldırım, kavşak, kavşak köşesi kaldırımı, mews küp taş yüzeyi. Bordür, çizgi, zebra, köprü
    /// korkuluğu C4-4 / C4-5'te. Katman sırası (yukarı −Z): kaldırım &lt; kavşak köşesi kaldırımı &lt; mews &lt; taşıt yolu &lt; kavşak.
    /// Çokgenler Python'da (c4_oyun.py) kendini kesmeyen halkalara bölünmüş ve bu dosyadaki Poligon kuralıyla sınanmıştır.
    /// Malzemeler eski yol ağınınkiler (aynı ad: ıslaklık, garaj stili aynen çalışır).
    /// </summary>
    public static partial class OrganikSehir3D
    {
        const float ZYeniKose = -0.0034f, ZYeniMews = -0.0058f, ZYeniKavsak = -0.0064f;

        static void YeniYollar(Transform parent, List<GameObject> sonuc)
        {
            if (HedefSehir.YolVar) { HedefYollar(parent, sonuc); return; }      // u412
            var v = YeniSehir.V;
            if (v == null) return;
            var kal = new MeshKurucu();
            var asf = new MeshKurucu();
            var ara = new MeshKurucu();
            var p = new List<Vector2>(64);
            int n = v.cokgen_tur.Length;
            yatakYok = HedefSehir.Acik;   // u401
            for (int c = 0; c < n; c++)
            {
                p.Clear();
                for (int i = v.cokgen_bas[c]; i < v.cokgen_bas[c + 1]; i++) p.Add(new Vector2(v.cokgen_xy[2 * i], v.cokgen_xy[2 * i + 1]));
                switch (v.cokgen_tur[c])
                {
                    case YeniSehir.KatKaldirim: Poligon(kal, p, ZKaldirim); break;
                    case YeniSehir.KatKose: Poligon(kal, p, ZYeniKose); break;
                    case YeniSehir.KatTasit: Poligon(asf, p, ZAsfalt); break;
                    case YeniSehir.KatMews: Poligon(ara, p, ZYeniMews); break;
                    case YeniSehir.KatKavsak: Poligon(asf, p, ZYeniKavsak); break;
                }
            }
            yatakYok = false;
            if (kal.v.Count > 0) sonuc.Add(Nesne(Dil.L("Kaldırımlar (yeni şehir)"), parent, kal, Malzeme("OrganikKaldirim", KaldirimRenk)));
            if (asf.v.Count > 0) sonuc.Add(Nesne(Dil.L("Yollar (yeni şehir)"), parent, asf, Malzeme("OrganikAsfalt", AsfaltRenk)));
            if (ara.v.Count > 0) sonuc.Add(Nesne(Dil.L("Ara sokaklar (yeni şehir)"), parent, ara, Malzeme("OrganikArnavut", ArnavutRenk)));
            City3D.Bolum(Dil.L("yeni şehir yolları"));
        }

        const float ZKirBanket = -0.0024f;

        /// <summary>
        /// u412: hedef şehirde bütün yol yüzeyleri (şehir ve kır) üreticiden (hedef_yol.bytes). Asfalt, kaldırım ve bordür aynı uzaklık
        /// alanından çıktığı için kavşakta açık bordür ucu, yola giren kaldırım, üst üste binen yüzey kalmaz. Tools/HedefSehir~/yolag.h.
        /// </summary>
        static void HedefYollar(Transform parent, List<GameObject> sonuc)
        {
            void Yuzey(string ad, string malzeme, Color renk, params (int no, float z)[] katlar)
            {
                var m = new MeshKurucu();
                foreach (var (no, z) in katlar)
                {
                    var y = HedefSehir.Yol(no);
                    int k = m.v.Count;
                    foreach (var p in y.v) m.v.Add(V(p, z));
                    foreach (int i in y.t) m.t.Add(k + i);
                }
                if (m.v.Count > 0) sonuc.Add(Nesne(Dil.L(ad), parent, m, Malzeme(malzeme, renk)));
            }
            Yuzey("Kaldırımlar (yeni şehir)", "OrganikKaldirim", KaldirimRenk, (HedefSehir.YolKaldirim, ZKaldirim));
            Yuzey("Yollar (yeni şehir)", "OrganikAsfalt", AsfaltRenk, (HedefSehir.YolAsfalt, ZAsfalt), (HedefSehir.YolKirAsfalt, ZAsfalt));
            Yuzey("Ara sokaklar (yeni şehir)", "OrganikArnavut", ArnavutRenk, (HedefSehir.YolKupTas, ZYeniMews));
            Yuzey("Kır yolu banketi (organik)", "OrganikYolKenari", YolKenariRenk, (HedefSehir.YolBanket, ZKirBanket));
            Yuzey("Köy yolları (organik)", "OrganikCakil", CakilRenk, (HedefSehir.YolCakil, ZAsfalt + 0.0005f));
            Yuzey("Yol çizgileri (organik)", "OrganikCizgi", CizgiRenk, (HedefSehir.YolKirCizgi, ZCizgi));
            City3D.Bolum(Dil.L("yeni şehir yolları"));
        }
    }
}
