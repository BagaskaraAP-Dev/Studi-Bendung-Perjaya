"""Pemeriksaan sederhana Bendung Perjaya per meter lebar, memakai kriteria KP-02."""
import json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data_bendung import *

GA, GB, G = 9.81, 24.0, 9.81   # berat volume air dan beton (kN/m3), gravitasi


def poligon(titik):
    a = cx = cz = 0.0
    for (x1, z1), (x2, z2) in zip(titik, titik[1:] + titik[:1]):
        s = x1 * z2 - x2 * z1
        a += s; cx += (x1 + x2) * s; cz += (z1 + z2) * s
    a /= 2
    return abs(a), cx / (6 * a), cz / (6 * a)


def badan(tp):
    return profil(tp), poligon_badan(tp)


def rembesan(tp, lantai_hulu=True):
    """Jalur Lane: daftar (x, z, panjang berbobot kumulatif). Berhenti di dasar koperan hilir."""
    p = profil(tp); u = p["ujung_ambang"]; z = lantai_depan(tp)
    pts = [(-20, z - 1.5), (-20, z - 3.5), (-18, z - 3.5), (-18, z - 2.8), (-15.5, z - 1.5), (0, z - 1.5)] if lantai_hulu else [(0, z)]
    pts += [(0, p["halang"]), (1, p["halang"]), (1.5, p["dasar"]), (28.5, p["dasar"]), (u - 1, p["kolam"] - 1.2),
            (u - 1, p["kolam"] - 2.0), (u, p["kolam"] - 2.0)]
    lv = lh = 0; out = [(pts[0][0], pts[0][1], 0.0)]
    for (x1, z1), (x2, z2) in zip(pts, pts[1:]):
        dx, dz = abs(x2 - x1), abs(z2 - z1)
        if dz >= dx: lv += math.hypot(dx, dz)
        else: lh += math.hypot(dx, dz)
        out.append((x2, z2, lv + lh / 3))
    return out, lv, lh


def tekanan(jalur, x, z, hu, hd):
    L = jalur[-1][2]
    for (x1, z1, a), (x2, z2, b) in zip(jalur, jalur[1:]):
        if min(x1, x2) - 1e-9 <= x <= max(x1, x2) + 1e-9 and min(z1, z2) - 1e-9 <= z <= max(z1, z2) + 1e-9:
            d1, d = math.hypot(x - x1, z - z1), math.hypot(x2 - x1, z2 - z1)
            return max(0.0, (hu - z) - (a + (b - a) * (d1 / d if d else 0)) / L * (hu - hd))
    raise ValueError((x, z))


def stabil(tp, hu, hd, gempa=0.0, lumpur=0.0):
    p, pts = badan(tp); jalur, *_ = rembesan(tp)
    A, xc, zc = poligon(pts); W = A * GB
    N = 540
    dx = 27.0 / N; U = MU = 0.0
    for i in range(N):
        x = 1.5 + (i + .5) * dx; u = tekanan(jalur, x, p["dasar"], hu, hd) * GA * dx; U += u; MU += u * x
    def tekan(x, z1, z2, n=200):
        F = M = 0; dz = (z2 - z1) / n
        for i in range(n):
            z = z1 + (i + .5) * dz; f = tekanan(jalur, x, z, hu, hd) * GA * dz; F += f; M += f * (z - p["dasar"])
        return F, M
    # hulu: air bebas di atas lantai hulu (termasuk yang ditahan pintu), lalu tekanan pori sampai dasar badan
    h = hu - 75.0; F1, M1 = .5 * GA * h * h, .5 * GA * h * h * (75 + h / 3 - p["dasar"])
    F2, M2 = tekan(0, p["dasar"], 73.5)
    # hilir: tekanan pori di siar badan-kolam dari dasar sampai lantai kolam
    ub = tekanan(jalur, 28.5, p["dasar"], hu, hd); t = p["kolam"] - p["dasar"]; wt = max(hd - p["kolam"], 0)
    F3 = GA * (ub + wt) / 2 * t; M3 = GA * t * t * (ub + 2 * wt) / 6
    hd_atas = max(hd - p["kolam"], 0); Wd = 0.0; MWd = 0.0
    if hd_atas > 0:
        Wd = GA * hd_atas * (28.5 - p["kaki_mercu"]); MWd = Wd * (28.5 + p["kaki_mercu"]) / 2
    Wu = GA * max(hu - 77, 0) * (AS_PINTU - 3) ; MWu = Wu * (AS_PINTU + 3) / 2
    Ps = 1.67 * lumpur ** 2; Ms = Ps * (75 + lumpur / 3 - p["dasar"])
    E = gempa * W; ME = E * (zc - p["dasar"])
    H = F1 + F2 - F3 + Ps + E
    V = W + Wd + Wu - U
    M_guling = M1 + M2 - M3 + Ms + ME
    # momen terhadap x = 0 untuk mencari letak resultan
    xr = (W * xc + MWd + MWu - MU + M_guling) / V
    B = 28.5; e = xr - B / 2
    tahan = W * (B - xc) + Wd * B - MWd + Wu * B - MWu; guling = M_guling + U * B - MU
    return dict(W=W, A=A, U=U, Wd=Wd, Wu=Wu, H=H, V=V, xr=xr, e=e, inti=B / 6, fk_guling=tahan / guling,
                gelincir={n: f * V / H for n, f in (("kerikil", .5), ("pasir", .4))},
                sig_maks=V / B * (1 + 6 * abs(e) / B), sig_min=V / B * (1 - 6 * abs(e) / B))


