"""Ukuran Bendung Perjaya, satuan meter, elevasi dalam meter di atas datum gambar as-built.

Sumber utama: gambar as-built (Proyek Irigasi Komering Tahap 1) yang dimuat di
Lestari, S. (2014), Jurnal Teknik Hidraulik 5(2).
Sumbu x searah aliran, x = 0 di muka hulu tubuh bendung.
Sumbu y melintang sungai, y = 0 di sisi dalam pilar PD-1.
"""

# Melintang sungai
LEBAR_PELIMPAH, N_PELIMPAH = 20.0, 7
LEBAR_PEMBILAS, N_PEMBILAS = 12.5, 3
TEBAL_PILAR = 3.0
TANGGA_IKAN = 8.0
PANJANG_BENDUNG = 215.5

# Elevasi
MA_NORMAL, MA_BANJIR = 79.70, 81.00
PUNCAK_PINTU = 79.90
PUNCAK_PILAR, LANTAI_JEMBATAN, LANTAI_RUMAH_PINTU = 82.50, 83.80, 90.50
LANTAI_HULU = 75.00

# Memanjang (searah aliran)
AS_PINTU = 8.0
SIAR_BADAN = 28.5          # sambungan antara tubuh bendung dan kolam olak
MERCU_AWAL, MERCU_AKHIR = 3.0, 10.5
LANTAI_HULU_PANJANG = 20.0
AS_JEMBATAN, LEBAR_JEMBATAN = 17.8, 6.0
PILAR_AWAL, PILAR_ATAS, PILAR_BAWAH = 1.0, 23.5, 26.0

# Tiap tipe: mercu, lantai kolam, puncak ambang ujung, dasar fondasi, dasar dinding halang
TIPE = {
    "A": dict(pintu="FG1-FG3", mercu=77.0, kolam=71.0, ambang=73.0, dasar=68.0, halang=67.0, panjang_kolam=30.0),
    "B": dict(pintu="FG4-FG5", mercu=77.0, kolam=70.0, ambang=73.0, dasar=66.5, halang=65.5, panjang_kolam=40.0),
    "C": dict(pintu="FG6-FG7", mercu=76.0, kolam=70.0, ambang=73.0, dasar=66.5, halang=65.5, panjang_kolam=40.0),
    "P": dict(pintu="SG1-SG3", mercu=73.0, kolam=69.5, ambang=72.5, dasar=66.0, halang=65.0, panjang_kolam=50.0),
}
TIPE_PINTU = ["A", "A", "A", "B", "B", "C", "C", "P", "P", "P"]

# Siar J-1 (sambungan melintang dengan water stop), posisi y. Tidak ada yang tepat di bawah pilar.
SIAR_J1 = [4.5, 15.5, 38.5, 61.5, 84.5, 107.5, 130.5, 153.5, 171.5, 187.5]
DASAR_KIRI, DASAR_KANAN = -10.5, 215.5

Q100 = 2200.0
# Uji model fisik 1:50, kondisi eksisting: debit, muka air hulu (MTU I, II, III), hilir (MTH I, II)
UJI_MODEL = [
    (100, 77.395, 77.360, 77.374, 73.90, 74.762), (200, 77.708, 77.696, 77.703, 74.45, 75.265),
    (300, 77.996, 77.989, 78.008, 74.85, 75.606), (400, 78.242, 78.203, 78.250, 75.20, 75.880),
    (600, 78.735, 78.610, 78.708, 75.75, 76.331), (800, 79.118, 78.981, 79.081, 76.20, 76.603),
    (1000, 79.451, 79.353, 79.409, 76.55, 77.221), (1200, 79.993, 79.699, 79.836, 76.90, 77.255),
    (1400, 80.082, 79.845, 80.023, 77.20, 77.577), (1600, 80.439, 80.145, 80.297, 77.50, 77.747),
    (1900, 80.829, 80.437, 80.676, 77.85, 78.105), (2000, 81.149, 80.788, 80.982, 78.00, 78.249),
    (2200, 81.337, 80.980, 81.210, 78.20, 78.564),
]


