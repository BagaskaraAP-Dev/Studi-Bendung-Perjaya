# Copyright (C) 2026 Bagaskara Amukti Palapa
"""Koneksi COM ke AutoCAD dan alat gambar. Satuan gambar meter, tiap lembar A3 punya skala sendiri."""
import math, time
import pythoncom, win32com.client

SIBUK = (-2147418111, -2147417846)
pythoncom.CoInitialize()


def R(fn, kali=400, jeda=0.15):
    for i in range(kali):
        try:
            return fn()
        except pythoncom.com_error as e:
            if e.hresult in SIBUK and i < kali - 1:
                time.sleep(jeda); continue
            raise
        except AttributeError as e:
            if "<unknown>" in str(e) and i < kali - 1:
                time.sleep(jeda); continue
            raise


def setp(e, nama, nilai):
    for i in range(200):
        try:
            setattr(e, nama, nilai); return e
        except pythoncom.com_error as x:
            if x.hresult not in SIBUK: raise
        except AttributeError:
            e = win32com.client.Dispatch(e._oleobj_)
        time.sleep(0.1)
    raise RuntimeError(nama)


def sambung():
    """Pakai AutoCAD yang terbuka, atau nyalakan lewat COM."""
    try:
        return win32com.client.GetActiveObject("AutoCAD.Application")
    except pythoncom.com_error:
        a = win32com.client.Dispatch("AutoCAD.Application"); setp(a, "Visible", True)
        for _ in range(120):
            try:
                if a.GetAcadState().IsQuiescent: break
            except (pythoncom.com_error, AttributeError): pass
            time.sleep(1)
        return a


app = sambung()
doc = ms = None


def pakai(d):
    global doc, ms
    doc = d; ms = R(lambda: d.ModelSpace)


def dbl(v): return win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, [float(a) for a in v])
def objs(v): return win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, list(v))


LAPIS = {  # nama: (warna ACI, tebal garis 1/100 mm)
    "BINGKAI": (7, 50), "TEKS": (7, 18), "DIMENSI": (7, 13), "BETON": (7, 50), "BETON-TIPIS": (7, 18),
    "ARSIR": (8, 9), "AIR": (5, 25), "AIR-ISI": (7, 0), "TANAH": (34, 25), "BATU": (8, 13), "BAJA": (30, 30),
    "AS": (1, 13), "GAYA": (1, 35), "REMBESAN": (4, 35), "SIAR": (6, 30),
}


