using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// Bildirim kartları ve haftalık hedefler:
    ///  • Önemli olaylar (iptal, kaza, boost, yeni bölge, sözleşme, hedef tamamlandı…) haritanın üst ortasında birkaç saniye
    ///    görünen renkli kartlar olarak çıkar. Aynı türden art arda gelenler tek kartta toplanır (ör. "+3").
    ///    Sıradan bilgiler sadece alttaki akışta kalır. Karta tıklayınca kapanır.
    ///  • Haftalık hedefler: sol üstte küçük takip kutusu (pencere kapalıyken) ve Hedefler penceresi.
    /// </summary>
    public partial class GameUI
    {
        enum ToastType { Bad, Boost, Good, Info, Message }

        class Toast
        {
            public ToastType type;
            public string text;
            public float born;
            public int count = 1;
            public string saat = "";   // oyun saati (HUD v2 kartında küçük yazı)
            public float Life => type == ToastType.Bad ? 6f : 5f;
        }

        readonly List<Toast> toasts = new List<Toast>();

        void OnNotified(string msg)
        {
            var type = Classify(msg);
            if (type == null) return;
            if (type.Value == ToastType.Message) msg = msg.Substring(Mathf.Min(msg.Length, 8));   // "Mesaj — " öneki
            if (type.Value == ToastType.Good) GameSounds.Play(Sfx.Iyi);
            else if (type.Value == ToastType.Bad) GameSounds.Play(Sfx.Kotu);
            float now = Time.unscaledTime;
            // Aynı türden yeni bir kart zaten görünüyorsa onu güncelle (iptal yağmurunda ekran dolmasın)
            foreach (var t in toasts)
                if (t.type == type.Value && now - t.born < 3f)
                {
                    t.text = msg;
                    t.count++;
                    t.born = now;
                    t.saat = OyunSaati();
                    return;
                }
            toasts.Insert(0, new Toast { type = type.Value, text = msg, born = now, saat = OyunSaati() });
            if (toasts.Count > 4) toasts.RemoveAt(toasts.Count - 1);
        }

        static string OyunSaati()
        {
            var c = GameClock.I;
            return c != null ? $"{c.Hour:00}:{c.Minute:00}" : "";
        }

        static ToastType? Classify(string msg)
        {
            string m = msg.ToLowerInvariant();
            if (Dil.Ingilizce) return SinifEn(msg, m);   // u165
            if (msg.StartsWith(Dil.L("Mesaj —"))) return ToastType.Message;
            if (msg.StartsWith(Dil.L("İpucu:")) || msg.StartsWith(Dil.L("Şehir etkinliği")) || msg.StartsWith(Dil.L("Şehir:"))) return ToastType.Info;
            if (m.Contains(Dil.L("kötü yorum viral"))) return ToastType.Bad;
            if (m.Contains(Dil.L("övgüsü viral")) || m.Contains(Dil.L("marketin açıldı")) || m.Contains(Dil.L("market açıldı"))) return ToastType.Good;
            if (m.Contains(Dil.L("raflar boş"))) return ToastType.Bad;
            if (m.Contains(Dil.L("hedef tamamlandı")) || m.Contains(Dil.L("hedefler geldi")) || m.Contains(Dil.L("açıldı!")) || m.Contains(Dil.L("sözleşme imzalandı")) ||
                m.Contains(Dil.L("ekibe katıldı")) || m.Contains(Dil.L("kilometre taşı")) || m.Contains(Dil.L("ödül")))
                return ToastType.Good;
            if (m.Contains("boost")) return ToastType.Boost;
            if (m.Contains("iptal") || m.Contains("kaza") || m.Contains("iflas") || m.Contains("istifa") || m.Contains(Dil.L("ayrıldı")) ||
                m.Contains("hastalan") || m.Contains(Dil.L("şikayet")) || m.Contains(Dil.L("çalındı")) || m.Contains("ceza") || m.Contains(Dil.L("vergi borcu")) ||
                m.Contains(Dil.L("arıza")) || m.Contains("rakip"))
                return ToastType.Bad;
            return null;
        }

        /// <summary>u165: English bildirimlerin türü (Türkçe anahtar sözcükler çeviride kaybolur).</summary>
        static ToastType? SinifEn(string msg, string m)
        {
            if (msg.StartsWith("Message —")) return ToastType.Message;   // dil:yok
            if (msg.StartsWith("Tip:") || msg.StartsWith("City event") || msg.StartsWith("City:")) return ToastType.Info;   // dil:yok
            if (Var(m, "bad review", "shelves are empty", "shelves empty")) return ToastType.Bad;   // dil:yok
            if (Var(m, "praise", "opened", "goal completed", "goals", "contract signed", "joined the team", "milestone", "reward", "award"))   // dil:yok
                return ToastType.Good;
            if (m.Contains("boost")) return ToastType.Boost;
            if (Var(m, "cancel", "accident", "bankrupt", "resign", "quit", "left the", "sick", "complain", "stolen", "fine", "penalty", "tax debt",   // dil:yok
                    "breakdown", "broke down", "rival"))   // dil:yok
                return ToastType.Bad;
            return null;
        }

        static bool Var(string m, params string[] sozler)
        {
            foreach (var s in sozler) if (m.Contains(s)) return true;
            return false;
        }

        bool ToastAt(Vector2 m, float sw)
        {
            if (toasts.Count == 0 || UiAktif) return false;   // yeni arayüzde UiUzerinde bakar
            float w = 460f, cx = DockW + (sw - DockW) / 2f;
            return m.x > cx - w / 2f && m.x < cx + w / 2f && m.y > TopBar && m.y < TopBar + 12f + toasts.Count * 80f;
        }

        // ---------------------------------------------------------------- haftalık hedefler

        const int TrackerMax = 3;   // haritanın üstünde en fazla bu kadar hedef (gerisi Hedefler penceresinde)
        readonly List<Goal> trackerGoals = new List<Goal>();

        /// <summary>Takip kutusundaki hedefler: bitmemişler, en çok ilerleyen önce; yer kalırsa bitenler.</summary>
        List<Goal> TrackerGoals()
        {
            trackerGoals.Clear();
            var gm = GoalManager.I;
            if (gm == null) return trackerGoals;
            foreach (var g in gm.Goals) if (!g.done) trackerGoals.Add(g);
            trackerGoals.Sort((a, b) => b.Progress01.CompareTo(a.Progress01));
            foreach (var g in gm.Goals) if (g.done) trackerGoals.Add(g);
            if (trackerGoals.Count > TrackerMax) trackerGoals.RemoveRange(TrackerMax, trackerGoals.Count - TrackerMax);
            return trackerGoals;
        }

        int TrackerExtra => GoalManager.I != null ? Mathf.Max(0, GoalManager.I.Goals.Count - TrackerMax) : 0;

        Rect GoalTrackerRect()
        {
            int n = GoalManager.I != null ? Mathf.Min(TrackerMax, GoalManager.I.Goals.Count) : 0;
            return new Rect(DockW + 10f, TopBar + 10f, 330f, 34f + n * 34f + (TrackerExtra > 0 ? 18f : 0f));
        }

        bool TrackerVisible => !panelOpen && GoalManager.I != null && GoalManager.I.Goals.Count > 0;
    }
}
