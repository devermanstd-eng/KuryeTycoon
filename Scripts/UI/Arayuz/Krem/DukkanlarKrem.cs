using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: İşletme › Dükkanlar ve bölgeler (Ornek 14, 15, 23). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/DukkanlarKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiDukkanlar, UiBolgeler) görünür. Bitince: new DukkanlarKrem().</summary>
        static UiSekme DukkanlarKremKur() => null;

        class DukkanlarKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
