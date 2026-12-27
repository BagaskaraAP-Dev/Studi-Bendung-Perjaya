# Copyright (C) 2026 Bagaskara Amukti Palapa
"""Menggambar 10 lembar Bendung Perjaya di AutoCAD dari data_bendung.py."""
import json, random, sys, time
from pathlib import Path
AKAR = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(AKAR), str(AKAR / "hitungan")]
from data_bendung import *
from lib_acad import *
import lib_acad as A
import hitung

from skala import N, SKALA, X0
HAS = hitung.out
koma = lambda v, d=2: f"{v:.{d}f}".replace(".", ",")
def ribu(v): return f"{v:,.0f}".replace(",", ".")


def dalam(p, poli):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poli, poli[1:] + poli[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c


def batu(V, poli, d=0.72, benih=3, batas=1e9):
    r = random.Random(benih); xs = [p[0] for p in poli]; zs = [p[1] for p in poli]; z = min(zs) + d * .45; baris = 0
    while z < max(zs):
        x = min(xs) + d * (.5 if baris % 2 else .95)
        while x < min(max(xs), batas):
            c = (x + r.uniform(-.06, .06) * d, z + r.uniform(-.05, .05) * d)
            if all(dalam((c[0] + a, c[1] + b), poli) for a, b in ((-.24 * d, 0), (.24 * d, 0), (0, .24 * d), (0, -.24 * d))):
                n = r.choice((5, 6, 7)); f = r.random() * 6.28
                V.l.pl(V.ps([(c[0] + d * r.uniform(.38, .49) * math.cos(f + 6.283 * i / n), c[1] + d * r.uniform(.36, .46) * math.sin(f + 6.283 * i / n)) for i in range(n)]), "BATU", True)
            x += d * 1.0
        z += d * .9; baris += 1


def tanah(V, x1, x2, z):
    """Garis tanah dasar dengan tanda miring."""
    k = V.l.k; V.l.garis(V.p(x1, z), V.p(x2, z), "TANAH"); x = x1 + 2 * k
    while x < x2:
        for j in range(3): V.l.garis(V.p(x + j * 1.1 * k, z), V.p(x + j * 1.1 * k - 1.6 * k, z - 1.6 * k), "TANAH")
        x += 9 * k


def air(V, pts, muka=None):
    h = V.l.pl(V.ps(pts), "AIR-ISI", True); V.l.arsir(h, rgb=(214, 232, 245), L="AIR-ISI")


def atas(V, tp, pintu=True, naik=0.0):
    """Pilar, menara, rumah pintu, jembatan, dan pintu di belakang bidang potong."""
    p = profil(tp); l = V.l; z0 = p["kolam"]
    l.pl(V.ps([(PILAR_AWAL, lantai_depan(tp)), (PILAR_AWAL, PUNCAK_PILAR), (PILAR_ATAS, PUNCAK_PILAR), (PILAR_BAWAH, z0)]), "BETON-TIPIS")
    for x in (5.5, 10.5): l.garis(V.p(x, PUNCAK_PILAR), V.p(x, 89.0), "BETON-TIPIS")
    l.pl(V.ps([(5.0, 89.0), (3.5, 89.5), (3.5, 90.5), (12.5, 90.5), (12.5, 89.5), (11.0, 89.0)]), "BETON-TIPIS", True)
    l.kotak(V.p(3.9, 90.5), V.p(12.1, 93.6), "BETON-TIPIS"); l.kotak(V.p(3.3, 93.6), V.p(12.7, 94.1), "BETON")
    for x in (6.0, 7.0, 8.0, 9.0): l.kotak(V.p(x, 91.4), V.p(x + 1, 92.9), "BETON-TIPIS")
    b = l.pl(V.ps([(14.8, 83.8), (20.8, 83.8), (20.8, 83.4), (20.2, 83.4), (20.2, 82.6), (15.4, 82.6), (15.4, 83.4), (14.8, 83.4)]), "BETON", True); l.arsir(b, rapat=1.0)
    for x in (14.9, 20.7): l.garis(V.p(x, 83.8), V.p(x, 84.8), "BAJA")
    l.garis(V.p(AS_PINTU, z0 - 7), V.p(AS_PINTU, 96), "AS", "CENTER")
    if pintu:
        m = p["mercu"] + naik; t = PUNCAK_PINTU - p["mercu"]
        if tp == "P": m = 75.7 + naik; t = 4.2
        g = l.kotak(V.p(7.6, m), V.p(8.4, m + t), "BAJA"); l.arsir(g, rapat=0.7, L="BAJA")
        l.garis(V.p(8, m + t), V.p(8, 90.5), "BAJA", "DASHED")
        if tp == "P":
            g = l.kotak(V.p(7.7, 73.0 + naik * .4), V.p(8.3, 75.0 + naik * .4), "BAJA"); l.arsir(g, rapat=0.7, L="BAJA")


def tubuh(V, tp, hulu=-40.0, hilir=80.0, isi=True, rapat=1.6):
    p = profil(tp); l = V.l; zd = lantai_depan(tp); u = p["ujung_ambang"]
    for poli in (poligon_lantai_hulu(tp), poligon_badan(tp), poligon_kolam(tp)):
        e = l.pl(V.ps(poli), "BETON", True)
        if isi: l.arsir(e, rapat=rapat)
    if tp == "P":
        s = l.kotak(V.p(1, 75.0), V.p(13.5, 75.7), "BETON"); l.arsir(s, rapat=0.8)
    # bronjong hulu
    x = -20.0
    zb = zd + 1.0
    l.pl(V.ps([(-15.5, zd), (-20, zb)]), "BATU")
    while x > hulu:
        a = max(x - 2, hulu); l.kotak(V.p(a, zb - .5), V.p(x, zb), "BATU"); l.garis(V.p(a, zb - .5), V.p(x, zb), "BATU"); x -= 2
    # batu kosong hilir
    bt = [(min(a, hilir), b) for a, b in poligon_batu(tp)]
    l.pl(V.ps(bt), "BATU", True); a = p["ambang"]
    batu(V, [(u, a), (u + 10, a + 2), (u + 15, a + 2), (u + 15, a), (u + 8, a), (u + 2, p["kolam"] - 2), (u, p["kolam"] - 2)], batas=hilir - .35)
    if hilir > u + 16: batu(V, [(u + 15, a + 1), (u + 15, a + 2), (min(u + 85, hilir), a + 2), (min(u + 85, hilir), a + 1)])
    # siar
    l.garis(V.p(SIAR_BADAN, p["kolam"]), V.p(SIAR_BADAN, p["dasar"]), "SIAR"); m = (p["kaki_ambang"] + SIAR_BADAN) / 2
    l.garis(V.p(m, p["kolam"]), V.p(m, p["dasar"] + (p["kolam"] - 1.2 - p["dasar"]) * (m - SIAR_BADAN) / (u - 1 - SIAR_BADAN)), "SIAR")
    l.garis(V.p(0, zd), V.p(0, zd - 1.5), "SIAR")
    return p


# ------------------------------------------------------------------ lembar
def s01():
    L = Lembar(1, "JUDUL DAN DATA TEKNIS", SKALA[1], X0[1], N); m = L.mm
    L.teks("STUDI BENDUNG PERJAYA", m(24, 268), 9); L.teks("Kenapa bendung di Sungai Komering ini kokoh", m(24, 257), 4.5)
    L.teks("Desa Perjaya, Kecamatan Martapura, Kabupaten OKU Timur, Sumatera Selatan", m(24, 249.5), 2.8)
    def tabel(x, y, lebar, baris, t=2.2, tinggi=6.0):
        xs = [x]; [xs.append(xs[-1] + w) for w in lebar]
        for i in range(len(baris) + 1): L.garis(m(x, y - i * tinggi), m(xs[-1], y - i * tinggi), "BETON" if i in (0, 1, len(baris)) else "BETON-TIPIS")
        for a in xs: L.garis(m(a, y), m(a, y - len(baris) * tinggi), "BETON-TIPIS")
        for i, b in enumerate(baris):
            for a, s in zip(xs, b): L.teks(s, m(a + 1.6, y - i * tinggi - tinggi * .64), t)
    L.teks("Data teknis", m(24, 239), 3.4)
    tabel(24, 235, (72, 104), [("Bagian", "Ukuran"),
        ("Panjang bendung", "215,50 m"), ("Pintu pelimpah FG1-FG5", "5 buah, 20,00 x 2,90 m, mercu +77,00"), ("Pintu pelimpah FG6-FG7", "2 buah, 20,00 x 3,90 m, mercu +76,00"),
        ("Pintu pembilas SG1-SG3", "3 buah, 12,50 x 4,20 m, ambang +75,70"), ("Pintu bawah UG1-UG3", "3 buah, 12,50 x 2,00 m, ambang +73,00"), ("Pilar PD-1 sampai PD-11", "tebal 3,00 m, puncak +82,50"),
        ("Kolam olak FG1-FG3", "panjang 30 m, lantai +71,00, ambang ujung 2 m"), ("Kolam olak FG4-FG7", "panjang 40 m, lantai +70,00, ambang ujung 3 m"), ("Kolam olak pembilas", "panjang 50 m, lantai +69,50, ambang ujung 3 m"),
        ("Tangga ikan", "panjang 73,50 m, kemiringan 1:7"), ("Pengambilan irigasi", "5 pintu 7,50 x 3,00 m, rencana 81, maksimum 101 m3/dt"), ("Bak pengendap", "45 x 140 m, 3 bak tahap 1 dan 2 bak tahap 2"),
        ("Muka air normal dan banjir", "+79,70 dan +81,00"), ("Banjir rencana 100 tahunan", "2.200 m3/dt"), ("Konsultan dan kontraktor", "Nippon Koei dan P.T. Pembangunan Perumahan")])
    L.teks("Daftar gambar", m(222, 239), 3.4)
    tabel(222, 235, (22, 130, 26), [("No.", "Judul", "Skala"), ("S-01", "Judul dan data teknis", "-"), ("S-02", "Denah bendung", "1:750"), ("S-03", "Tampak depan A-A", "1:400"), ("S-04", "Potongan FG1-FG3 dan FG4-FG5", "1:400"),
        ("S-05", "Potongan FG6-FG7 dan pembilas", "1:400"), ("S-06", "Tubuh bendung dan kolam olak FG1-FG3", "1:250"), ("S-07", "Detail dinding halang, ambang ujung, pilar", "1:100"), ("S-08", "Jalur rembesan dan gaya angkat", "1:250"), ("S-09", "Gaya air dan loncat air", "1:400"), ("S-10", "Pengambilan dan bak pengendap", "1:2000")])
    L.teks("Catatan", m(222, 158), 3.4)
    for i, s in enumerate(("1. Ukuran dan elevasi dibaca dari gambar as-built yang dimuat di Lestari (2014), Jurnal Teknik", "    Hidraulik, lalu dicocokkan dengan jumlah panjang tiap bagian.", "2. Elevasi dalam meter terhadap datum gambar as-built. Ukuran dalam meter.",
        "3. Hasil baca yang tidak tertulis di gambar: tebal ujung lantai kolam 1,20 m, bentuk rumah pintu,", "    balok jembatan, alur pintu, dan dasar koperan hilir FG4-FG7 serta pembilas.", "4. Tulangan, mutu beton, dan jenis tanah fondasi tidak ada di sumber, jadi tidak digambar.", "5. Gambar ini untuk belajar. Jangan dipakai untuk pelaksanaan.")):
        L.teks(s, m(222, 151 - i * 5.2), 2.2)
    # tampak kecil
    V = Pandang(L, 24 + 90, 62, 0, 65)
    V2 = Pandang(L, 60, 60, 0, 65); tampak(V2, 0, 9, kecil=True); L.teks("Tampak dari hulu, skala 1:1000", m(60, 50), 2.4)


def tampak(V, i0, i1, kecil=False):
    l = V.l; B = bukaan(); P = pilar(); T = "BETON-TIPIS" if kecil else "BETON"
    kiri = DASAR_KIRI if i0 == 0 else B[i0][2] - 8; kanan = DASAR_KANAN if i1 == 9 else B[i1][2] + B[i1][3] + 8
    def tipe_y(y): return "A" if y < 61.5 else "B" if y < 153.5 else "P"
    batas = [kiri] + [b for b in (61.5, 153.5) if kiri < b < kanan] + [kanan]
    air(V, [(max(kiri, 0), 75), (min(kanan, 207.5), 75), (min(kanan, 207.5), 79.7), (max(kiri, 0), 79.7)])
    for a, b in zip(batas, batas[1:]):
        t = TIPE[tipe_y((a + b) / 2)]; l.pl(V.ps([(a, t["halang"]), (b, t["halang"])]), T); l.garis(V.p(a, t["dasar"]), V.p(b, t["dasar"]), "BETON-TIPIS", None if kecil else "DASHED")
    for b in batas[1:-1]:
        t1, t2 = TIPE[tipe_y(b - 1)], TIPE[tipe_y(b + 1)]; l.garis(V.p(b, t1["halang"]), V.p(b, t2["halang"]), T)
    for i in range(i0, i1 + 1):
        n, tp, y, w = B[i]; t = TIPE[tp]; mz = t["mercu"] if tp != "P" else 75.7
        l.garis(V.p(y, mz), V.p(y + w, mz), T); l.garis(V.p(y, 75.0), V.p(y + w, 75.0), "BETON-TIPIS")
        l.kotak(V.p(y, mz), V.p(y + w, PUNCAK_PINTU), "BAJA")
        if not kecil:
            l.garis(V.p(y, mz), V.p(y + w, PUNCAK_PINTU), "BAJA"); l.garis(V.p(y, PUNCAK_PINTU), V.p(y + w, mz), "BAJA"); l.teks(n, V.p(y + w / 2, 80.5), 2.2, "TEKS", "c")
        if tp == "P":
            l.kotak(V.p(y, 73.0), V.p(y + w, 75.0), "BAJA"); l.garis(V.p(y, 73.0), V.p(y + w, 75.0), "BAJA") if not kecil else None
        l.kotak(V.p(y, 82.8), V.p(y + w, 83.8), "BETON-TIPIS"); l.garis(V.p(y, 84.8), V.p(y + w, 84.8), "BAJA"); l.garis(V.p(y - (0 if i > i0 else 0), 90.5), V.p(y + w, 90.5), "BETON-TIPIS"); l.garis(V.p(y, 91.5), V.p(y + w, 91.5), "BAJA")
        if not kecil:
            j = y + 1.5
            while j < y + w: l.garis(V.p(j, 83.8), V.p(j, 84.8), "BAJA"); j += 2.5
    for i in range(i0, i1 + 2):
        c = P[i]; tp = TIPE_PINTU[min(i, 9)]
        if c < kiri - 1 or c > kanan + 1: continue
        bawah = 75.0 if i < 7 else 73.0
        l.kotak(V.p(c - 1.5, bawah), V.p(c + 1.5, 82.5), T); l.kotak(V.p(c - 1.3, 82.5), V.p(c + 1.3, 89.0), "BETON-TIPIS")
        l.pl(V.ps([(c - 1.5, 89.0), (c - 3, 89.6), (c - 3, 93.6), (c + 3, 93.6), (c + 3, 89.6), (c + 1.5, 89.0)]), "BETON-TIPIS", True); l.kotak(V.p(c - 3.3, 93.6), V.p(c + 3.3, 94.1), T)
        l.kotak(V.p(c - 1.8, 91.2), V.p(c + 1.8, 92.8), "BETON-TIPIS")
        if not kecil: l.garis(V.p(c, 63.5), V.p(c, 96.5), "AS", "CENTER"); l.lingkar(V.p(c, 98.3), 1.7, "TEKS"); l.teks(f"{i+1}", V.p(c, 98.3), 2.2, "TEKS", "mc")
    for y in SIAR_J1:
        if kiri < y < kanan and not kecil:
            t = TIPE[tipe_y(y - .1)]; atas_z = 77 if y < 107 else 76 if y < 153 else 73
            l.garis(V.p(y, t["halang"]), V.p(y, atas_z), "SIAR", "DASHED")


def s02():
    L = Lembar(2, "DENAH BENDUNG", SKALA[2], X0[2], N); m = L.mm; V = Pandang(L, 62, 124, 0, 0)
    q = lambda y, x: V.p(y, x)
    B, P = bukaan(), pilar()
    kel = [("A", 0, 67.5), ("B", 67.5, 159.5), ("P", 159.5, 207.5)]
    air(V, [(0, -62), (215.5, -62), (215.5, 0), (0, 0)])
    for tp, a, b in kel:
        p = profil(tp); zz = min(p["ujung_ambang"] + 85, 118)
        h = L.pl([q(a, p["ujung_ambang"]), q(b, p["ujung_ambang"]), q(b, p["ujung_ambang"] + 15), q(a, p["ujung_ambang"] + 15)], "BATU", True); batu(V, [(a, p["ujung_ambang"]), (b, p["ujung_ambang"]), (b, p["ujung_ambang"] + 15), (a, p["ujung_ambang"] + 15)], d=1.9, benih=ord(tp))
        L.kotak(q(a, -20), q(b, 0), "BETON-TIPIS")
        for x_, la in ((p["kaki_ambang"], "BETON-TIPIS"), (p["ujung_ambang"] - 1, "BETON"), (p["ujung_ambang"], "BETON"), (28.5, "SIAR")): L.garis(q(a, x_), q(b, x_), la)
        i = 1
        while p["kaki_ambang"] - 0 + i * .9 < p["ujung_ambang"] - 1: L.garis(q(a, p["kaki_ambang"] + i * .9), q(b, p["kaki_ambang"] + i * .9), "ARSIR"); i += 1
        L.kotak(q(a, 26), q(b, p["ujung_ambang"]), "BETON")
        L.teks(f"lantai kolam +{koma(p['kolam'])}", q((a + b) / 2, (28.5 + p["kaki_ambang"]) / 2 + 1), 2.2, "TEKS", "c")
        L.teks(f"ambang ujung +{koma(p['ambang'])}", q((a + b) / 2, (28.5 + p["kaki_ambang"]) / 2 - 3), 2.2, "TEKS", "c")
    for n, tp, y, w in B:
        p = profil(tp)
        for x_ in (0, p["awal_mercu"], p["akhir_mercu"], p["kaki_mercu"]): L.garis(q(y, x_), q(y + w, x_), "BETON-TIPIS")
        L.kotak(q(y, 7.6), q(y + w, 8.4), "BAJA"); L.garis(q(y, 14.8), q(y + w, 14.8), "BETON"); L.garis(q(y, 20.8), q(y + w, 20.8), "BETON")
        L.teks(n, q(y + w / 2, 3.6), 2.2, "TEKS", "c")
    for c in P:
        L.garis(q(c - 1.5, 2.5), q(c - 1.5, 24.5), "BETON"); L.garis(q(c + 1.5, 2.5), q(c + 1.5, 24.5), "BETON"); L.busur(q(c, 2.5), 1.5, 180, 360, "BETON"); L.busur(q(c, 24.5), 1.5, 0, 180, "BETON")
        L.kotak(q(c - 3, 3.5), q(c + 3, 12.5), "BETON-TIPIS")
    for y in SIAR_J1: L.garis(q(y, 0), q(y, 28.5), "SIAR", "DASHED")
    L.garis(q(-12, 14.8), q(-3, 14.8), "BETON"); L.garis(q(-12, 20.8), q(-3, 20.8), "BETON"); L.garis(q(207.5, 14.8), q(238, 14.8), "BETON"); L.garis(q(207.5, 20.8), q(238, 20.8), "BETON")
    # pangkal dan tebing
    for s, y0 in ((-1, 0.0), (1, 215.5)):
        L.garis(q(y0, -62), q(y0, 118), "BETON"); L.garis(q(y0 + s * 11, -62), q(y0 + s * 11, 118), "TANAH"); x_ = -60
        while x_ < 118:
            if not (12 < x_ < 23) and not (s > 0 and -62 < x_ < -12): L.garis(q(y0, x_), q(y0 + s * (11 if int(x_ / 3) % 2 else 6), x_), "ARSIR")
            x_ += 3
    # tangga ikan
    L.garis(q(207.5, 0), q(207.5, 74.5), "BETON"); x_ = 1.0
    while x_ <= 74.5: L.garis(q(207.5, x_), q(215.5, x_), "BETON-TIPIS"); x_ += 3.5
    L.kotak(q(159, 26), q(160, 77.5), "BETON"); L.kotak(q(159, -53), q(160, 1), "BETON")
    # pengambilan di tebing kanan
    x_ = -60.0
    for i in range(5):
        L.kotak(q(215.5, x_), q(224.5, x_ - 0 + 0), "BETON") if False else None
        L.kotak(q(214.5, x_), q(225, x_ + 1.5), "BETON"); L.kotak(q(219.2, x_ + 1.5), q(220.0, x_ + 9.0), "BAJA"); x_ += 9.0
    L.kotak(q(214.5, x_), q(225, x_ + 1.5), "BETON")
    L.panah(q(205, -38), q(235, -38), "AIR", 3.2)
    # ukuran
    xs = [B[0][2]]; [xs.extend([b[2] + b[3], b[2] + b[3] + 3]) for b in B]; xs.append(215.5)
    g = lambda y, x_: V.p(y, x_)
    for a, b in zip(xs, xs[1:]):
        if b - a > 4: L.dimh(g(a, 0)[0], g(b, 0)[0], g(0, -20)[1], g(0, -29)[1])
    L.dimh(g(0, 0)[0], g(159.5, 0)[0], g(0, -20)[1], g(0, -36.5)[1], "bagian pintu pelimpah 159,50"); L.dimh(g(159.5, 0)[0], g(207.5, 0)[0], g(0, -20)[1], g(0, -36.5)[1], "pembilas 48,00"); L.dimh(g(0, 0)[0], g(215.5, 0)[0], g(0, -20)[1], g(0, -44)[1])
    for z1, z2 in ((-20, 0), (0, 28.5), (28.5, 57.5), (57.5, 72.5)): L.dimv(g(0, z1)[1], g(0, z2)[1], g(0, 0)[0], g(-19, 0)[0])
    # keterangan
    L.panah(q(60, -60), q(60, -46), "AIR", 3.2); L.teks("arah aliran Sungai Komering", q(63, -56), 2.4, "AIR")
    for p1, p2, s in (((112, 17.8), (112, 101), "jembatan bendung, jalur 5,00 m"), ((211.5, 50), (226, 96), "tangga ikan 1:7"), ((30, 66), (18, 92), "batu kosong"), ((80, 28.5), (62, 101), "siar badan dan kolam"), ((160, 60), (172, 110), "dinding pemisah")):
        L.tunjuk(q(*p1), q(*p2), s)
    L.teks("ke bak pengendap", q(236, -39), 2.2, "AIR"); L.teks("5 pintu pengambilan", q(230, -20), 2.2)
    # utara
    c = m(392, 262); L.lingkar(c, 6 * L.k, "TEKS"); L.panah((c[0], c[1] - 6 * L.k), (c[0], c[1] + 9 * L.k), "TEKS"); L.teks("U", (c[0], c[1] + 10.5 * L.k), 3.2, "TEKS", "c")
    L.judul_gambar(20, 32.5, "DENAH BENDUNG")


def s03():
    L = Lembar(3, "TAMPAK DEPAN A-A, DARI HULU", SKALA[3], X0[3], N); m = L.mm; B = bukaan()
    V = Pandang(L, 74, 178, 0, 65); tampak(V, 0, 3)
    xs = [0]; [xs.extend([b[2] + b[3], b[2] + b[3] + 3]) for b in B[:4]]
    L.dimhs([V.p(a, 0)[0] for a in xs[:-1]], V.p(0, 94)[1], V.p(0, 102)[1])
    s = [DASAR_KIRI] + SIAR_J1[:5]; L.dimhs([V.p(a, 0)[0] for a in s], V.p(0, 65)[1], V.p(0, 61)[1])
    for z, n in ((65.5, 65.5), (67.0, 67.0), (77, 77), (79.9, 79.9), (82.5, 82.5), (83.8, 83.8), (90.5, 90.5)):
        if z != 65.5: L.elev(*V.p(-14, z), n, -1)
    L.muka_air(V.p(-10, 0)[0], V.p(0, 0)[0], V.p(0, 79.7)[1]); L.judul_gambar(20, 157, "PILAR 1 SAMPAI 5")
    V = Pandang(L, 74, 62, 92, 65); tampak(V, 4, 9)
    xs = [92]; [xs.extend([b[2] + b[3], b[2] + b[3] + 3]) for b in B[4:]]; xs.append(215.5)
    L.dimhs([V.p(a, 0)[0] for a in xs], V.p(0, 94)[1], V.p(0, 102)[1])
    s = SIAR_J1[4:] + [207.5, 215.5]; L.dimhs([V.p(a, 0)[0] for a in s], V.p(0, 65)[1], V.p(0, 61)[1])
    for z in (65.0, 66.0, 73.0, 75.7, 79.9, 82.5, 90.5): L.elev(*(V.p(219, z) if z not in (66.0,) else V.p(233, z)), z)
    L.tunjuk(V.p(130.5, 69), V.p(122, 57.5), "siar J-1 dengan water stop, tidak pernah tepat di bawah pilar"); L.tunjuk(V.p(200, 74), V.p(206, 57.5), "pintu bawah penguras pasir")
    L.judul_gambar(20, 34, "PILAR 5 SAMPAI 11")


def s0405(no, judul, a, b, nama):
    L = Lembar(no, judul, SKALA[no], X0[no], N)
    for (tp, py) in ((a, 172), (b, 58)):
        V = Pandang(L, 128, py, 0, 65); hu = -36.0; hi = 104.0; p = profil(tp); u = p["ujung_ambang"]; zd = lantai_depan(tp)
        air(V, [(hu, zd + 1), (-20, zd + 1), (-15.5, zd), (1, zd), (p["awal_mercu"], p["mercu"]), (7.6, p["mercu"]), (7.6, 79.7), (hu, 79.7)])
        zh = 75.0 if tp != "P" else 74.6
        kol = [(p["kaki_mercu"] - 2 * (zh - p["kolam"]), zh), (p["kaki_mercu"], p["kolam"]), (p["kaki_ambang"], p["kolam"]), (u - 1, p["ambang"]), (u, p["ambang"]), (u + (zh - p["ambang"]) * 5, zh)]
        air(V, kol)
        tubuh(V, tp, hu, hi); atas(V, tp)
        L.muka_air(V.p(hu, 0)[0], V.p(7.6, 0)[0], V.p(0, 79.7)[1], "muka air normal +79,70", V.p(-30, 0)[0]); L.garis(V.p(hu, 81), V.p(7.6, 81), "AIR", "DASHED"); L.teks("banjir +81,00", V.p(-28, 81.3), 1.9, "AIR")
        for x_, z in ((12.2 if tp != "C" else 14, p["mercu"]), (40, p["kolam"]), (u + 1, p["ambang"])): L.elev(*V.p(x_, z), z)
        L.teks("air hilir (contoh)", V.p(44, zh + .35), 1.9, "AIR"); L.elev(*V.p(-6, zd), zd, -1); L.elev(*V.p(24, 82.5), 82.5); L.elev(*V.p(22.5, 84.9), 83.8, awal=""); L.elev(*V.p(13.4, 90.5), 90.5)
        L.elev(*V.p(16, p["dasar"]), p["dasar"]); L.elev(*V.p(-2, p["halang"]), p["halang"], -1)
        xs = [-20, 0, 28.5, p["kaki_ambang"], u, u + 15]; L.dimhs([V.p(q, 0)[0] for q in xs], V.p(0, p["halang"])[1], V.p(0, 61.3)[1])
        L.dimh(V.p(p["kaki_mercu"], 0)[0], V.p(p["kaki_ambang"], 0)[0], V.p(0, p["kolam"])[1], V.p(0, 87.5)[1], f"panjang kolam olak {koma(p['panjang_kolam'])}")
        L.tunjuk(V.p(u + 26, p["ambang"] + 1.5), V.p(u + 24, 83), "batu kosong tebal 1,00 m\nsampai 85 m di hilir"); L.tunjuk(V.p(-27, zd + .7), V.p(-31, 69.5), "bronjong")
        if tp == "P": L.tunjuk(V.p(8, 74), V.p(-16, 88), "pintu bawah\nmenguras pasir"); L.tunjuk(V.p(8, 78), V.p(-16, 93.5), "pintu pembilas")
        L.judul_gambar(20, py - 14.5, nama[tp])


def s06():
    L = Lembar(6, "TUBUH BENDUNG DAN KOLAM OLAK FG1-FG3", SKALA[6], X0[6], N); V = Pandang(L, 118, 90, 0, 66)
    air(V, [(-24, 76), (-20, 76), (-15.5, 75), (1, 75), (3, 77), (7.6, 77), (7.6, 79.7), (-24, 79.7)]); air(V, [(14.5, 75), (22.5, 71), (52.5, 71), (56.5, 73), (57.5, 73), (67.5, 75)])
    tubuh(V, "A", -24, 71, rapat=2.0); atas(V, "A"); p = profil("A")
    L.muka_air(V.p(-24, 0)[0], V.p(7.6, 0)[0], V.p(0, 79.7)[1], "+79,70", V.p(-19, 0)[0])
    for x_, z, a in ((11.6, 77, 1), (34, 71, 1), (58.6, 73, 1), (-7, 75, -1), (24.6, 82.5, 1), (13.6, 90.5, 1), (14, 68, 1), (-2.4, 67, -1), (59.5, 69, 1)): L.elev(*V.p(x_, z), z, a)
    X = lambda *q: [V.p(a, 0)[0] for a in q]
    L.dimhs(X(-20, -15.5, 0, 28.5, 57.5), V.p(0, 67)[1], V.p(0, 63.2)[1]); L.dimhs(X(0, 3, 10.5, 22.5, 52.5, 56.5, 57.5), V.p(0, 67)[1], V.p(0, 60.6)[1]); L.dimh(*X(0, 57.5), V.p(0, 67)[1], V.p(0, 58)[1])
    L.dimh(*X(1, 23.5), V.p(0, 82.5)[1], V.p(0, 97.6)[1], "panjang pilar di puncak 22,50"); L.dimh(*X(14.8, 20.8), V.p(0, 84.8)[1], V.p(0, 86.6)[1]); L.dimh(*X(3.5, 12.5), V.p(0, 94)[1], V.p(0, 95.6)[1])
    L.dimv(V.p(0, 68)[1], V.p(0, 77)[1], V.p(5, 0)[0], V.p(5.2, 0)[0]); L.dimv(V.p(0, 68)[1], V.p(0, 71)[1], V.p(30.5, 0)[0], V.p(31.2, 0)[0]); L.dimv(V.p(0, 71)[1], V.p(0, 73)[1], V.p(52.5, 0)[0], V.p(50.5, 0)[0])
    for a, b, s in (((-10, 74.3), (-14, 70.6), "lantai hulu 1,50 m\nmemanjangkan rembesan"), ((.5, 67.6), (-14, 64.9), "dinding halang"), ((9, 73), (33, 95), "tubuh beton tebal 9,00 m\nberatnya menahan dorongan air"), ((28.5, 69.4), (34, 92), "siar dengan water stop"), ((40, 70), (40, 88.4), "lantai kolam olak\nmeredam energi air"), ((55, 72), (55, 84.6), "ambang ujung menahan\nloncat air di dalam kolam"), ((62, 73), (62, 79.6), "batu kosong")):
        L.tunjuk(V.p(*a), V.p(*b), s, 2.3)
    L.teks("1:2", V.p(16.5, 74.6), 2.2); L.judul_gambar(20, 40, "POTONGAN B-B, FG1-FG3")


def s07():
    L = Lembar(7, "DETAIL DINDING HALANG, AMBANG UJUNG, PILAR", SKALA[7], X0[7], N); K = L.k
    V = Pandang(L, 62, 118, 0, 66)
    kiri, kanan = -3.6, 6.0
    potong = lambda poli: [(min(max(a, kiri), kanan), b) for a, b in poli]
    air(V, [(kiri, 75), (1, 75), (3, 77), (kanan, 77), (kanan, 79), (kiri, 79)])
    e = L.pl(V.ps([(kiri, 75), (0, 75), (0, 73.5), (kiri, 73.5)]), "BETON", True); L.arsir(e, rapat=2.2)
    e = L.pl(V.ps([(0, 75), (1, 75), (3, 77), (kanan, 77), (kanan, 68), (1.5, 68), (1, 67), (0, 67)]), "BETON", True); L.arsir(e, rapat=2.2)
    L.lingkar(V.p(0, 74.25), .12, "SIAR"); L.garis(V.p(-.45, 74.25), V.p(.45, 74.25), "SIAR"); tanah(V, kiri, -.1, 73.4); tanah(V, 1.7, kanan, 67.95)
    X = lambda *q: [V.p(a, 0)[0] for a in q]; Z = lambda q: V.p(0, q)[1]
    L.dimhs(X(0, 1, 1.5), Z(67), Z(66.1)); L.dimv(Z(67), Z(68), X(0)[0], X(-1.0)[0]); L.dimv(Z(68), Z(73.5), X(0)[0], X(-1.0)[0]); L.dimv(Z(73.5), Z(75), X(-1.8)[0], X(-2.2)[0]); L.dimhs(X(1, 3), Z(77), Z(77.8))
    L.elev(*V.p(4.2, 77), 77.0); L.elev(*V.p(4.2, 68), 68.0); L.elev(*V.p(-1.7, 67), 67.0, -1)
    L.tunjuk(V.p(0, 74.25), V.p(-1.2, 70.6), "water stop", 2.4) if False else L.tunjuk(V.p(.1, 74.25), V.p(6.8, 72.6), "water stop di siar\nlantai hulu", 2.4); L.tunjuk(V.p(.5, 67.4), V.p(6.8, 70), "dinding halang beton\nturun 1,00 m di bawah\ndasar fondasi", 2.4)
    L.judul_gambar(24, 105, "DETAIL 1, DINDING HALANG")
    V = Pandang(L, 176, 170, 50.5, 68); p = profil("A")
    air(V, [(50.5, 71), (52.5, 71), (56.5, 73), (57.5, 73), (67.5, 75), (71.5, 75), (71.5, 76), (50.5, 76)])
    zb = 68 + 1.8 * (50.5 - 28.5) / 28
    e = L.pl(V.ps([(50.5, 71), (52.5, 71), (56.5, 73), (57.5, 73), (57.5, 69), (56.5, 69), (56.5, 69.8), (50.5, zb)]), "BETON", True); L.arsir(e, rapat=2.2)
    bt = [(min(a, 71.5), b) for a, b in poligon_batu("A")]; L.pl(V.ps(bt), "BATU", True); batu(V, bt, d=.72, benih=5)
    X = lambda *q: [V.p(a, 0)[0] for a in q]; Z = lambda q: V.p(0, q)[1]
    L.dimhs(X(52.5, 56.5, 57.5, 59.5, 67.5), Z(69), Z(67.9)); L.dimv(Z(71), Z(73), X(52.5)[0], X(51.6)[0]); L.dimv(Z(69), Z(73), X(57.5)[0], X(55.6)[0]); L.elev(*V.p(68.6, 75), 75.0); L.elev(*V.p(57.9, 73.35), 73.0); L.teks("1:5", V.p(63, 74.6), 2.4); L.teks("1:2", V.p(53.6, 72.2), 2.4)
    L.tunjuk(V.p(57, 70), V.p(53.4, 77.3), "koperan hilir", 2.4); L.tunjuk(V.p(60, 71.5), V.p(62, 77.3), "batu kosong, minimum 70 cm", 2.4); L.judul_gambar(180, 155, "DETAIL 2, AMBANG UJUNG DAN BATU KOSONG")
    V = Pandang(L, 80, 62, 0, 0); o = L.pl(V.ps([(2.5, -1.5), (24.5, -1.5)]), "BETON"); L.garis(V.p(2.5, 1.5), V.p(24.5, 1.5), "BETON"); L.busur(V.p(2.5, 0), 1.5, 90, 270, "BETON"); L.busur(V.p(24.5, 0), 1.5, 270, 90, "BETON")
    for s in (-1, 1):
        for x_, w, d in ((4.3, .5, .35), (8.0, 1.0, .5)): L.pl(V.ps([(x_ - w / 2, s * 1.5), (x_ - w / 2, s * (1.5 - d)), (x_ + w / 2, s * (1.5 - d)), (x_ + w / 2, s * 1.5)]), "BETON")
        g = L.kotak(V.p(7.75, s * 1.15), V.p(8.25, s * 2.5), "BAJA"); L.arsir(g, rapat=1.0, L="BAJA")
    L.kotak(V.p(5.5, -1.3), V.p(10.5, 1.3), "BETON-TIPIS"); L.garis(V.p(-1, 0), V.p(28, 0), "AS", "CENTER"); L.garis(V.p(14.8, -2.6), V.p(14.8, 2.6), "BETON-TIPIS", "DASHED"); L.garis(V.p(20.8, -2.6), V.p(20.8, 2.6), "BETON-TIPIS", "DASHED")
    X = lambda *q: [V.p(a, 0)[0] for a in q]; L.dimhs(X(1, 5.5, 10.5, 14.8, 20.8, 26), V.p(0, -1.5)[1], V.p(0, -3.3)[1]); L.dimv(V.p(0, -1.5)[1], V.p(0, 1.5)[1], X(24.5)[0], X(27.4)[0])
    L.tunjuk(V.p(8, 2.2), V.p(10.6, 3.2), "pintu baja", 2.4); L.teks("jembatan", V.p(16.2, .5), 2.4); L.teks("menara", V.p(5.9, .4), 2.4); L.judul_gambar(24, 36, "DETAIL 3, DENAH PILAR")


def s08():
    L = Lembar(8, "JALUR REMBESAN DAN GAYA ANGKAT, FG1-FG3", SKALA[8], X0[8], N); V = Pandang(L, 116, 160, 0, 66)
    air(V, [(-24, 76), (-20, 76), (-15.5, 75), (1, 75), (3, 77), (7.6, 77), (7.6, 79.7), (-24, 79.7)])
    tubuh(V, "A", -24, 71, isi=False)
    j, lv, lh = hitung.rembesan("A"); L.pl(V.ps([(a, b) for a, b, _ in j]), "REMBESAN"); g = L.kotak(V.p(7.6, 77), V.p(8.4, 79.9), "BAJA"); L.arsir(g, rapat=.8, L="BAJA")
    L.muka_air(V.p(-24, 0)[0], V.p(7.6, 0)[0], V.p(0, 79.7)[1], "+79,70", V.p(-18, 0)[0]); L.garis(V.p(20, 73), V.p(57, 73), "AIR", "DASHED"); L.teks("muka air hilir diambil +73,00 (terendah)", V.p(27, 73.5), 2.0, "AIR")
    geser = {1: (-2, 1), 2: (-2, -1.6), 3: (1.4, -1.8), 4: (1.9, -.4), 5: (0, -1.8), 6: (-1.7, -1.6), 7: (-2, -.6), 8: (.6, -1.9), 9: (2.4, -1.6), 10: (0, -2), 11: (-2, -1.6), 12: (-2, -1.9), 13: (2, -1.4)}
    for i, (a, b, _) in enumerate(j, 1):
        q = V.p(a, b); L.lingkar(q, .28, "REMBESAN"); d = geser.get(i, (0, -2)); L.teks(str(i), V.p(a + d[0] * .55, b + d[1] * .6), 2.1, "TEKS", "mc")
    # diagram gaya angkat di dasar tubuh
    z0 = 60.0; p = profil("A"); hs = []
    for a in (1.5, 8, 15, 22, 28.5): hs.append((a, hitung.tekanan(j, a, p["dasar"], MA_NORMAL, 73.0)))
    f = L.pl(V.ps([(1.5, z0)] + [(a, z0 - h) for a, h in hs] + [(28.5, z0)]), "GAYA", True); L.arsir(f, rgb=(252, 226, 222), L="GAYA")
    for a, h in hs: L.panah(V.p(a, z0 - h), V.p(a, z0)); L.teks(koma(h) + " m", V.p(a + .4, z0 - h - 1.0), 2.1)
    L.teks("Tinggi tekan air di dasar tubuh bendung (gaya angkat)", V.p(1.5, z0 + 1.0), 2.3)
    q = HAS["lane_A"]; s = HAS["stabil_A_normal"]
    baris = ["Metode Lane, KP-02 persamaan 6-14", f"Panjang vertikal   Lv = {koma(lv)} m", f"Panjang mendatar   Lh = {koma(lh)} m", f"Beda tinggi air    H = 79,70 - 73,00 = {koma(q['dH'])} m", f"CL = (Lv + Lh/3) / H = {koma(q['CL'])}", f"Tanpa lantai hulu, CL = {koma(q['CL_tanpa_lantai'])}", "",
             "Batas minimum KP-02 Tabel 6-5", "Pasir halus 7,0   pasir sedang 6,0", "Pasir kasar 5,0   kerikil halus 4,0", "", "Aman untuk pasir kasar dan kerikil.", "Jenis tanah fondasi tidak ada di sumber."]
    for i, b in enumerate(baris): L.teks(b, L.mm(258, 134 - i * 5.6), 2.5 if i in (0, 7) else 2.3)
    L.judul_gambar(20, 36, "REMBESAN DI BAWAH BENDUNG")


def s09():
    L = Lembar(9, "GAYA AIR DAN LONCAT AIR, FG1-FG3", SKALA[9], X0[9], N); s = HAS["stabil_A_normal"]; g = HAS["stabil_A_gempa"]; c = HAS["kolam_A"]
    V = Pandang(L, 112, 168, 0, 65)
    air(V, [(-32, 76), (-20, 76), (-15.5, 75), (1, 75), (3, 77), (7.6, 77), (7.6, 79.7), (-32, 79.7)]); air(V, [(18.5, 73), (22.5, 71), (52.5, 71), (56.5, 73)])
    tubuh(V, "A", -32, 75); atas(V, "A"); L.muka_air(V.p(-32, 0)[0], V.p(7.6, 0)[0], V.p(0, 79.7)[1], "+79,70", V.p(-28, 0)[0])
    for z in (78.6, 77.5, 76.4, 75.4): L.panah(V.p(-1 - (79.7 - z) * 1.6, z), V.p(-.4, z))
    L.garis(V.p(-.8, 79.7), V.p(-8.3, 75.2), "GAYA"); L.panah(V.p(12, 81.5), V.p(12, 73.5)); L.teks("W", V.p(12.6, 79.6), 3, "GAYA")
    for a in (4, 9, 14, 19, 24): L.panah(V.p(a, 63.6 + a * .03), V.p(a, 67.6))
    L.teks("U", V.p(26, 64.8), 3, "GAYA"); L.panah(V.p(22, 62.2), V.p(6, 62.2)); L.teks("gesekan dasar", V.p(22.8, 61.7), 2.2, "GAYA"); L.teks("dorongan air", V.p(-20, 77.4), 2.2, "GAYA")
    isi = ["Pintu ditutup, hilir hampir kering (paling berat)", f"Berat beton W = {ribu(s['W'])} kN/m", f"Gaya angkat U = {ribu(s['U'])} kN/m", f"Gaya dorong H = {ribu(s['H'])} kN/m", f"FK gelincir di kerikil = {koma(s['gelincir']['kerikil'],1)}, di pasir = {koma(s['gelincir']['pasir'],1)} (syarat 2,0)", f"FK gelincir saat gempa 0,1 g = {koma(g['gelincir']['kerikil'],2)} dan {koma(g['gelincir']['pasir'],2)} (syarat 1,25)", f"FK guling = {koma(s['fk_guling'],1)}. Resultan {koma(abs(s['e']))} m dari tengah, masih di dalam inti ({koma(s['inti'])} m)"]
    for i, b in enumerate(isi): L.teks(b, L.mm(262, 259 - i * 5.2), 2.35 if i else 2.6)
    L.judul_gambar(20, 158, "KONDISI NORMAL")
    V = Pandang(L, 112, 56, 0, 65); hu = 81.18; y1, y2 = c["y1"], c["y2"]
    prof = [(-32, hu), (-2, hu), (3, 80.7), (7, 79.9), (10.5, 79.2), (14, 76.6), (18, 73.9), (22, 71 + y1 + .1), (25, 71 + y1), (28, 72.9), (32, 74.9), (37, 76.6), (43, 77.7), (50, 78.1), (57.5, 78.2), (75, 78.2)]
    air(V, prof + [(75, 75), (67.5, 75), (57.5, 73), (56.5, 73), (52.5, 71), (22.5, 71), (10.5, 77), (3, 77), (1, 75), (-15.5, 75), (-20, 76), (-32, 76)])
    tubuh(V, "A", -32, 75); atas(V, "A", naik=6.3); e = L.pl(V.ps(prof), "AIR")
    for i, (a, b, r) in enumerate(((29.5, 72.6, .5), (33, 74.1, .75), (37.5, 75.4, .85), (42.5, 76.3, .8))): L.busur(V.p(a, b), r, 20, 320, "AIR")
    L.panah(V.p(23, 71.5), V.p(27.5, 71.5), "AIR"); L.panah(V.p(60, 76.6), V.p(66, 76.6), "AIR"); L.panah(V.p(-24, 78.5), V.p(-18, 78.5), "AIR")
    L.muka_air(V.p(-32, 0)[0], V.p(-20, 0)[0], V.p(0, hu)[1], "+81,18", V.p(-28, 0)[0]); L.teks("+78,20", V.p(66, 78.7), 2.0, "AIR")
    L.tunjuk(V.p(24, 71.5), V.p(26, 92.5), f"air turun {koma(c['v1'],1)} m/dt, Fr = {koma(c['fr'],1)}"); L.tunjuk(V.p(36, 75.4), V.p(37, 87.5), "loncat air, energi terbuang di sini"); L.tunjuk(V.p(62, 77), V.p(63, 82.8), f"keluar kolam sekitar {koma(c['v_hilir'],1)} m/dt")
    isi = ["Banjir 2.200 m3/dt, semua pintu pelimpah diangkat", f"Debit tiap meter lebar q = {koma(c['q'],1)} m2/dt", f"Kedalaman konjugasi y2 = {koma(y2)} m", "Kedalaman air hilir = 7,20 m, loncat air tetap di kolam", f"Panjang kolam perlu 5 x y2 = {koma(c['Lperlu'],1)} m, tersedia 30 m", "Uji model fisik 1:50 (Lestari, 2014):", "jagaan 1,16 m, gerusan tidak lebih dalam dari ambang"]
    for i, b in enumerate(isi): L.teks(b, L.mm(300, 152 - i * 5.2), 2.2 if i else 2.4)
    L.judul_gambar(20, 42, "KONDISI BANJIR RENCANA")


def s10():
    L = Lembar(10, "PENGAMBILAN DAN BAK PENGENDAP", SKALA[10], X0[10], N); V = Pandang(L, 42, 74, 0, 0); q = V.p
    air(V, [(0, -78), (215.5, -78), (215.5, 0), (0, 0)]); air(V, [(0, 57), (207, 57), (207, 330), (0, 330)])
    L.kotak(q(0, 0), q(215.5, 28.5), "BETON"); L.garis(q(0, 57.5), q(67.5, 57.5), "BETON-TIPIS"); L.garis(q(67.5, 71.5), q(159.5, 71.5), "BETON-TIPIS"); L.garis(q(159.5, 77.5), q(207.5, 77.5), "BETON-TIPIS")
    for c in pilar(): L.kotak(q(c - 1.5, 1), q(c + 1.5, 26), "BETON")
    for y in (0, 215.5): L.garis(q(y, -78), q(y, 330), "BETON")
    # lima saluran pengantar
    pus = [359 + 50.6 * i for i in range(5)]
    for i, c in enumerate(pus):
        lt = None if i < 3 else "DASHED"; z = -61.0 + i * 9.0 + 5; R0 = 40.0
        zs = [-61 + 9 * (4 - i) + 5 for _ in (0,)][0]
        for s in (-3.25, 3.25):
            r = R0 + s; L.pl([q(219, zs + s), q(c - R0, zs + s)], "BETON-TIPIS", lt=lt); L.busur(q(c - R0, zs + R0), R0 - s if False else R0 - s * -1 * -1, 270, 360, "BETON-TIPIS")
            L.garis(q(c + (-s if False else -s), zs + R0), q(c - s, 25), "BETON-TIPIS")
        # bak: 45 x 140 m
        b = [(c - 3.25, 14), (c - 22.5, 42), (c - 22.5, 118), (c - 4, 154), (c + 4, 154), (c + 22.5, 118), (c + 22.5, 42), (c + 3.25, 14)]
        air(V, b); e = L.pl(V.ps(b), "BETON", True, lt=lt); L.pl(V.ps([(c - 22.5, 96), (c + 22.5, 96)]), "BAJA")
        for k in range(1, 6): L.garis(q(c - 22.5 + 7.5 * k, 42), q(c - 22.5 + 7.5 * k, 96), "ARSIR")
        L.teks(f"BAK {i+1}", q(c, 70), 2.6, "TEKS", "c"); L.teks("tahap 1" if i < 3 else "tahap 2", q(c, 60), 2.0, "TEKS", "c")
        at = 236 + 6.15 * i
        for s in (-4, 4): L.garis(q(c + s, 154), q(c + s, at), "BETON-TIPIS", lt)
        L.busur(q(c + 50, at), 46, 90, 180, "BETON-TIPIS")
        L.busur(q(c + 50, at), 54, 90 if i == 0 else 122, 180, "BETON-TIPIS")
    L.garis(q(409, 290), q(700, 326), "BETON"); L.garis(q(425, 268), q(705, 300), "BETON") if False else None; L.garis(q(409, 282), q(705, 318), "BETON"); L.panah(q(640, 311), q(690, 317.5), "AIR", 3.4)
    for i in range(5): L.kotak(q(215.5, -60 + 9 * i), q(222, -58.5 + 9 * i), "BETON")
    L.kotak(q(215.5, -15), q(222, -13.5), "BETON"); L.kotak(q(240, 40), q(318, 128), "BETON-TIPIS"); L.teks("RUMAH KONTROL", q(279, 86), 2.2, "TEKS", "c"); L.teks("dan halaman", q(279, 78), 2.2, "TEKS", "c")
    L.panah(q(100, -70), q(100, -30), "AIR", 3.4); L.teks("Sungai Komering", q(110, -55), 2.6, "AIR"); L.panah(q(196, -34), q(236, -34), "AIR", 3.4); L.panah(q(100, 200), q(100, 260), "AIR", 3.4)
    L.dimh(q(pus[0] - 22.5, 0)[0], q(pus[0] + 22.5, 0)[0], q(0, 42)[1], q(0, 4)[1]); L.dimv(q(0, 14)[1], q(0, 154)[1], q(pus[4] + 22.5, 0)[0], q(pus[4] + 42, 0)[0])
    for a, b, s in (((218, -20), (232, -72), "5 pintu 7,50 x 3,00 m"), ((pus[2], 96), (640, 214), "pintu penguras pasir"), ((560, 304), (585, 350), "saluran pengantar bawah,\nlebar 24 m, ke saluran induk"), ((107, 14), (120, 130), "bendung 215,50 m"), ((pus[0], 200), (300, 262), "alat ukur debit")): L.tunjuk(q(*a), q(*b), s, 2.3)
    L.paragraf("Air masuk lewat pengambilan di tebing kanan, melambat di bak pengendap selebar 45 m, lalu pasirnya jatuh ke dasar. Pasir itu dikuras kembali ke sungai, sehingga saluran induk tidak cepat dangkal.\\PTata letak disederhanakan dari gambar as-built. Bak 4 dan 5 di gambar itu masih rencana tahap 2, sekarang sudah ada di foto udara.", L.mm(166, 270), 92, 2.4)
    c = L.mm(396, 270); L.lingkar(c, 5 * L.k, "TEKS"); L.panah((c[0], c[1] - 5 * L.k), (c[0], c[1] + 8 * L.k), "TEKS"); L.teks("U", (c[0], c[1] + 9.5 * L.k), 3, "TEKS", "c"); L.judul_gambar(250, 34, "TATA LETAK PENGAMBILAN")


NAMA = {"A": "POTONGAN FG1-FG3", "B": "POTONGAN FG4-FG5", "C": "POTONGAN FG6-FG7", "P": "POTONGAN PEMBILAS SG1-SG3"}
LEMBAR = {1: s01, 2: s02, 3: s03, 4: lambda: s0405(4, "POTONGAN FG1-FG3 DAN FG4-FG5", "A", "B", NAMA), 5: lambda: s0405(5, "POTONGAN FG6-FG7 DAN PEMBILAS", "C", "P", NAMA), 6: s06, 7: s07, 8: s08, 9: s09, 10: s10}

if __name__ == "__main__":
    mau = [int(a) for a in sys.argv[1:]] or list(LEMBAR)
    d = R(lambda: app.Documents.Add()); time.sleep(1.5); siapkan(d)
    for n in mau:
        t = time.time(); a = R(lambda: A.ms.Count); LEMBAR[n](); print(f"S-{n:02d}: {R(lambda: A.ms.Count) - a} objek, {time.time() - t:.1f} dtk", flush=True)
    if len(mau) == N:
        tujuan = str(Path(__file__).with_name("Bendung-Perjaya.dwg"))
        for i in reversed(range(R(lambda: app.Documents.Count))):
            x = R(lambda: app.Documents.Item(i))
            if R(lambda: x.FullName) == tujuan: R(lambda: x.Close(False))
        R(lambda: app.ZoomExtents()); R(lambda: d.PurgeAll()); R(lambda: d.SaveAs(tujuan))
    print("dokumen", R(lambda: d.Name))
