using System;
using UnityEngine;

namespace KuryeTycoon
{
    /// <summary>
    /// u175: oyun hissi. Oyun mantığı burada yalnız "şu oldu" der; ekrandaki gösteri arayüzdedir (Scripts/UI/Arayuz/UiEfektler.cs):
    ///  • Kutla: ortada büyük yazı + konfeti + fanfar (rütbe atlayan kurye, açılan bölge, açılan başarım)
    ///  • Damga: fatura ödendi / gecikti / haciz damgası
    /// Test modu ve toplu test (batch) gösteri istemez: hiçbir şey çağrılmaz. Kayda girmez.
    /// </summary>
    public static class OyunHissi
    {
        public enum DamgaTur { Odendi, GecOdendi, Gecikti }

        /// <summary>Arayüz bağlar: (başlık, alt yazı, 3B simge adı; Resources/UI/Ikonlar/Hud3D/ic_&lt;ad&gt;).</summary>
        public static Action<string, string, string> KutlaGoster;
        /// <summary>Arayüz bağlar: (tür, fatura adı, tutar yazısı).</summary>
        public static Action<DamgaTur, string, string> DamgaGoster;

        static bool Sessiz => TestModu.Aktif || Application.isBatchMode;

        public static void Kutla(string baslik, string alt, string simge = "bil_kupa")
        {
            if (Sessiz || KutlaGoster == null) return;
            try { KutlaGoster(baslik, alt, simge); } catch (Exception e) { Debug.LogException(e); }
        }

        public static void Damga(DamgaTur tur, string ad, string tutar)
        {
            if (Sessiz || DamgaGoster == null) return;
            try { DamgaGoster(tur, ad, tutar); } catch (Exception e) { Debug.LogException(e); }
        }
    }
}
