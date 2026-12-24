using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: Ekip › Ekipman (Ornek 12). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/EkipmanKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiEkipman) görünür. Bitince: new EkipmanKrem().</summary>
        static UiSekme EkipmanKremKur() => null;

        class EkipmanKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
