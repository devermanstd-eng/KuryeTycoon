using System.Collections.Generic;

namespace KuryeTycoon
{
    /// <summary>
    /// u124: arsanın zemini ve kenarları (parsel düzeni). Bina Atölyesi tasarımının boş hücrelerini binanın taban planına,
    /// kapısının yerine ve binanın türüne göre gerçekçi döşer:
    ///  • Bahçeli ev: ön bahçe çimi, sokaktan kapıya taş basamaklı yol, yanda beton garaj yolu (çoğu zaman önünde araba),
    ///    arka kapıda veranda ya da taş teras, çiçek tarhı; önde çit bitkisi / beyaz ahşap çit / alçak taş duvar, yanda ve arkada çit.
    ///  • Villa: çakıllı araba yolu, taş teras, önde tuğla bahçe duvarı ve kapıları, yan ve arkada çit bitkisi.
    ///  • Sıra ev / apartman: önde tuğla döşeli giriş ve demir korkuluk, arkada küçük avlu ve bahçe, araları tuğla duvar.
    ///  • Dükkân: önde kaldırımla birleşen taş plaka, arkada servis betonu ve çöp kutusu.
    ///  • Ofis: önde taş plaza, babalar, çiçek tarhı; yanda ve arkada çizgili otopark (arabalar), bordür.
    ///  • AVM: önde plaza, geri kalan her yer otopark. Sanayi: beton saha, kamyon yolu, tel örgü.
    ///  • Kampüs: çim, kapıya taş yol.
    /// Kır binaları (köy, çiftlik, ücra), park ve elle döşenmiş arsalar ("arsa_" süsü olan tasarımlar) otomatik düzen almaz.
    /// Tasarımın <see cref="BinaTasarimi.parsel"/> alanı düzeni seçer ("" otomatik, "yok" hiç). Saf hesap: arka plan iş
    /// parçacığında da çalışır (Unity nesnesine dokunmaz); aynı tasarım hep aynı düzeni verir.
    /// Hücre 2,8 m, arsa 5 × 5 (14 m), y = 0 sokak tarafı; süs konumları metre, arsanın ortası 0, sokak −y.
    /// </summary>
    public static class ParselDuzeni
    {
        const int N = 5;
        const float H = 2.8f;
        const float Kenar = 6.72f;     // kenar çitinin çizgisi (arsanın dış kenarından biraz içeride: komşu arsanın çitiyle üst üste binmesin)

        public static readonly string[] Turler = { "", "yok", "bahce", "villa", "teras", "dukkan", "ofis", "avm", "sanayi", "kampus" };
        public static readonly string[] Etiketler = { Dil.L("Otomatik (bölgeye ve türe göre)"), Dil.L("Yok (arsa çıplak)"), Dil.L("Bahçeli ev"), Dil.L("Villa"), Dil.L("Sıra ev / apartman"),
                                                      Dil.L("Dükkân"), Dil.L("Ofis"), "AVM", Dil.L("Sanayi"), Dil.L("Kampüs") };

        static readonly HashSet<string> KirBolge = new HashSet<string> { "koy", "c_ev", "c_ahir", "c_ambar", "c_sundurma", "ciftlik", "park", "ucra" };
        // üstüne ağaç / çalı / süs konmayan zeminler (yol, otopark, veranda)
        static readonly HashSet<string> SertZemin = new HashSet<string> { "arsa_patika", "arsa_giris", "arsa_otopark", "arsa_asfalt", "arsa_cakil", "arsa_veranda" };

        /// <summary>Uzak görünümde (LOD2) hücrenin tek renkli zemini için: parça → malzeme adı.</summary>
        public static readonly Dictionary<string, string> UzakRenk = new Dictionary<string, string>
        {
            { "arsa_cim", "Pastel_Cim_Iz_8cc46a" }, { "arsa_patika", "Pastel_Cim_Iz_9cc67e" }, { "arsa_bahce", "Pastel_Cim_Iz_8cc46a" },
            { "arsa_giris", "Pastel_Beton_Iz_d2cfc7" }, { "arsa_tugla", "Pastel_TuglaZemin_Iz_b9775a" }, { "arsa_tas", "Pastel_Meydan_Iz_cfcbc1" },
            { "arsa_beton", "Pastel_Beton_Iz_c7c4bc" }, { "arsa_otopark", "Pastel_AsfaltZemin_Iz_6d7075" }, { "arsa_asfalt", "Pastel_AsfaltZemin_Iz_6d7075" },
            { "arsa_veranda", "Pastel_Ahsap_Iz_b78d64" }, { "arsa_cakil", "Pastel_Cakil_Iz_ddd4c2" }, { "arsa_avlu", "Pastel_Meydan_Iz_ddd2bf" },
        };

