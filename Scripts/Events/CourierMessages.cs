using System.Collections.Generic;
using UnityEngine;

namespace KuryeTycoon
{
    public enum PhoneKind { Bilgi, Karar, Yorum }

    /// <summary>Telefona düşen mesaj: kuryeden bilgi, karar isteyen mesaj ya da müşteri yorumu.</summary>
    [System.Serializable]
    public class PhoneMessage
    {
        public PhoneKind kind;
        public string from;
        public string text;
        public string timeText;
        public float time;            // GameClock.TotalMinutes
        public int stars;             // yorumlarda 1–5
        public bool viral;
        public bool read;
        public bool answered;
        public string answer = "";
        public string shopName = "";

        // Karar mesajı (kayda yazılmaz: kayıttan sonra cevaplanmış sayılır)
        [System.NonSerialized] public List<string> optionTexts;
        [System.NonSerialized] public List<System.Action> optionActions;
        [System.NonSerialized] public int defaultOption;
        [System.NonSerialized] public float expiresAt;

        public bool Pending => kind == PhoneKind.Karar && !answered && optionActions != null;
    }

    [System.Serializable]
    public class MessagesSave
    {
        public List<PhoneMessage> messages = new List<PhoneMessage>();
        public float viralUntil;
        public float viralFactor = 1f;
        public int reviewsTotal;
        public float starsTotal;
    }

    /// <summary>
    /// Kurye mesajları ve müşteri yorumları (telefondaki Mesajlar penceresi):
    ///  • Kuryeler çalışırken mesaj atar: trafik gecikmesi, müşteri telefonu açmıyor, dükkanda sıra, bahşiş sevinci.
    ///  • Bazı mesajlar karar ister: mola isteği, yağmurda eve gitmek, telefon şarjı bitiyor, lastik patladı. 30 dakika (oyun)
    ///    cevap vermezsen kurye kendi karar verir.
    ///  • Teslimatların ~%15'inde müşteri kısa bir yorum ve yıldız bırakır. Kötü yorum (%3) viral olabilir: itibar düşer ve
    ///    2 gün siparişler azalır. Çok iyi yorum (%2) da viral olabilir: itibar ve siparişler artar.
    /// </summary>
    public class CourierMessages : MonoBehaviour
    {
        public static CourierMessages I { get; private set; }

        public readonly List<PhoneMessage> Messages = new List<PhoneMessage>();
        public const int MaxMessages = 80;
        float nextCheck;
        float viralUntil;
        float viralFactor = 1f;
        public int reviewsTotal;
        public float starsTotal;

        void Awake() { I = this; }

        public void Init()
        {
            nextCheck = GameClock.I.TotalMinutes + 20f;
        }

        public int Unread { get { int n = 0; foreach (var m in Messages) if (!m.read) n++; return n; } }
        public int PendingCount { get { int n = 0; foreach (var m in Messages) if (m.Pending) n++; return n; } }
        public float AverageStars => reviewsTotal > 0 ? starsTotal / reviewsTotal : 0f;

        /// <summary>Viral yorumun siparişlere etkisi (2 gün).</summary>
        public static float ReviewDemandFactor
        {
            get
            {
                if (I == null || GameClock.I == null) return 1f;
                return GameClock.I.TotalMinutes < I.viralUntil ? I.viralFactor : 1f;
            }
        }

        public bool ViralActive => GameClock.I != null && GameClock.I.TotalMinutes < viralUntil;
        public float ViralFactor => viralFactor;

        static string Now => GameClock.I == null ? "" : $"{GameClock.I.Hour:00}:{GameClock.I.Minute:00}";

        PhoneMessage Add(PhoneKind kind, string from, string text)
        {
            var m = new PhoneMessage { kind = kind, from = from, text = text, time = GameClock.I.TotalMinutes, timeText = Now };
            Messages.Insert(0, m);
            while (Messages.Count > MaxMessages)
            {
                // Cevap bekleyen mesajı silme
                int idx = Messages.FindLastIndex(x => !x.Pending);
                if (idx < 0) break;
                Messages.RemoveAt(idx);
            }
            return m;
        }

