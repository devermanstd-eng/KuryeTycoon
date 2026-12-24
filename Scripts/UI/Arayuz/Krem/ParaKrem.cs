using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: Şirket › Para (Ornek 18, 19, 24). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/ParaKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiFinans) görünür. Bitince: new ParaKrem().</summary>
        static UiSekme ParaKremKur() => null;

        class ParaKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
