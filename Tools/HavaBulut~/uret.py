"""Bulut mesh'lerini önceden üretir: Resources/YeniSehir/hava_bulut.bytes (gzip, ~1,3 MB). Oyun açılışta hesaplamaz, yalnız okur.
Biçimin tek kaynağı Scripts/World/HavaModelleri.cs > Bulut: o kod burada C++'a çevrilip derlenir. Bulut biçimi değişince yeniden çalıştır:
    python3 uret.py        (g++ gerekir, birkaç saniye)
Klasör adı ~ ile biter: Unity içe aktarmaz."""
import gzip, os, re, subprocess, tempfile
BURA = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.join(BURA, "..", "..")
s = open(os.path.join(KOK, "Scripts/World/HavaModelleri.cs"), encoding="utf-8").read()
b = s[s.index("        static void Top(List<Vector4>"):s.index("        // ================================================================ ÇOĞALTMA")]
b = re.sub(r"///.*", "", b)
for a, c in [("List<Vector4> k", "L4&k"), ("var k = new List<Vector4>();", "L4 k;"), ("Zar z", "Zar&z"), ("var z = new Zar(101 + tur * 37);", "Zar z(101 + tur * 37);"),
             ("k.Count", "(int)k.size()"), ("k.Add(new Vector4(x, y, z, r))", "k.push_back(Vector4(x, y, z, r))"), ("new Vector3(", "Vector3("), ("Mathf.", "M_::"),
             ("Vector3.Normalize(", "Normalize("), ("Vector3.SqrMagnitude(", "SqrM("), ("var alan = new float[nx * ny * nz];", "vector<float> alan(nx*ny*nz);"),
             ("var no = new int[nx * ny * nz];", "vector<int> no(nx*ny*nz,-1);"), ("var ag = new Ag();", "Ag ag;"), ("var p = ", "Vector3 p = "),
             ("var renk = new Color32(", "Color32 renk = Color32("), ("public static Ag Bulut", "static Ag Bulut"), ("static void DortYonlu(Ag ag", "static void DortYonlu(Ag&ag"), ("(byte)", "(uint8_t)")]:
    b = b.replace(a, c)
b = re.sub(r"(?<![\w.])(\d+)f\b", r"\1.f", b)
with tempfile.TemporaryDirectory() as g:
    open(os.path.join(g, "b.inc"), "w").write(b)
    subprocess.check_call(["g++", "-O2", "-fpermissive", "-w", "-I" + g, os.path.join(BURA, "bulut.cpp"), "-o", os.path.join(g, "b")])
    subprocess.check_call([os.path.join(g, "b"), os.path.join(g, "h")])
    ham = open(os.path.join(g, "h"), "rb").read()
c = gzip.compress(ham, 9, mtime=0)
open(os.path.join(KOK, "Resources/YeniSehir/hava_bulut.bytes"), "wb").write(c)
print(len(ham), "→", len(c))