        /// <summary>
        /// Kuryelerin bilgi mesajları (trafik, dükkanda sıra, bahşiş sevinci…) artık gösterilmiyor: oyuncu istemedi.
        /// Sadece karar isteyen mesajlar ve müşteri yorumları listeye düşer. Geri açmak için ShowCourierChatter = true.
        /// </summary>
        public static readonly bool ShowCourierChatter = false;

        /// <summary>Kuryelerin karar isteyen mesajları (mola, yağmurda eve gitme, şarj, lastik) da kapalı: oyuncu istemedi.
        /// Pencerede sadece müşteri yorumları var. Geri açmak için true.</summary>
        public static readonly bool ShowCourierDecisions = false;

        void Info(Courier c, string text, bool toast = false)
        {
            if (!ShowCourierChatter) return;
            Add(PhoneKind.Bilgi, c.courierName, text);
            if (toast) EventManager.I.Notify(Dil.F("Mesaj — {0}: {1}", c.ShortName, text));
        }

        void Ask(Courier c, string text, int defaultOption, params (string, System.Action)[] options)
        {
            var m = Add(PhoneKind.Karar, c.courierName, text);
            m.optionTexts = new List<string>();
            m.optionActions = new List<System.Action>();
            foreach (var o in options) { m.optionTexts.Add(o.Item1); m.optionActions.Add(o.Item2); }
            m.defaultOption = Mathf.Clamp(defaultOption, 0, options.Length - 1);
            m.expiresAt = GameClock.I.TotalMinutes + 30f;
            EventManager.I.Notify(Dil.F("Mesaj — {0}: {1} (cevap bekliyor)", c.ShortName, text));
        }

        public void Answer(PhoneMessage m, int option, bool auto = false)
        {
            if (!m.Pending || option < 0 || option >= m.optionActions.Count) return;
            m.answered = true;
            m.read = true;
            m.answer = (auto ? Dil.L("Cevap gelmedi, kurye kendi karar verdi: ") : Dil.L("Cevabın: ")) + m.optionTexts[option];
            var act = m.optionActions[option];
            m.optionActions = null;
            act?.Invoke();
        }

        public void MarkAllRead() { foreach (var m in Messages) m.read = true; }

        // ---------------------------------------------------------------- kurye mesajları

        void Update()
        {
            if (GameBootstrap.I == null || !GameBootstrap.I.Started || GameClock.I == null) return;
            float now = GameClock.I.TotalMinutes;

            // Süresi dolan kararlar: kurye kendi karar verir
            bool dolan = false;
            foreach (var m in Messages) if (m.Pending && now >= m.expiresAt) { dolan = true; break; }
            if (dolan)      // cevap listeyi değiştirebilir: kopya yalnız gerekince
                foreach (var m in Messages.ToArray())
                    if (m.Pending && now >= m.expiresAt) Answer(m, m.defaultOption, true);

            if (now < nextCheck) return;
            nextCheck = now + Random.Range(25f, 45f);
            var cm = CourierManager.I;
            if (cm == null) return;
            var online = new List<Courier>();
            foreach (var c in cm.Couriers) if (c.IsOnline) online.Add(c);
            if (online.Count == 0) return;
            // Kurye sayısı arttıkça biraz daha sık, ama ekran mesaja boğulmasın
            if (Random.value > Mathf.Min(0.6f, 0.22f + online.Count * 0.03f)) return;
            var who = online[Random.Range(0, online.Count)];
            if (ShowCourierDecisions || ShowCourierChatter) Generate(who);
        }