def profil(tipe):
    """Titik-titik penting potongan memanjang, lereng hilir mercu dan ambang ujung 1:2."""
    t = TIPE[tipe]
    ujung_ambang = 28.5 + {"A": 29.0, "B": 43.0, "C": 43.0, "P": 49.0}[tipe]
    n = t["ambang"] - t["kolam"]
    kaki_ambang = ujung_ambang - 1.0 - 2 * n
    kaki_mercu = kaki_ambang - t["panjang_kolam"]
    akhir_mercu = kaki_mercu - 2 * (t["mercu"] - t["kolam"])
    awal_mercu = 1.0 + max(t["mercu"] - LANTAI_HULU, 0.0)
    return dict(t, awal_mercu=awal_mercu, akhir_mercu=akhir_mercu, kaki_mercu=kaki_mercu,
                kaki_ambang=kaki_ambang, ujung_ambang=ujung_ambang, tinggi_ambang=n)


def lantai_depan(tipe):
    """Elevasi lantai hulu; bagian pembilas lebih rendah 2 m."""
    return 73.0 if tipe == "P" else LANTAI_HULU


def poligon_lantai_hulu(tipe):
    z = lantai_depan(tipe)
    return [(0, z), (-15.5, z), (-18, z - 1.5), (-20, z - 1.5), (-20, z - 3.5), (-18, z - 3.5),
            (-18, z - 2.8), (-15.5, z - 1.5), (0, z - 1.5)]


def poligon_badan(tipe):
    p = profil(tipe); z = lantai_depan(tipe)
    return [(0, z), (1, z), (p["awal_mercu"], p["mercu"]), (p["akhir_mercu"], p["mercu"]), (p["kaki_mercu"], p["kolam"]),
            (SIAR_BADAN, p["kolam"]), (SIAR_BADAN, p["dasar"]), (1.5, p["dasar"]), (1, p["halang"]), (0, p["halang"])]


def poligon_kolam(tipe):
    """Lantai kolam olak, ambang ujung, dan koperan hilir. Tebal ujung 1,2 m diukur dari gambar."""
    p = profil(tipe); u = p["ujung_ambang"]; k = p["kolam"]
    return [(SIAR_BADAN, k), (p["kaki_ambang"], k), (u - 1, p["ambang"]), (u, p["ambang"]), (u, k - 2),
            (u - 1, k - 2), (u - 1, k - 1.2), (SIAR_BADAN, p["dasar"])]


def poligon_batu(tipe):
    """Batu kosong di hilir ambang: naik 1:5 setinggi 2 m, total 85 m."""
    p = profil(tipe); u = p["ujung_ambang"]; a = p["ambang"]
    return [(u, a), (u + 10, a + 2), (u + 85, a + 2), (u + 85, a + 1), (u + 15, a + 1), (u + 15, a),
            (u + 8, a), (u + 2, p["kolam"] - 2), (u, p["kolam"] - 2)]


def bukaan():
    """Tiap bukaan dari kiri (PD-1) ke kanan: nama, tipe, y awal, lebar."""
    y, hasil = 0.0, []
    for i, tp in enumerate(TIPE_PINTU):
        w = LEBAR_PELIMPAH if tp != "P" else LEBAR_PEMBILAS
        hasil.append((f"FG{i+1}" if i < 7 else f"SG{i-6}", tp, y, w))
        y += w + TEBAL_PILAR
    return hasil


def pilar():
    """Tengah tiap pilar PD-1 sampai PD-11."""
    y = [-TEBAL_PILAR / 2]
    for _, _, y0, w in bukaan():
        y.append(y0 + w + TEBAL_PILAR / 2)
    return y


if __name__ == "__main__":
    b = bukaan()
    total = b[-1][2] + b[-1][3] + TEBAL_PILAR + TANGGA_IKAN
    assert abs(total - PANJANG_BENDUNG) < 1e-9, total
    print("panjang bendung", total)
    for k in TIPE:
        p = profil(k)
        print(k, {a: p[a] for a in ("awal_mercu", "akhir_mercu", "kaki_mercu", "kaki_ambang", "ujung_ambang")})