def loncat(q, energi):
    lo, hi = 1e-3, (q * q / G) ** (1 / 3)
    for _ in range(80):
        y = (lo + hi) / 2
        if y + q * q / (2 * G * y * y) > energi: lo = y
        else: hi = y
    fr = q / math.sqrt(G * y ** 3)
    return y, q / y, fr, y / 2 * (math.sqrt(1 + 8 * fr * fr) - 1)


out = {}
# 1. Rembesan
H = MA_NORMAL - 73.0
for tp in "ABP":
    j, lv, lh = rembesan(tp); j0, lv0, lh0 = rembesan(tp, False)
    hd = TIPE[tp]["ambang"]; dH = MA_NORMAL - hd
    out[f"lane_{tp}"] = dict(lv=lv, lh=lh, lw=lv + lh / 3, dH=dH, CL=(lv + lh / 3) / dH, CL_tanpa_lantai=(lv0 + lh0 / 3) / dH)
# 2. Stabilitas tubuh tipe A dan B
for tp in "AB":
    out[f"stabil_{tp}_normal"] = stabil(tp, MA_NORMAL, 73.0, lumpur=2)
    out[f"stabil_{tp}_gempa"] = stabil(tp, MA_NORMAL, 73.0, gempa=.1, lumpur=2)
# 3. Kapasitas tujuh pintu pelimpah, terbuka penuh, C = 1,7
def debit(ma):
    return sum(1.7 * w * max(ma - TIPE[t]["mercu"], 0) ** 1.5 for _, t, _, w in bukaan() if t != "P")
out["kapasitas"] = [dict(Q=q, hulu=(a + b + c) / 3, hitung=debit((a + b + c) / 3)) for q, a, b, c, *_ in UJI_MODEL]
lo, hi = 77, 82.5
for _ in range(60):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if debit(m) < Q100 else (lo, m)
out["ma_hulu_Q100"] = m; out["jagaan"] = 82.5 - m
# 4. Kolam olak saat Q100
ma = sum(UJI_MODEL[-1][1:4]) / 3
for tp in "ABC":
    t = profil(tp); q = 1.7 * (ma - t["mercu"]) ** 1.5; y1, v1, fr, y2 = loncat(q, ma - t["kolam"])
    out[f"kolam_{tp}"] = dict(q=q, y1=y1, v1=v1, fr=fr, y2=y2, hilir_uji=78.20 - t["kolam"], hilir_2011=77.4 - t["kolam"],
                              hilir_1986=80.6 - t["kolam"], Lperlu=5 * y2, Lada=t["panjang_kolam"], v_hilir=q / (78.2 - t["kolam"]),
                              energi_hilang=(y2 - y1) ** 3 / (4 * y1 * y2) / (y1 + v1 * v1 / 2 / G) * 100)
# 5. Tebal lantai kolam terhadap gaya angkat (kolam kosong, MA hulu normal)
for tp in "AB":
    p = profil(tp); j, *_ = rembesan(tp)
    px = tekanan(j, 28.5, p["dasar"], MA_NORMAL, 73.0); d = p["kolam"] - p["dasar"]
    out[f"lantai_{tp}"] = dict(px=px, d=d, wx_ambang=73.0 - p["kolam"], perlu=1.5 * (px - (73.0 - p["kolam"])) * GA / GB, perlu_kosong=1.25 * px * GA / GB)
# 6. Gerusan Lacey
out["lacey"] = {dm: dict(R=.47 * (Q100 / (1.76 * dm ** .5)) ** (1 / 3), dasar=78.2 - 1.5 * .47 * (Q100 / (1.76 * dm ** .5)) ** (1 / 3)) for dm in (.5, 1, 2, 5, 10)}
# 7. Gaya air pada satu pintu
out["pintu"] = {"FG1": .5 * GA * 2.7 ** 2 * 20, "FG6": .5 * GA * 3.7 ** 2 * 20}
if __name__ == "__main__":
    Path(__file__).with_name("hasil.json").write_text(json.dumps(out, indent=1), encoding="utf8")
    f = lambda o: {k: f(v) for k, v in o.items()} if isinstance(o, dict) else [f(v) for v in o] if isinstance(o, list) else round(o, 2) if isinstance(o, float) else o
    for k, v in f(out).items(): print(k, v)