        /// <summary>Tasarımın kullanacağı düzen ("yok" dahil).</summary>
        public static string Duzen(BinaTasarimi t)
        {
            if (t == null || t.bloklar == null || t.bloklar.Count == 0) return "yok";
            if (!string.IsNullOrEmpty(t.parsel)) return System.Array.IndexOf(Turler, t.parsel) > 0 ? t.parsel : "yok";
            if (KirBolge.Contains(t.bolge ?? "")) return "yok";
            if (t.susler != null)
                foreach (var s in t.susler)
                    if (s.ad != null && s.ad.StartsWith("arsa_")) return "yok";   // elle döşenmiş arsa
            bool dukkan = t.dukkan || (!string.IsNullOrEmpty(t.tur) && t.tur != "konut");
            switch (t.bolge)
            {
                case "ev": case "banliyo": return dukkan ? "dukkan" : "bahce";
                case "villa": return "villa";
                case "kule": return dukkan ? "dukkan" : "ofis";
                case "avm": return "avm";
                case "sanayi": return "sanayi";
                case "kampus": return "kampus";
                default: return dukkan ? "dukkan" : "teras";                   // eski şehir, karma
            }
        }

        static float M(int i) => (i - (N - 1) * 0.5f) * H;

        static BinaTasarimi.Sus Sus(string ad, float x, float y, float aci = 0f, int renk = 0) =>
            new BinaTasarimi.Sus { ad = ad, x = x, y = y, aci = aci, olcek = 1f, renk = renk };

        static uint Fnv(string s)
        {
            uint h = 2166136261;
            if (s != null) foreach (char c in s) { h ^= c; h *= 16777619; }
            return h;
        }