        void Generate(Courier c)
        {
            var w = WeatherSystem.I;
            bool rainy = w != null && (w.IsRainy || w.Current == WeatherKind.Karli);
            bool pendingAlready = PendingCount > 0;
            var st = c.State;

            // Karar isteyen mesajlar (aynı anda en fazla bir tane)
            if (!pendingAlready && c.OrderCount == 0 && st == CourierState.Bosta)
            {
                if (c.fatigue > 0.55f && Random.value < 0.6f)
                {
                    Ask(c, Dil.L("Çok yoruldum, 20 dakika mola verebilir miyim? Bir şeyler atıştırıp dinleneceğim."), 0,
                        (Dil.L("Tabii, dinlen"), () => { c.TakeBreak(20f, Dil.L("Mola: dinleniyor")); c.morale = Mathf.Clamp01(c.morale + 0.05f); }),
                        (Dil.L("Şimdi olmaz, yoğunluk var"), () => { c.morale = Mathf.Clamp01(c.morale - 0.07f); c.fatigue = Mathf.Min(1f, c.fatigue + 0.05f); }));
                    return;
                }
                if (rainy && c.V.exposed && !c.Has(EquipmentKind.Yagmurluk) && Random.value < 0.6f)
                {
                    Ask(c, Dil.L("Sırılsıklam oldum, yağmurluğum yok. Bugünlük eve gidebilir miyim?"), 0,
                        (Dil.L("Git, geçmiş olsun"), () => { c.EndShiftEarly(Dil.L("Yağmurda ıslandı, eve gitti")); c.morale = Mathf.Clamp01(c.morale + 0.03f); }),
                        (Sade.Depozito ? Dil.L("Yağmurluk gönder (depozitolu)") : Dil.L("Yağmurluk gönder"), () => { CourierManager.I.IssueGear(c, EquipmentKind.Yagmurluk, true); c.morale = Mathf.Clamp01(c.morale + 0.02f); }),
                        (Dil.L("Biraz daha dayan"), () => { c.morale = Mathf.Clamp01(c.morale - 0.08f); }));
                    return;
                }
                if (!c.Has(EquipmentKind.Powerbank) && Random.value < 0.25f)
                {
                    Ask(c, Dil.L("Telefonumun şarjı %9 kaldı, birazdan kapanacak."), 1,
                        (Sade.Depozito ? Dil.L("Powerbank gönder (depozitolu)") : Dil.L("Powerbank gönder"), () => CourierManager.I.IssueGear(c, EquipmentKind.Powerbank, true)),
                        (Dil.L("Molada şarj et (30 dk)"), () => c.TakeBreak(30f, Dil.L("Telefonunu şarj ediyor"))));
                    return;
                }
                if ((c.vehicle == VehicleKind.Bisiklet || c.vehicle == VehicleKind.EScooter || c.vehicle == VehicleKind.Motosiklet) && Random.value < 0.12f)
                {
                    string part = c.vehicle == VehicleKind.EScooter ? Dil.L("Scooterın lastiği patladı") : c.vehicle == VehicleKind.Motosiklet ? Dil.L("Motorun lastiği patladı") : Dil.L("Bisikletin lastiği patladı");
                    Ask(c, Dil.F("{0}! Yakında bir tamirci var, 35–40 dakika sürer.", part), 0,
                        (Dil.L("Tamir ettir, bekleriz"), () => c.TakeBreak(38f, Dil.L("Lastik tamiri"))),
                        (Dil.L("Bugünlük eve git"), () => { c.EndShiftEarly(Dil.L("Lastiği patladı")); c.morale = Mathf.Clamp01(c.morale + 0.01f); }));
                    return;
                }
            }

            // Bilgi mesajları
            switch (st)
            {
                case CourierState.MusteriyeGidiyor:
                    if (rainy) Info(c, Pick(Dil.L("Yağmurdan yollar kaygan, yavaş gidiyorum. Birkaç dakika gecikebilirim."),
                                            Dil.L("Yağmur çok şiddetli, paketi korumaya çalışıyorum.")));
                    else Info(c, Pick(Dil.L("Trafik çok sıkışık, siparişe ~5 dakika gecikeceğim."),
                                      Dil.L("Yol çalışması var, başka yoldan dolaşıyorum."),
                                      Dil.L("Siparişi aldım, müşteriye gidiyorum. 10 dakikaya oradayım."),
                                      Dil.L("Köprüde kaza var, trafik durdu. Biraz gecikeceğim.")));
                    break;
                case CourierState.AdresSorunu:
                    Info(c, Pick(Dil.L("Müşteri telefonu açmıyor, kapıda bekliyorum."),
                                 Dil.L("Adres yanlış işaretlenmiş galiba, binayı bulamıyorum. Destek müşteriyi arayabilir mi?"),
                                 Dil.L("Zil çalışmıyor, müşteriye mesaj attım, bekliyorum.")), true);
                    break;
                case CourierState.Bekliyor:
                case CourierState.DukkanaGidiyor:
                    Info(c, Pick(Dil.L("Dükkanda sipariş hâlâ hazır değil, 10 dakikadır bekliyorum."),
                                 Dil.L("Dükkanda çok kalabalık var, sıradayım."),
                                 Dil.L("Dükkan siparişi yanlış hazırlamış, düzeltmelerini bekliyorum.")));
                    break;
                case CourierState.KataCikiyor:
                    Info(c, Pick(Dil.L("Asansör bozuk, 6. kata merdivenle çıkıyorum"), Dil.L("Bina girişi kilitli, müşteri aşağı iniyor.")));
                    break;
                case CourierState.Bosta:
                    if (c.morale > 0.8f) Info(c, Pick(Dil.L("Bugün işler iyi gidiyor, teşekkürler!"), Dil.L("Boştayım, yeni sipariş bekliyorum.")));
                    else if (c.morale < 0.35f) Info(c, Pick(Dil.L("Bugün hiç sipariş düşmüyor, sıkıldım."), Dil.L("Kazanç çok az bu ara... Biraz daha iş gelse iyi olur.")), true);
                    else Info(c, Dil.L("Boştayım, yeni sipariş bekliyorum."));
                    break;
                case CourierState.Mola:
                    Info(c, Pick(Dil.L("Mola veriyorum, birazdan devam edeceğim."), Dil.L("Bir şeyler atıştırıyorum, 10 dakikaya buradayım.")));
                    break;
            }
        }

