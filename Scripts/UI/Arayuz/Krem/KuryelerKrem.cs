using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: Ekip › Kuryeler (Ornek 2). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/KuryelerKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiKuryeler) görünür. Bitince: new KuryelerKrem().</summary>
        static UiSekme KuryelerKremKur() => null;

        class KuryelerKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
