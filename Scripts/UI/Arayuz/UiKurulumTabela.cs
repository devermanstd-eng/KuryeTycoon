using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>
    /// Kurulum sahnesinde şirket tabelasının sallanan katmanları (u263; yerlesim.json &gt; tabelaKatman, Tools/kurulum_tabela_katman.py
    /// yazar): x0..y1 katmanların yeri, px, py tabelanın asıldığı nokta (0–1), ana / ikincil boyanan kısımları var mı.
    /// </summary>
    [Serializable]
    public class KsTabelaKatman
    {
        public float x0, y0, x1, y1, px, py;
        public bool ana, ikincil;
        public bool Gecerli => x1 > x0 && y1 > y0;
    }

    /// <summary>
    /// Kurulum sahnesinin şirket tabelası ana menüdeki gibi sallanır (u263): tıklanınca asıldığı noktanın çevresinde sönümlü
    /// sarkaç (ana menünün sabitleri: AmoTabelaF / S / İtme), askının sesi ve ışığın bir an kırpışması. Levha sahneden kesilmiş
    /// katmandır (tabela_kat, boyanan kısımları tabela_kat_ana / _ikincil); arkasında levhasız duvar (tabela_arka). Levhanın
    /// logosu ve adı (ks-tabela) da aynı noktanın çevresinde döner. Katmanlar yoksa tabela eskisi gibi sabit.
    /// </summary>
    public partial class GameUI
    {
        VisualElement ktKap, ktYaziKap, ktKarart, ktSicak;
        float ktAci, ktHiz, ktKirpBas = -10f, ktSon, ktSonSes = -10f;
        bool ktOynuyor;
        float ktPx, ktPy;

        /// <summary>KsKokKur'dan (katmanlar ve ks-tabela kurulduktan sonra). yaziKap: tabelanın logosu ve adının kabı.</summary>
        void KtKur(VisualElement yaziKap)
        {
            ktKap = ktYaziKap = ktKarart = ktSicak = null;
            ktAci = ktHiz = 0f;
            ktOynuyor = false;
            ktSon = 0f;
            var tk = ksYer != null ? ksYer.tabelaKatman : null;
            if (tk == null || !tk.Gecerli || ksTuval == null || ksTabela == null) return;
            string onek = KurulumSahneGorselleri.Onek;
            var levha = Resources.Load<Texture2D>(onek + "tabela_kat");
            var arka = Resources.Load<Texture2D>(onek + "tabela_arka");
            if (levha == null || arka == null) return;
            ktPx = tk.px; ktPy = tk.py;

            var a = U.Gecirgen(ksTuval, "ks-katman");   // levhasız duvar: boyanmış levhanın da üstünde (sallanırken kenarda görünür)
            a.style.backgroundImage = new StyleBackground(arka);
            KsYuzdeYer(a, tk.x0, tk.y0, tk.x1, tk.y1);

            ktKap = KtTamKap(ksTuval);
            var l = U.Gecirgen(ktKap, "ks-katman");
            l.style.backgroundImage = new StyleBackground(levha);
            KsYuzdeYer(l, tk.x0, tk.y0, tk.x1, tk.y1);
            void Boyali(string kod, int renk)
            {
                var t = Resources.Load<Texture2D>(onek + "tabela_kat_" + kod);
                if (t == null) return;
                var e = U.Gecirgen(ktKap, "ks-katman");
                e.style.backgroundImage = new StyleBackground(t);
                KsYuzdeYer(e, tk.x0, tk.y0, tk.x1, tk.y1);
                ksKatmanEl.Add(e);          // KsYaz boyar (öbür katmanlarla aynı ton)
                ksKatmanRenk.Add(renk);
            }
            if (tk.ana) Boyali("ana", 0);   // dil:yok
            if (tk.ikincil) Boyali("ikincil", 1);   // dil:yok
            // u271: askı kancaları sabit ve sallanan levhanın üstünde (levhayla dönünce levhanın üstü bozuk görünüyordu)
            var kanca = Resources.Load<Texture2D>(onek + "tabela_kanca");
            if (kanca != null)
            {
                var kc = U.Gecirgen(ksTuval, "ks-katman");
                kc.style.backgroundImage = new StyleBackground(kanca);
                KsYuzdeYer(kc, tk.x0, tk.y0, tk.x1, tk.y1);
            }
            // ışığın kırpışması: levhanın biçiminde karartma (logo ve adın da üstünde: yazı kabında)
            ktYaziKap = yaziKap == ksTuval ? ktKap : KtTamKap(yaziKap);
            ktYaziKap.Add(ksTabela);   // yüzdeli yeri aynı kalır (kap tuvalin boyunda)
            ktKarart = U.Gecirgen(ktYaziKap, "ks-katman");
            ktKarart.style.backgroundImage = new StyleBackground(levha);
            ktKarart.style.unityBackgroundImageTintColor = new Color(0.02f, 0.02f, 0.03f, 1f);
            ktKarart.style.opacity = 0f;
            KsYuzdeYer(ktKarart, tk.x0, tk.y0, tk.x1, tk.y1);

            // sıcak nokta (toon: filtrenin dışındaki kapta; ipucu ana menüdeki gibi)
            var s = U.El(ksSicakKap ?? ksTuval, "ke-sicak");
            KsYuzdeYer(s, ksYer.tabela.x0, ksYer.tabela.y0, ksYer.tabela.x1, ksYer.tabela.y1);
            s.style.cursor = new StyleCursor(new UnityEngine.UIElements.Cursor { texture = KeImlecDoku(), hotspot = new Vector2(11f, 11f) });
            var par = U.Gecirgen(s, "ke-parilti");
            par.style.backgroundImage = new StyleBackground(AnaMenuGorselleri.Parilti);
            U.Yazi(s, Dil.L("Tabelayı salla"), "ke-ipucu");
            s.RegisterCallback<PointerEnterEvent>(_ => s.AddToClassList("ust"));
            s.RegisterCallback<PointerLeaveEvent>(_ => s.RemoveFromClassList("ust"));
            s.RegisterCallback<ClickEvent>(ev =>
            {
                if (ev.button != 0) return;
                KtTikla(s, ev.localPosition);
                ev.StopPropagation();
            });
            ktSicak = s;
        }

        /// <summary>Tuvalin boyunda, dönme noktası tabelanın asıldığı yerde olan geçirgen kap.</summary>
        VisualElement KtTamKap(VisualElement ust)
        {
            var k = U.Gecirgen(ust, "ks-tabela-sal");
            k.style.position = Position.Absolute;
            k.style.left = 0; k.style.top = 0; k.style.right = 0; k.style.bottom = 0;
            k.style.transformOrigin = new TransformOrigin(Length.Percent(ktPx * 100f), Length.Percent(ktPy * 100f));
            return k;
        }

        void KtTikla(VisualElement s, Vector2 yer)
        {
            float simdi = Time.unscaledTime;
            // itme yönü (ana menüdeki gibi): tıklanan yer asıldığı noktanın sağında mı solunda mı (hep altında)
            float en = s.layout.width;
            float x = en > 1f && !float.IsNaN(en) ? ksYer.tabela.x0 + (ksYer.tabela.x1 - ksYer.tabela.x0) * Mathf.Clamp01(yer.x / en) : ktPx;
            float isaret = x >= ktPx ? 1f : -1f;
            ktHiz += isaret * AmoTabelaItme * UnityEngine.Random.Range(0.85f, 1.1f);
            ktHiz = Mathf.Clamp(ktHiz, -AmoTabelaItme * 2.2f, AmoTabelaItme * 2.2f);
            ktOynuyor = true;
            ktKirpBas = simdi + 0.04f;
            if (simdi - ktSonSes > 0.35f) { ktSonSes = simdi; AnaMenuCanliSesleri.Cal("tabela"); }   // dil:yok
        }

        /// <summary>KsYaz'dan her kare.</summary>
        void KtYaz()
        {
            if (ktKap == null) return;
            float simdi = Time.unscaledTime;
            float dt = ktSon > 0f ? Mathf.Clamp(simdi - ktSon, 0f, 0.1f) : 0f;
            ktSon = simdi;
            if (ktOynuyor && dt > 0f)
            {
                float om = 2f * Mathf.PI * AmoTabelaF;
                int n = Mathf.Max(1, Mathf.CeilToInt(dt * 240f));
                float h = dt / n;
                for (int i = 0; i < n; i++)
                {
                    ktHiz += (-om * om * ktAci - 2f * AmoTabelaS * om * ktHiz) * h;
                    ktAci += ktHiz * h;
                }
                if (Mathf.Abs(ktAci) < 0.015f && Mathf.Abs(ktHiz) < 0.25f) { ktOynuyor = false; ktAci = 0f; ktHiz = 0f; }
                var r = new Rotate(new Angle(ktAci, AngleUnit.Degree));
                ktKap.style.rotate = r;
                if (ktYaziKap != ktKap) ktYaziKap.style.rotate = r;
            }
            ktKarart.style.opacity = AmoKirpisma(simdi - ktKirpBas);
        }
    }
}
