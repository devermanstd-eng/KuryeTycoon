using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: Ekip › Destek (Ornek 13). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/DestekKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiDestek) görünür. Bitince: new DestekKrem().</summary>
        static UiSekme DestekKremKur() => null;

        class DestekKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
