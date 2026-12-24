using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: İşletme › Rakipler (Ornek 16). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/RakiplerKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiDukkanlar) görünür. Bitince: new RakiplerKrem().</summary>
        static UiSekme RakiplerKremKur() => null;

        class RakiplerKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