        static string Pick(params string[] s) => s[Random.Range(0, s.Length)];

        // ---------------------------------------------------------------- teslimat sonrası: bahşiş mesajı ve müşteri yorumu

        /// <summary>Müşteri yorumları kapalı (oyuncu istemedi): yorum yazılmaz, viral etki olmaz. Geri açmak için true.</summary>
        public static readonly bool ReviewsEnabled = false;

        public void OnDelivered(Order o, Courier c, float late)
        {
            if (o == null || c == null || !ReviewsEnabled) return;
            if (o.tip >= 1000 && Random.value < 0.35f)
                Info(c, Dil.F("Müşteri {0} bahşiş verdi, çok mutlu oldum!", GameData.Ft(o.tip)));

            int stars = Mathf.Clamp(Mathf.RoundToInt(o.rating), 1, 5);
            float chance = stars <= 2 ? 0.3f : stars >= 5 ? 0.18f : 0.1f;
            if (Random.value > chance) return;
            Review(o, c, stars, late);
        }

        void Review(Order o, Courier c, int stars, float late)
        {
            string text = ReviewText(o, c, stars, late);
            var m = Add(PhoneKind.Yorum, o.customerName, text);
            m.stars = stars;
            m.shopName = o.shop != null ? o.shop.Name : "";
            reviewsTotal++;
            starsTotal += stars;

            // Viral olma ihtimali
            if (stars <= 2 && Random.value < 0.03f)
            {
                m.viral = true;
                CompanyProfile.AddReputation(-0.1f);
                viralFactor = 0.9f;
                viralUntil = GameClock.I.TotalMinutes + 2 * 1440f;
                EventManager.I.Notify(Dil.F("Kötü yorum viral oldu! {0}: \"{1}\" — sosyal medyada yayıldı. İtibar −0,1, 2 gün siparişler ~%10 az.", o.customerName, text));
            }
            else if (stars >= 5 && Random.value < 0.02f)
            {
                m.viral = true;
                CompanyProfile.AddReputation(0.05f);
                viralFactor = 1.1f;
                viralUntil = GameClock.I.TotalMinutes + 2 * 1440f;
                EventManager.I.Notify(Dil.F("Müşteri övgüsü viral oldu! {0}: \"{1}\" — itibar +0,05, 2 gün siparişler ~%10 fazla.", o.customerName, text));
            }
        }

