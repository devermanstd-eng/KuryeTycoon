using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: Şirket › Geliştirme (Ornek 4, 5). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/GelisimKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiGelisim, UiAgac) görünür. Bitince: new GelisimKrem().</summary>
        static UiSekme GelisimKremKur() => null;

        class GelisimKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
