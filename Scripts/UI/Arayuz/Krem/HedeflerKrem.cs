using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: Hedefler: Haftalık, Büyük hedefler, Başarımlar, Koleksiyon (Ornek 7, 22, 8, 9). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/HedeflerKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiHedefler) görünür. Bitince: new HaftalikKrem().</summary>
        static UiSekme HaftalikKremKur() => null;

        class HaftalikKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiFaturalar (büyük hedefler)) görünür. Bitince: new BuyukHedeflerKrem().</summary>
        static UiSekme BuyukHedeflerKremKur() => null;

        class BuyukHedeflerKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiBasarimlar) görünür. Bitince: new BasarimlarKrem().</summary>
        static UiSekme BasarimlarKremKur() => null;

        class BasarimlarKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiEfsaneler) görünür. Bitince: new KoleksiyonKrem().</summary>
        static UiSekme KoleksiyonKremKur() => null;

        class KoleksiyonKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