        static string ReviewText(Order o, Courier c, int stars, float late)
        {
            string k = c.ShortName;
            var parts = new List<string>();
            if (stars >= 5)
            {
                parts.Add(Pick(Dil.F("{0} çok hızlı ve kibar, teşekkürler!", k), Dil.L("Süper hızlı teslimat"), Dil.L("Her şey mükemmeldi."),
                               Dil.F("Kurye {0} güler yüzlüydü, tavsiye ederim.", k), Dil.L("Söylenen saatten önce geldi!")));
                if (o.shop != null && o.shop.def.hotFood && !o.deliveredCold) parts.Add(Pick(Dil.L("Yemek sıcacıktı."), Dil.L("Yemek hâlâ dumanı tüterken geldi.")));
                if (WeatherSystem.I != null && WeatherSystem.I.IsRainy) parts.Add(Dil.L("Bu yağmurda geldiği için ayrıca teşekkürler."));
            }
            else if (stars == 4)
            {
                parts.Add(Pick(Dil.L("Gayet iyiydi."), Dil.L("Teslimat iyiydi, biraz daha hızlı olabilirdi."), Dil.L("Kurye kibardı, sorun yok."), Dil.L("Güzel, yine sipariş veririm.")));
            }
            else if (stars == 3)
            {
                parts.Add(Pick(Dil.L("Fena değil ama biraz geç geldi."), Dil.L("Ortalama bir teslimat."), Dil.L("İdare eder.")));
                if (o.deliveredCold) parts.Add(Dil.L("Yemek ılık gelmişti."));
            }
            else
            {
                if (late > 10f) parts.Add(Pick(Dil.F("{0} dakika geç geldi!", Mathf.RoundToInt(late)), Dil.L("Çok geç geldi, açlıktan öldük."), Dil.L("Söylenen süreden çok sonra geldi.")));
                if (o.deliveredCold) parts.Add(Pick(Dil.L("Yemek buz gibiydi."), Dil.L("Pizza soğuk geldi, rezalet.")));
                if (c.hygiene < Courier.HygieneLimit) parts.Add(Dil.L("Çanta çok kirliydi."));
                if (o.customerType == CustomerType.Zor) parts.Add(Pick(Dil.L("Kurye kapıda beni beklettirdi."), Dil.L("Hiç memnun kalmadım.")));
                if (parts.Count == 0) parts.Add(Pick(Dil.L("Hiç memnun kalmadım."), Dil.L("Bir daha sipariş vermem."), Dil.L("Kötü bir deneyimdi.")));
            }
            return string.Join(" ", parts);
        }

        // ---------------------------------------------------------------- kayıt

        public MessagesSave CaptureSave()
        {
            var s = new MessagesSave { viralUntil = viralUntil, viralFactor = viralFactor, reviewsTotal = reviewsTotal, starsTotal = starsTotal };
            for (int i = 0; i < Messages.Count && i < 40; i++) s.messages.Add(Messages[i]);
            return s;
        }

        public void RestoreSave(MessagesSave s)
        {
            if (s == null) return;
            Messages.Clear();
            if (s.messages != null)
                foreach (var m in s.messages)
                {
                    if (m.kind == PhoneKind.Bilgi && !ShowCourierChatter) continue;   // eski kayıtlardaki kurye bilgi mesajları
                    if (m.kind == PhoneKind.Karar && !ShowCourierDecisions) continue;   // eski kayıtlardaki kurye karar mesajları
                    if (m.kind == PhoneKind.Karar && !m.answered) { m.answered = true; m.answer = Dil.L("Oyun kaydedildi, cevap verilmedi."); }
                    Messages.Add(m);
                }
            viralUntil = s.viralUntil;
            viralFactor = s.viralFactor <= 0f ? 1f : s.viralFactor;
            reviewsTotal = s.reviewsTotal;
            starsTotal = s.starsTotal;
        }
    }
}
