using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace KuryeTycoon
{
    /// <summary>Krem arayüz: Siparişler: Bekleyen · Yolda · Biten (Ornek 1). Ortak parçalar: KremBilesen.cs. Stil: Resources/UI/Arayuz/Krem/SiparislerKrem.uss.</summary>
    public partial class GameUI
    {
        /// <summary>null: pencere henüz hazır değil, eski sınıf (UiSiparisler) görünür. Bitince: new SiparislerKrem().</summary>
        static UiSekme SiparislerKremKur() => null;

        class SiparislerKrem : KremSekme
        {
            protected override void Kur() { }
            public override void Yenile() { }
        }
    }
}
