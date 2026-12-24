using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: İşletme › Kendi işlerin (Ornek 25). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/KendiIslerKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiMarket, UiMutfak) görünür. Bitince: new KendiIslerKrem().</summary>
        static UiSekme KendiIslerKremKur() => null;

        class KendiIslerKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