        /// <summary>
        /// Tasarımın süsleri + parsel düzeninin ürettikleri (düzen yoksa tasarımın kendi listesi). kapiX / kapiY: binanın ana kapısının
        /// hücresi (AtolyeKurucu yerleşiminden; yoksa kapiVar false).
        /// </summary>
        public static List<BinaTasarimi.Sus> Susler(BinaTasarimi t, bool kapiVar, int kapiX, int kapiY)
        {
            var eski = t?.susler ?? new List<BinaTasarimi.Sus>();
            string duzen = Duzen(t);
            if (duzen == "yok") return eski;

            var rnd = new System.Random((int)(Fnv(t.ad) ^ (uint)(t.tohum * 7919)));
            // modül (sıra ev şeridi): yalnız kendi sütunları. Ad: s_<bölge>_m<x0><genişlik>_<n>
            int c0 = 0, c1 = N - 1;
            bool modul = false;
            string ad = t.ad ?? "";
            int mi = ad.IndexOf("_m", System.StringComparison.Ordinal);
            if (mi >= 0 && mi + 4 < ad.Length && char.IsDigit(ad[mi + 2]) && char.IsDigit(ad[mi + 3]) && ad[mi + 4] == '_')
            {
                c0 = ad[mi + 2] - '0';
                c1 = System.Math.Min(N - 1, c0 + (ad[mi + 3] - '0') - 1);
                modul = true;
            }

            var dolu = new bool[N, N];
            foreach (var b in t.bloklar)
                if (b.k == 0 && b.x >= 0 && b.x < N && b.y >= 0 && b.y < N) dolu[b.x, b.y] = true;
            // elle konmuş arsa süsü olan hücreler (düzen elle seçildiyse) olduğu gibi kalır
            foreach (var s in eski)
                if (s.ad != null && s.ad.StartsWith("arsa_"))
                {
                    int x = (int)System.Math.Round(s.x / H + 2f), y = (int)System.Math.Round(s.y / H + 2f);
                    if (x >= 0 && x < N && y >= 0 && y < N) dolu[x, y] = true;
                }
            var fy = new int[N];
            var ly = new int[N];
            for (int x = 0; x < N; x++)
            {
                fy[x] = N; ly[x] = -1;
                for (int y = 0; y < N; y++) if (dolu[x, y]) { if (fy[x] == N) fy[x] = y; ly[x] = y; }
            }
            if (!kapiVar || kapiX < c0 || kapiX > c1) { kapiX = (c0 + c1) / 2; kapiY = fy[kapiX] < N ? fy[kapiX] : 0; }

            var z = new string[N, N];
            var ek = new List<BinaTasarimi.Sus>();
            bool Bos(int x, int y) => x >= c0 && x <= c1 && y >= 0 && y < N && !dolu[x, y] && z[x, y] == null;
            void Kenarla(string p, char yan, int i)
            {
                if (string.IsNullOrEmpty(p)) return;
                switch (yan)
                {
                    case 'o': ek.Add(Sus(p, M(i), -Kenar, 0f)); break;
                    case 's': ek.Add(Sus(p, c0 == 0 ? -Kenar : M(c0) - H * 0.5f + 0.1f, M(i), -90f)); break;      // şeridin sol kenarı
                    case 'a': ek.Add(Sus(p, c1 == N - 1 ? Kenar : M(c1) + H * 0.5f - 0.1f, M(i), 90f)); break;
                    default: ek.Add(Sus(p, M(i), Kenar, 180f)); break;
                }
            }
            int Araba() => 1 + rnd.Next(6);

            // ön bahçesi / önü olan sütunlarda kapının önündeki yol hep açık
            bool onBos = kapiY > 0 && Bos(kapiX, 0);

            switch (duzen)
            {
                case "bahce":
                case "villa":
                {
                    bool villa = duzen == "villa";
                    // garaj yolu: kapı sütunu olmayan kenar sütunda, sokaktan en az iki hücre boş
                    int gx = -1, gd = 0;
                    if (c1 - c0 >= 2)
                        foreach (int sx in rnd.Next(2) == 0 ? new[] { c0, c1 } : new[] { c1, c0 })
                        {
                            if (sx == kapiX) continue;
                            int d = 0;
                            while (d < N && Bos(sx, d)) d++;
                            if (d >= 2 && d > gd) { gx = sx; gd = d; }
                        }
                    if (gx >= 0 && (villa || rnd.NextDouble() < 0.8))
                    {
                        int boy = System.Math.Min(gd, villa ? N : 3);
                        for (int y = 0; y < boy; y++) z[gx, y] = villa ? "arsa_cakil" : "arsa_giris";
                        if (rnd.NextDouble() < (villa ? 0.85 : 0.6)) ek.Add(Sus("park_araba_" + Araba(), M(gx), (M(0) + M(1)) * 0.5f));
                    }
                    else gx = -1;
                    // kapıya giden yol
                    if (onBos) for (int y = 0; y < kapiY; y++) if (Bos(kapiX, y)) z[kapiX, y] = villa ? "arsa_tas" : "arsa_patika";
                    // arka kapı: veranda / taş teras
                    int ay = ly[kapiX] + 1;
                    if (ly[kapiX] >= 0 && Bos(kapiX, ay) && rnd.NextDouble() < (villa ? 0.8 : 0.5))
                        z[kapiX, ay] = villa || rnd.NextDouble() < 0.4 ? "arsa_tas" : "arsa_veranda";
                    // çiçek tarhı arkada bir hücre
                    if (rnd.NextDouble() < 0.45)
                    {
                        var arka = new List<(int, int)>();
                        for (int x = c0; x <= c1; x++) for (int y = 0; y < N; y++) if (Bos(x, y) && y > ly[x] && ly[x] >= 0) arka.Add((x, y));
                        if (arka.Count > 0) { var (bx, by) = arka[rnd.Next(arka.Count)]; z[bx, by] = "arsa_bahce"; }
                    }
                    for (int x = c0; x <= c1; x++) for (int y = 0; y < N; y++) if (Bos(x, y)) z[x, y] = "arsa_cim";

                    // ön kenar: çit bitkisi / beyaz ahşap çit / alçak taş duvar (villada tuğla duvar ve kapılar); bazen açık ön bahçe
                    double r = rnd.NextDouble();
                    string on = villa ? "bahce_duvari_tugla" : r < 0.38 ? "cit_bitki" : r < 0.7 ? "cit_ahsap" : r < 0.88 ? "tas_duvar_alcak" : null;
                    for (int x = c0; x <= c1; x++)
                    {
                        if (dolu[x, 0]) continue;
                        if (x == gx) { if (villa) Kenarla("demir_kapi", 'o', x); continue; }
                        if (x == kapiX && onBos) { if (villa) Kenarla("bahce_kapisi_tugla", 'o', x); continue; }
                        Kenarla(on, 'o', x);
                    }
                    // yan ve arka: komşuyla aradaki çit (sağ yanı komşunun sol çiti kapatır; villada iki yan)
                    string yan = villa ? "cit_bitki" : rnd.NextDouble() < 0.55 ? "cit_ahsap" : "cit_bitki";
                    for (int y = on == null ? 1 : 0; y < N; y++)
                    {
                        if (!dolu[c0, y]) Kenarla(yan, 's', y);
                        if (villa && !dolu[c1, y]) Kenarla(yan, 'a', y);
                    }
                    for (int x = c0; x <= c1; x++) if (!dolu[x, N - 1]) Kenarla(villa ? "cit_bitki" : "cit_ahsap", 'r', x);
                    break;
                }

                case "teras":
                {
                    // önde tuğla döşeli giriş + demir korkuluk (kapı önü açık); arkada küçük avlu ve bahçe, aralarda tuğla duvar
                    bool onVar = false;
                    for (int x = c0; x <= c1; x++)
                        for (int y = 0; y < System.Math.Min(fy[x], 2); y++)
                            if (Bos(x, y) && (fy[x] < N || y == 0)) { z[x, y] = "arsa_tugla"; onVar = true; }
                    string avlu = rnd.NextDouble() < 0.5 ? "arsa_tugla" : "arsa_tas";
                    for (int x = c0; x <= c1; x++)
                        for (int y = 0; y < N; y++)
                        {
                            if (!Bos(x, y)) continue;
                            if (ly[x] >= 0 && y == ly[x] + 1) z[x, y] = avlu;
                            else z[x, y] = rnd.NextDouble() < 0.25 ? "arsa_bahce" : "arsa_cim";
                        }
                    if (onVar)
                        for (int x = c0; x <= c1; x++)
                            if (!dolu[x, 0] && !(x == kapiX && onBos)) Kenarla("demir_korkuluk", 'o', x);
                    for (int x = c0; x <= c1; x++) if (!dolu[x, N - 1]) Kenarla("bahce_duvari_tugla", 'r', x);
                    if (modul || c0 == 0)
                        for (int y = ly[c0] + 1; y < N; y++) if (y > 0 && !dolu[c0, y]) Kenarla("bahce_duvari_tugla", 's', y);
                    break;
                }

                case "dukkan":
                {
                    // önü kaldırımla birleşen taş plaka; arkası servis betonu (çöp kutusu)
                    for (int x = c0; x <= c1; x++)
                        for (int y = 0; y < N; y++)
                        {
                            if (!Bos(x, y)) continue;
                            z[x, y] = y < fy[x] || (fy[x] == N && y < 2) ? "arsa_tas" : "arsa_beton";
                        }
                    var servis = new List<(int, int)>();
                    for (int x = c0; x <= c1; x++) for (int y = 0; y < N; y++) if (z[x, y] == "arsa_beton") servis.Add((x, y));
                    if (servis.Count > 0)
                    {
                        var (sx, sy) = servis[rnd.Next(servis.Count)];
                        ek.Add(Sus(rnd.NextDouble() < 0.5 ? "cop_kutusu" : "geri_donusum", M(sx) + 0.6f, M(sy) + 0.4f, 180f));
                    }
                    for (int x = c0; x <= c1; x++) if (!dolu[x, N - 1]) Kenarla("bahce_duvari_tugla", 'r', x);
                    break;
                }

                case "ofis":
                case "avm":
                case "sanayi":
                {
                    bool avm = duzen == "avm", sanayi = duzen == "sanayi";
                    // ön: plaza (sanayide beton); kamyon / giriş yolu kenar sütunda
                    int gx = -1;
                    if (sanayi && c1 - c0 >= 2)
                        foreach (int sx in new[] { c0, c1 })
                            if (sx != kapiX && Bos(sx, 0) && Bos(sx, 1)) { gx = sx; break; }
                    if (gx >= 0) for (int y = 0; y < N && Bos(gx, y); y++) z[gx, y] = "arsa_asfalt";
                    for (int x = c0; x <= c1; x++)
                        for (int y = 0; y < N; y++)
                        {
                            if (!Bos(x, y)) continue;
                            bool on = avm ? y == 0 : y < fy[x] && fy[x] < N;
                            if (sanayi) z[x, y] = on ? "arsa_beton" : rnd.NextDouble() < 0.3 ? "arsa_otopark" : "arsa_beton";
                            else z[x, y] = on ? "arsa_tas" : "arsa_otopark";
                        }
                    // arabalar: otopark sütunlarında iki hücrelik yerler (araba ön-arka)
                    for (int x = c0; x <= c1; x++)
                    {
                        int y = N - 1;
                        while (y >= 1)
                        {
                            if (z[x, y] == "arsa_otopark" && z[x, y - 1] == "arsa_otopark")
                            {
                                if (rnd.NextDouble() < (avm ? 0.65 : 0.55)) ek.Add(Sus("park_araba_" + Araba(), M(x), (M(y) + M(y - 1)) * 0.5f, rnd.Next(2) * 180f));
                                y -= 2;
                            }
                            else y--;
                        }
                    }
                    if (!sanayi)
                    {
                        // plazada babalar ve bir çiçek tarhı
                        bool tarh = false;
                        for (int x = c0; x <= c1; x++)
                        {
                            if (z[x, 0] != "arsa_tas") continue;
                            if (!(x == kapiX)) ek.Add(Sus("bollard", M(x), -Kenar + 0.35f));
                            if (!tarh && x != kapiX && rnd.NextDouble() < 0.5) { ek.Add(Sus("cicek_tarhi", M(x), M(0) + 0.3f, 0f, rnd.Next(3))); tarh = true; }
                        }
                        // otoparkın dış kenarında bordür
                        for (int y = 0; y < N; y++)
                        {
                            if (z[c0, y] == "arsa_otopark") Kenarla("bordur", 's', y);
                            if (z[c1, y] == "arsa_otopark") Kenarla("bordur", 'a', y);
                        }
                        for (int x = c0; x <= c1; x++) if (z[x, N - 1] == "arsa_otopark") Kenarla("bordur", 'r', x);
                    }
                    else
                    {
                        // tel örgü: ön (giriş ve kapı önü açık), yanlar, arka
                        for (int x = c0; x <= c1; x++)
                        {
                            if (!dolu[x, 0] && x != gx && x != kapiX) Kenarla("cit_tel", 'o', x);
                            if (!dolu[x, N - 1]) Kenarla("cit_tel", 'r', x);
                        }
                        for (int y = 0; y < N; y++)
                        {
                            if (!dolu[c0, y]) Kenarla("cit_tel", 's', y);
                            if (!dolu[c1, y]) Kenarla("cit_tel", 'a', y);
                        }
                    }
                    break;
                }

                case "kampus":
                {
                    if (onBos) for (int y = 0; y < kapiY; y++) if (Bos(kapiX, y)) z[kapiX, y] = "arsa_tas";
                    for (int x = c0; x <= c1; x++) for (int y = 0; y < N; y++) if (Bos(x, y)) z[x, y] = "arsa_cim";
                    for (int x = c0; x <= c1; x++)
                        if (!dolu[x, 0] && x != kapiX && rnd.NextDouble() < 0.6) Kenarla("cit_bitki", 'o', x);
                    break;
                }
            }

            // sonuç: zeminler önce, sonra tasarımın kendi süsleri (yol / otoparkta kalanlar ve eski çitler atılır), en son kenar ve araba
            var sonuc = new List<BinaTasarimi.Sus>(eski.Count + 40);
            for (int x = 0; x < N; x++) for (int y = 0; y < N; y++) if (z[x, y] != null) sonuc.Add(Sus(z[x, y], M(x), M(y)));
            foreach (var s in eski)
            {
                if (string.IsNullOrEmpty(s.ad)) continue;
                if (s.ad.StartsWith("cit_")) continue;          // eski çitler: düzen kendi kenarını koyar
                if (!s.ad.StartsWith("arsa_"))
                {
                    int x = (int)System.Math.Round(s.x / H + 2f), y = (int)System.Math.Round(s.y / H + 2f);
                    if (x >= 0 && x < N && y >= 0 && y < N && z[x, y] != null && SertZemin.Contains(z[x, y])) continue;
                }
                sonuc.Add(s);
            }
            sonuc.AddRange(ek);
            return sonuc;
        }
    }
}
