using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: Şirket › İstatistik (Ornek 20, 21). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/IstatistikKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiIstatistik, UiAnalitik) görünür. Bitince: new IstatistikKrem().</summary>
        static UiSekme IstatistikKremKur() => null;

        class IstatistikKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
