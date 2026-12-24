using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: İşletme › Kampanya (Ornek 17). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/KampanyaKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiKampanyalar) görünür. Bitince: new KampanyaKrem().</summary>
        static UiSekme KampanyaKremKur() => null;

        class KampanyaKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
