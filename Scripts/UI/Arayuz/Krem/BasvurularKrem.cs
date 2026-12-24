using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: Ekip › Başvurular ve kuralları (Ornek 3, 11). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/BasvurularKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiKayitlar) görünür. Bitince: new BasvurularKrem().</summary>
        static UiSekme BasvurularKremKur() => null;

        class BasvurularKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
