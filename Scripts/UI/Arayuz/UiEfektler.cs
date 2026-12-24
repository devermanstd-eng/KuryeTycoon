using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// u175: oyun hissi (Bills Must Be Paid'deki "para akıyor" duygusu). Yalnız HUD v2 (oyunsu) görünümde:
    ///  1. Kasa: tutar bir anda değişmez, sayaç gibi akar; para girince haritadan kasaya madeni paralar uçar ("tink", para yığını zıplar),
    ///     büyük harcamada kasa bir an kırmızı yanar.
    ///  2. Damga: fatura ödenince ortada iri "ÖDENDİ" damgası iner (geç ödendi / haciz turuncu, gecikince kırmızı "GECİKTİ").
    ///  3. Fatura şeridi: durum panelinin tepesinde sıradaki fatura, kalan gün ve kasanın ne kadarını karşıladığı (tıkla: fatura).
    ///  4. Kutlama: rütbe atlayan kurye, açılan bölge, açılan başarım: ortada kart + konfeti + fanfar (2,6 sn, oyunu durdurmaz).
    /// Olaylar oyun mantığından OyunHissi.cs ile gelir. Hiçbiri tıklamayı engellemez (pickingMode Ignore) ve kayda girmez.
    /// Not: bu katmanda satır içi opacity kullanılmaz (u173 denemesinde çizimi kaybettiriyordu); solma yazı/doku rengiyle yapılır.
    /// </summary>
    public partial class GameUI
    {
        VisualElement efKat;

        void UiEfektKur()
        {
            efKat = U.Gecirgen(uiKok, "ef-kat");
            efKat.pickingMode = PickingMode.Ignore;
            ParaKur();
            DamgaKur();
            KutlamaKur();
            FaturaSeridiKur();
            OyunHissi.KutlaGoster = KutlamaEkle;
            OyunHissi.DamgaGoster = DamgaBaslat;
        }

        void UiEfektBirak()
        {
            if (OyunHissi.KutlaGoster == (Action<string, string, string>)KutlamaEkle) OyunHissi.KutlaGoster = null;
            if (OyunHissi.DamgaGoster == (Action<OyunHissi.DamgaTur, string, string>)DamgaBaslat) OyunHissi.DamgaGoster = null;
        }

        /// <summary>UiGuncelle'den her kare (arayüz kurulduktan sonra).</summary>
        void UiEfektGuncelle()
        {
            if (efKat == null) return;
            if (efKat.parent != null && efKat.parent.IndexOf(efKat) != efKat.parent.childCount - 1) efKat.BringToFront();
            bool v2 = HudV2 && GameBootstrap.I != null && GameBootstrap.I.Started;
            ParaGuncelle(v2);
            DamgaGuncelle();
            KutlamaGuncelle();
            FaturaSeridiGuncelle(v2);
        }

        // ================================================================== 1. kasa sayacı ve madeni paralar

        class Madeni { public VisualElement e; public Vector2 a, b; public float t0, sure, yay; public bool aktif; }

        const int ParaHavuz = 18;
        readonly Madeni[] madeniler = new Madeni[ParaHavuz];
        double gosterilenKasa;
        long sonKasa;
        bool kasaHazir;
        float sonPatlama, kasaKirmiziBitis, kasaZiplama, kasaOlcek = 1f;
        VisualElement kasaSimge;

        void ParaKur()
        {
            var doku = Resources.Load<Texture2D>("UI/YaziTura/para_00");
            for (int i = 0; i < ParaHavuz; i++)
            {
                var e = U.Gecirgen(efKat, "ef-para");
                e.pickingMode = PickingMode.Ignore;
                if (doku != null) e.style.backgroundImage = new StyleBackground(doku);
                U.Goster(e, false);
                madeniler[i] = new Madeni { e = e };
            }
        }

        void ParaGuncelle(bool v2)
        {
            var eco = EconomyManager.I;
            if (!v2 || eco == null || v2Kasa == null)
            {
                kasaHazir = false;
                foreach (var m in madeniler) if (m.aktif) { m.aktif = false; U.Goster(m.e, false); }
                return;
            }
            float now = Time.unscaledTime;
            long para = eco.money;
            if (!kasaHazir) { kasaHazir = true; sonKasa = para; gosterilenKasa = para; }
            long fark = para - sonKasa;
            sonKasa = para;
            if (fark > 0 && now - sonPatlama > 0.22f && !TestModu.Aktif)
            {
                sonPatlama = now;
                // 1 € = 400 birim: küçük teslimat 1 para, büyük gelir 5'e kadar
                int adet = Mathf.Clamp(1 + (int)Mathf.Log10(Mathf.Max(1f, fark / 400f)), 1, 5);
                for (int i = 0; i < adet; i++) ParaFirlat(i * 0.06f);
            }
            else if (fark < -400L * 50 && !TestModu.Aktif) kasaKirmiziBitis = now + 0.6f;   // 50 €'dan büyük harcama

            // Sayaç: farkın her saniye ~%99'unu kapatır (büyük sıçramalar yarım saniyede akar)
            double kalan = para - gosterilenKasa;
            gosterilenKasa += kalan * (1.0 - Math.Exp(-Time.unscaledDeltaTime * 9.0));
            if (Math.Abs(para - gosterilenKasa) < 40.0) gosterilenKasa = para;
            string yazi = Ft((long)Math.Round(gosterilenKasa));
            U.Metin(v2Kasa, yazi);
            V2YaziBoyu(v2Kasa, yazi, U.Krem ? 36f : 44f, U.Krem ? 7 : 9);
            bool kirmizi = para < 0 || now < kasaKirmiziBitis;
            U.Renk(v2Kasa, kirmizi ? V2KirmiziYazi : V2Murekkep);
            // para kasaya düşünce kasa simgesi (para yığını) bir an zıplar. Sayının kendisi büyütülmez: kutusu taşanı kırpıyor
            // (overflow hidden), büyüyen yazının kenarları kesiliyordu (09.12 geri bildirimi).
            kasaZiplama = Mathf.MoveTowards(kasaZiplama, 0f, Time.unscaledDeltaTime * 2.2f);
            float s = 1f + 0.12f * Mathf.Sin(kasaZiplama * Mathf.PI);
            if (kasaSimge == null) kasaSimge = v2Durum?.Q(className: "v2d-kasa-3d");
            if (kasaSimge != null && Mathf.Abs(s - kasaOlcek) > 0.0005f) { kasaOlcek = s; kasaSimge.style.scale = new Scale(new Vector3(s, s, 1f)); }

            // uçan paralar
            Vector2 hedef = KasaHedefi();
            foreach (var m in madeniler)
            {
                if (!m.aktif) continue;
                float u = (now - m.t0) / m.sure;
                if (u < 0f) { U.Goster(m.e, false); continue; }
                U.Goster(m.e, true);
                if (u >= 1f)
                {
                    m.aktif = false;
                    U.Goster(m.e, false);
                    kasaZiplama = 1f;
                    GameSounds.Play(Sfx.Para);
                    continue;
                }
                m.b = hedef;
                float k = u * u * (3f - 2f * u);   // yumuşak başla, yumuşak dur
                var p = Vector2.Lerp(m.a, m.b, k) + Vector2.up * (-m.yay * 4f * u * (1f - u));
                float boy = Mathf.Lerp(1.25f, 0.7f, u);
                m.e.style.translate = new Translate(p.x - 13f, p.y - 13f);
                m.e.style.scale = new Scale(new Vector3(boy, boy, 1f));
                m.e.style.rotate = new Rotate(u * 540f);
            }
        }

        Vector2 KasaHedefi()
        {
            if (U.Krem && kremKasa != null && kremKasa.worldBound.width > 1f)   // krem: domuzun yarığı
            {
                var d = kremKasa.worldBound;
                return efKat.WorldToLocal(new Vector2(d.x + d.width * 0.49f, d.y + d.height * 0.22f));
            }
            var w = v2Kasa.worldBound;
            if (w.width < 1f) return new Vector2(efKat.layout.width - 300f, efKat.layout.height - 150f);
            return efKat.WorldToLocal(new Vector2(w.x + 30f, w.center.y));
        }

        void ParaFirlat(float gecikme)
        {
            Madeni bos = null;
            foreach (var m in madeniler) if (!m.aktif) { bos = m; break; }
            if (bos == null) return;
            float w = Mathf.Max(400f, efKat.layout.width), h = Mathf.Max(300f, efKat.layout.height);
            // haritanın ortalarından (sol menü / durum paneli dışından) kasaya
            bos.a = new Vector2(UnityEngine.Random.Range(w * 0.35f, w * 0.65f), UnityEngine.Random.Range(h * 0.3f, h * 0.6f));
            bos.b = KasaHedefi();
            bos.t0 = Time.unscaledTime + gecikme;
            bos.sure = UnityEngine.Random.Range(0.5f, 0.7f);
            bos.yay = UnityEngine.Random.Range(60f, 140f);
            bos.aktif = true;
        }

        // ================================================================== 2. fatura damgası

        VisualElement damgaKok;
        Label damgaYazi, damgaAlt;
        float damgaBas = -99f;
        bool damgaSesi;
        Color damgaRenk;
        const float DamgaSure = 2.1f;
        struct DamgaIstek { public OyunHissi.DamgaTur tur; public string ad, tutar; }
        readonly Queue<DamgaIstek> damgaSira = new Queue<DamgaIstek>();
        DamgaIstek damgaSimdi;

        /// <summary>Ortada olay kartı, onay ya da Esc menüsü var: damga ve kutlama onun metnini örtmesin, kapanmasını bekler.</summary>
        bool EfektBekler => UiAcikModal != UiModalTur.Yok;

        void DamgaKur()
        {
            damgaKok = U.Gecirgen(efKat, "ef-damga-kok");
            damgaKok.pickingMode = PickingMode.Ignore;
            damgaYazi = U.Kalin(damgaKok, "", "ef-damga");
            damgaAlt = U.Kalin(damgaKok, "", "ef-damga-alt");
            U.Goster(damgaKok, false);
        }

        void DamgaBaslat(OyunHissi.DamgaTur tur, string ad, string tutar)
        {
            if (!HudV2 || damgaKok == null || damgaSira.Count >= 3) return;
            damgaSira.Enqueue(new DamgaIstek { tur = tur, ad = ad, tutar = tutar });
            DamgaGuncelle();
        }

        void DamgaBas(DamgaIstek d)
        {
            damgaSimdi = d;
            switch (d.tur)
            {
                case OyunHissi.DamgaTur.Odendi: U.Metin(damgaYazi, Dil.L("ÖDENDİ")); damgaRenk = new Color32(22, 140, 62, 255); break;
                case OyunHissi.DamgaTur.GecOdendi: U.Metin(damgaYazi, Dil.L("GEÇ ÖDENDİ")); damgaRenk = new Color32(214, 120, 0, 255); break;
                default: U.Metin(damgaYazi, Dil.L("GECİKTİ")); damgaRenk = new Color32(206, 32, 24, 255); break;
            }
            U.Metin(damgaAlt, $"{d.ad} · {d.tutar}");
            damgaBas = Time.unscaledTime;
            damgaSesi = false;
            U.Goster(damgaKok, true);
        }

        void DamgaGuncelle()
        {
            if (damgaKok == null) return;
            if (EfektBekler)
            {
                if (damgaBas < 0f) return;
                // kart damganın ortasında açıldı: damga çekilir; yeni inmişse kart kapanınca baştan oynar
                if (Time.unscaledTime - damgaBas < 0.8f && damgaSira.Count < 3) damgaSira.Enqueue(damgaSimdi);
                damgaBas = -99f;
                U.Goster(damgaKok, false);
                return;
            }
            if (damgaBas < 0f)
            {
                if (damgaSira.Count == 0 || kutlamaBas >= 0f) return;
                DamgaBas(damgaSira.Dequeue());
            }
            float t = Time.unscaledTime - damgaBas;
            if (t > DamgaSure) { U.Goster(damgaKok, false); damgaBas = -99f; return; }
            // iner: büyükten küçüğe (0,16 sn), çarpınca hafif geri seker; sonda solar
            float olcek = t < 0.16f ? Mathf.Lerp(2.6f, 1f, (t / 0.16f) * (t / 0.16f)) : 1f + 0.06f * Mathf.Exp(-(t - 0.16f) * 14f) * Mathf.Sin((t - 0.16f) * 40f);
            if (t >= 0.16f && !damgaSesi) { damgaSesi = true; GameSounds.Play(Sfx.Damga); }
            float a = t < 0.08f ? t / 0.08f : t > DamgaSure - 0.35f ? (DamgaSure - t) / 0.35f : 1f;
            var c = new Color(damgaRenk.r, damgaRenk.g, damgaRenk.b, a);
            damgaYazi.style.color = c;
            damgaYazi.style.borderTopColor = damgaYazi.style.borderBottomColor = damgaYazi.style.borderLeftColor = damgaYazi.style.borderRightColor = c;
            damgaAlt.style.color = new Color(1f, 1f, 1f, a);
            damgaYazi.style.scale = new Scale(new Vector3(olcek, olcek, 1f));
        }

        // ================================================================== 4. kutlama (kart + konfeti)

        struct KutlamaIstek { public string baslik, alt, simge; }

        readonly Queue<KutlamaIstek> kutlamaSira = new Queue<KutlamaIstek>();
        VisualElement kutlamaKok, kutlamaKart, kutlamaSimge;
        Label kutlamaBaslik, kutlamaAlt;
        float kutlamaBas = -99f;
        const float KutlamaSure = 2.8f;

        class Konfeti { public VisualElement e; public float x, hiz, salin, faz, don, gecikme; }
        readonly List<Konfeti> konfetiler = new List<Konfeti>();

        void KutlamaKur()
        {
            kutlamaKok = U.Gecirgen(efKat, "ef-kutlama-kok");
            kutlamaKok.pickingMode = PickingMode.Ignore;
            for (int i = 0; i < 44; i++)
            {
                var e = U.Gecirgen(kutlamaKok, "ef-konfeti", "ef-k" + (i % 6));
                e.pickingMode = PickingMode.Ignore;
                konfetiler.Add(new Konfeti { e = e });
            }
            kutlamaKart = U.Gecirgen(kutlamaKok, "ef-kutlama");
            kutlamaKart.pickingMode = PickingMode.Ignore;
            kutlamaSimge = V2Simge(kutlamaKart, "bil_kupa", "ef-kutlama-3d");
            var kol = U.Gecirgen(kutlamaKart, "kolon", "esnek");
            kutlamaBaslik = U.Kalin(kol, "", "ef-kutlama-baslik");
            kutlamaAlt = U.Yazi(kol, "", "ef-kutlama-alt");
            U.Goster(kutlamaKok, false);
        }

        void KutlamaEkle(string baslik, string alt, string simge)
        {
            if (!HudV2 || kutlamaKok == null) return;
            if (kutlamaSira.Count >= 4) return;   // art arda çok şey açılırsa fazlası bildirimde kalır
            kutlamaSira.Enqueue(new KutlamaIstek { baslik = baslik, alt = alt, simge = simge });
        }

        void KutlamaGuncelle()
        {
            if (kutlamaKok == null) return;
            float now = Time.unscaledTime;
            if (kutlamaBas < 0f)
            {
                if (kutlamaSira.Count == 0 || damgaBas >= 0f || EfektBekler) return;   // damga bitsin, kart kapansın, sonra kutlama
                var k = kutlamaSira.Dequeue();
                U.Metin(kutlamaBaslik, k.baslik);
                U.Metin(kutlamaAlt, k.alt ?? "");
                U.Goster(kutlamaAlt, !string.IsNullOrEmpty(k.alt));
                V2Resim(kutlamaSimge, string.IsNullOrEmpty(k.simge) ? "bil_kupa" : k.simge);
                float w = Mathf.Max(400f, efKat.layout.width);
                foreach (var c in konfetiler)
                {
                    c.x = UnityEngine.Random.Range(0.05f, 0.95f) * w;
                    c.hiz = UnityEngine.Random.Range(280f, 520f);
                    c.salin = UnityEngine.Random.Range(10f, 40f);
                    c.faz = UnityEngine.Random.Range(0f, 6.28f);
                    c.don = UnityEngine.Random.Range(-540f, 540f);
                    c.gecikme = UnityEngine.Random.Range(0f, 0.5f);
                }
                kutlamaBas = now;
                U.Goster(kutlamaKok, true);
                GameSounds.Play(Sfx.Kutlama);
            }
            float t = now - kutlamaBas;
            if (t > KutlamaSure) { U.Goster(kutlamaKok, false); kutlamaBas = -99f; return; }
            // kart: aşağıdan zıplayarak gelir, sonda yukarı kaçar
            float giris = Mathf.Clamp01(t / 0.35f);
            float olcek = giris < 1f ? Mathf.Lerp(0.4f, 1f, 1f - (1f - giris) * (1f - giris)) + 0.08f * Mathf.Sin(giris * Mathf.PI) : 1f;
            float cikis = Mathf.Clamp01((t - (KutlamaSure - 0.3f)) / 0.3f);
            kutlamaKart.style.scale = new Scale(new Vector3(olcek * (1f - 0.3f * cikis), olcek * (1f - 0.3f * cikis), 1f));
            kutlamaKart.style.translate = new Translate(0f, -260f * cikis * cikis);
            // konfeti: tepeden yağar, sallanarak döner
            foreach (var c in konfetiler)
            {
                float u = t - c.gecikme;
                if (u < 0f) { c.e.style.translate = new Translate(-100f, -100f); continue; }
                float y = -30f + c.hiz * u + 60f * u * u;
                float x = c.x + Mathf.Sin(c.faz + u * 5f) * c.salin;
                c.e.style.translate = new Translate(x, y);
                c.e.style.rotate = new Rotate(c.don * u);
            }
        }

        // ================================================================== 3. fatura şeridi (durum panelinin tepesi)

        VisualElement faturaSerit, faturaDolu;
        Label faturaUst, faturaTutar;
        float faturaZamani;
        int faturaNo = -1;

        void FaturaSeridiKur()
        {
            if (v2Durum == null) return;
            faturaSerit = U.Tikla(U.El(null, "v2d-fatura", "v2-yalniz"), () => FaturaKagidiniAc(faturaNo));
            // saat / hız şeridinin hemen üstü (soldaki büyük kasa simgesi kasa satırının yanında kalsın)
            var altSerit = v2Durum.Q(className: "v2d-alt");
            int sira = altSerit != null ? v2Durum.IndexOf(altSerit) : v2Durum.childCount;
            v2Durum.Insert(sira, faturaSerit);
            V2Simge(faturaSerit, "fatura", "v2d-fatura-3d");
            var kol = U.Gecirgen(faturaSerit, "kolon", "esnek");
            faturaUst = U.Kalin(kol, "", "v2d-fatura-ust", "tek-satir");
            var ray = U.Gecirgen(kol, "v2d-fatura-ray");
            faturaDolu = U.Gecirgen(ray, "v2d-fatura-dolu");
            faturaTutar = U.Kalin(faturaSerit, "", "v2d-fatura-tutar");
            Ipucu(faturaSerit, () => Dil.L("Sıradaki fatura: çubuk, harcanabilir kasanın bu faturanın ne kadarını karşıladığını gösterir. Tıkla: faturayı aç."));
            U.Goster(faturaSerit, false);
        }

        void FaturaSeridiGuncelle(bool v2)
        {
            if (faturaSerit == null) return;
            float now = Time.unscaledTime;
            if (now < faturaZamani) return;
            faturaZamani = now + 0.25f;
            var f = Faturalar.I;
            var s = v2 && Faturalar.Etkin ? f.Siradaki : null;
            var eco = EconomyManager.I;
            int gelecekGun = 0; long gelecekTutar = 0;
            bool gelecek = s == null && v2 && Faturalar.Etkin && eco != null && f.GelecekFatura(out gelecekGun, out gelecekTutar);
            U.Goster(faturaSerit, (s != null || gelecek) && eco != null);
            if ((s == null && !gelecek) || eco == null) { faturaNo = -1; return; }
            faturaNo = s != null ? s.no : -1;
            long borc = s != null ? s.Kalan : gelecekTutar;
            int kalan = s != null ? f.KalanGun(s) : Mathf.Max(0, gelecekGun);
            float oran = borc > 0 ? Mathf.Clamp01(eco.FreeCash / (float)borc) : 1f;
            bool hazir = eco.FreeCash >= borc;
            string durum;
            if (s == null) durum = gelecekGun <= 0 ? Dil.L("Sıradaki fatura yarın geliyor") : Dil.F("Sıradaki fatura {0} gün sonra geliyor", gelecekGun);
            else durum = s.ad + " · " + (kalan < 0 ? Dil.F("{0} gün gecikti!", -kalan) : kalan == 0 ? Dil.L("bugün son gün!") : Dil.F("{0} gün kaldı", kalan));
            U.Metin(faturaUst, durum + (hazir ? Dil.L(" · ödemeye hazır") : ""));
            U.Metin(faturaTutar, (s == null && f.Ozgur ? "~" : "") + Ft(borc));
            faturaDolu.style.width = Length.Percent(oran * 100f);
            U.Sinif(faturaDolu, "hazir", hazir);
            U.Sinif(faturaDolu, "kotu", s != null && !hazir && kalan <= 0);
            U.Sinif(faturaSerit, "gecikti", s != null && kalan < 0);
            U.Sinif(faturaSerit, "acil", s != null && kalan == 0 && !hazir);
        }
    }
}