class Lembar:
    """Satu lembar A3. mm(x, y) mengubah posisi kertas ke koordinat gambar."""
    W, H = 420.0, 297.0

    def __init__(self, no, judul, skala, x0, total):
        self.no, self.judul, self.skala, self.k, self.x0 = no, judul, skala, skala / 1000.0, x0
        self.total = total
        self.bingkai()

    def mm(self, x, y): return self.x0 + x * self.k, y * self.k

    def lay(self, e, L): return setp(e, "Layer", L)

    def garis(self, p, q, L, lt=None):
        e = self.lay(R(lambda: ms.AddLine(dbl((*p, 0)), dbl((*q, 0)))), L)
        return self.tipe(e, lt) if lt else e

    def tipe(self, e, lt):
        e = setp(e, "Linetype", lt); return setp(e, "LinetypeScale", self.k * (0.35 if lt == "CENTER" else 0.3))

    def pl(self, pts, L, tutup=False, lt=None):
        e = R(lambda: ms.AddLightWeightPolyline(dbl([c for p in pts for c in p])))
        if tutup: e = setp(e, "Closed", True)
        e = self.lay(e, L)
        return self.tipe(e, lt) if lt else e

    def kotak(self, a, b, L): return self.pl([a, (b[0], a[1]), b, (a[0], b[1])], L, True)

    def lingkar(self, p, r, L): return self.lay(R(lambda: ms.AddCircle(dbl((*p, 0)), float(r))), L)

    def busur(self, p, r, a, b, L): return self.lay(R(lambda: ms.AddArc(dbl((*p, 0)), float(r), math.radians(a), math.radians(b))), L)

    def arsir(self, luar, pola="ANSI31", rapat=2.0, L="ARSIR", rgb=None, sudut=0.0):
        """rapat = jarak garis arsir dalam mm kertas."""
        h = R(lambda: ms.AddHatch(0, "SOLID" if rgb else pola, True))
        R(lambda: h.AppendOuterLoop(objs([luar])))
        if rgb:
            c = R(lambda: app.GetInterfaceObject("AutoCAD.AcCmColor.26")); c.SetRGB(*rgb); h = setp(h, "TrueColor", c)
        else:
            h = setp(h, "PatternScale", self.k * rapat / (3.175 if pola.startswith("ANSI") else 1.0))
            if sudut: h = setp(h, "PatternAngle", math.radians(sudut))
        R(lambda: h.Evaluate())
        return self.lay(h, L)

    def teks(self, s, p, t=2.2, L="TEKS", rata="l", putar=0.0):
        e = R(lambda: ms.AddText(s, dbl((*p, 0)), t * self.k))
        if rata != "l":
            e = setp(e, "Alignment", {"c": 1, "r": 2, "mc": 10, "ml": 9, "mr": 11, "tc": 7}[rata]); e = setp(e, "TextAlignmentPoint", dbl((*p, 0)))
        if putar: e = setp(e, "Rotation", math.radians(putar))
        return self.lay(e, L)

    def paragraf(self, s, p, lebar, t=2.4, L="TEKS"):
        e = R(lambda: ms.AddMText(dbl((*p, 0)), lebar * self.k, s)); e = setp(e, "Height", t * self.k)
        return self.lay(e, L)

    def dimh(self, x1, x2, z, zg, teks=None):
        return self._dim((x1, z), (x2, z), ((x1 + x2) / 2, zg), 0.0, teks)

    def dimv(self, z1, z2, x, xg, teks=None):
        return self._dim((x, z1), (x, z2), (xg, (z1 + z2) / 2), math.pi / 2, teks)

    def _dim(self, a, b, c, sudut, teks):
        e = R(lambda: ms.AddDimRotated(dbl((*a, 0)), dbl((*b, 0)), dbl((*c, 0)), sudut))
        e = self.lay(e, "DIMENSI")
        for n, v in (("ScaleFactor", self.k), ("TextHeight", 1.9), ("ArrowheadSize", 1.4), ("ExtensionLineExtend", 1.0), ("ExtensionLineOffset", 1.2),
                     ("TextGap", 0.6), ("PrimaryUnitsPrecision", 2), ("VerticalTextPosition", 1), ("TextInside", True), ("SuppressTrailingZeros", False), ("DecimalSeparator", ",")):
            e = setp(e, n, v)
        if teks: e = setp(e, "TextOverride", teks)
        return e

    def dimhs(self, xs, z, zg): [self.dimh(a, b, z, zg) for a, b in zip(xs, xs[1:])]

    def elev(self, x, z, nilai, arah=1, L="TEKS", awal=""):
        """Bendera elevasi: segitiga kecil, garis, dan angka."""
        k = self.k
        self.pl([(x, z), (x - 1.0 * k, z + 1.7 * k), (x + 1.0 * k, z + 1.7 * k)], L, True)
        self.garis((x, z), (x + arah * 13 * k, z), L)
        self.teks(f"{awal}+{nilai:.2f}".replace(".", ","), (x + arah * 1.8 * k, z + 0.6 * k), 1.9, L, "l" if arah > 0 else "r")

    def panah(self, p, q, L="GAYA", kepala=2.6):
        a = math.atan2(q[1] - p[1], q[0] - p[0]); h = kepala * self.k
        self.garis(p, q, L)
        t = self.pl([q, (q[0] - h * math.cos(a - .3), q[1] - h * math.sin(a - .3)), (q[0] - h * math.cos(a + .3), q[1] - h * math.sin(a + .3))], L, True)
        self.arsir(t, rgb=(200, 20, 20) if L == "GAYA" else (20, 90, 180), L=L)

    def tunjuk(self, p, q, s, t=2.2):
        """Penunjuk: titik di objek, garis, teks. s boleh berisi beberapa baris."""
        k = self.k; arah = 1 if q[0] >= p[0] else -1
        self.lingkar(p, 0.5 * k, "TEKS"); self.garis(p, q, "TEKS"); e = (q[0] + arah * 3 * k, q[1]); self.garis(q, e, "TEKS")
        for i, b in enumerate(s.split("\n")):
            self.teks(b, (e[0] + arah * 1 * k, e[1] - (0.8 + i * (t + 1.1)) * k), t, "TEKS", "l" if arah > 0 else "r")

    def muka_air(self, x1, x2, z, teks=None, xt=None):
        k = self.k; self.garis((x1, z), (x2, z), "AIR"); xt = (x1 + x2) / 2 if xt is None else xt
        self.pl([(xt, z), (xt - 1.4 * k, z + 2.2 * k), (xt + 1.4 * k, z + 2.2 * k)], "AIR", True)
        for i in (1, 2): self.garis((xt - (2.2 - .7 * i) * k, z - .9 * i * k), (xt + (2.2 - .7 * i) * k, z - .9 * i * k), "AIR")
        if teks: self.teks(teks, (xt + 2.4 * k, z + 0.8 * k), 2.0, "AIR")

    def judul_gambar(self, x, y, s, skala=True):
        """x, y dalam mm kertas."""
        a = self.mm(x, y); self.teks(s, a, 3.4)
        self.garis(self.mm(x, y - 1.6), self.mm(x + len(s) * 3.0, y - 1.6), "TEKS")
        if skala: self.teks(f"SKALA 1:{self.skala}", self.mm(x, y - 5.4), 2.2)

    def bingkai(self):
        m = self.mm
        self.kotak(m(0, 0), m(420, 297), "BETON-TIPIS"); self.kotak(m(12, 8), m(412, 289), "BINGKAI")
        self.kotak(m(12, 8), m(412, 24), "BINGKAI")
        for x in (150, 262, 330, 372): self.garis(m(x, 8), m(x, 24), "BETON-TIPIS")
        self.teks("STUDI BENDUNG PERJAYA, OKU TIMUR", m(15, 17.6), 3.0); self.teks("Digambar ulang dari gambar as-built untuk belajar, bukan dokumen resmi", m(15, 11.6), 2.0)
        self.teks(self.judul, m(153, 14.8), 2.7)
        self.teks("Bagaskara Amukti Palapa, 261420008", m(265, 18.4), 2.0); self.teks("Teknik Informatika semester 1", m(265, 14.6), 2.0); self.teks("Universitas Bina Darma", m(265, 10.8), 2.0)
        self.teks("Tanggal", m(333, 18.6), 1.8); self.teks("27 Desember 2026", m(333, 12.2), 2.3)
        self.teks("Lembar", m(375, 18.6), 1.8); self.teks(f"S-{self.no:02d} / {self.total:02d}", m(375, 11.6), 3.2)


class Pandang:
    """Meletakkan gambar berkoordinat asli (x, z) ke posisi kertas tertentu, skala lembar."""

    def __init__(self, lembar, px, py, xo, zo):
        self.l = lembar; a = lembar.mm(px, py); self.dx, self.dz = a[0] - xo, a[1] - zo

    def p(self, x, z): return x + self.dx, z + self.dz
    def ps(self, pts): return [self.p(*q) for q in pts]


def siapkan(d):
    pakai(d)
    for n, v in (("INSUNITS", 6), ("MEASUREMENT", 1), ("LTSCALE", 1.0), ("OSMODE", 0), ("LWDISPLAY", 1), ("DIMDSEP", ",")):
        try: R(lambda: d.SetVariable(n, v))
        except Exception: pass
    for lt in ("CENTER", "DASHED", "HIDDEN"):
        try: R(lambda: d.Linetypes.Load(lt, "acadiso.lin"))
        except pythoncom.com_error: pass
    for n, (w, t) in LAPIS.items():
        l = R(lambda: d.Layers.Add(n)); l = setp(l, "Color", w); l = setp(l, "Lineweight", t)
    s = R(lambda: d.TextStyles.Item("Standard")); s = setp(s, "fontFile", "simplex.shx"); s = setp(s, "Width", 0.9)
    s = R(lambda: d.DimStyles.Item("ISO-25")) if any(R(lambda: d.DimStyles.Item(i).Name) == "ISO-25" for i in range(d.DimStyles.Count)) else None
    if s: setp(d, "ActiveDimStyle", s)
