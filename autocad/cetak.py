"""Cetak lembar DWG ke PDF lewat accoreconsole (AutoCAD tanpa jendela), lalu buat PNG.
python cetak.py <folder keluar> [nomor lembar ...]"""
import subprocess, sys, tempfile, time
from pathlib import Path
import pymupdf
from skala import N, SKALA, X0

EXE = r"C:\Program Files\Autodesk\AutoCAD 2027\accoreconsole.exe"
DWG = Path(__file__).with_name("Bendung-Perjaya.dwg")


def skrip(keluar, nomor):
    b = ["FILEDIA 0", "BACKGROUNDPLOT 0", "PDFSHX 0"]
    for n in nomor:
        k = SKALA[n] / 1000; f = Path(keluar) / f"S-{n:02d}.pdf"
        b += ["-PLOT", "Y", "Model", "DWG To PDF.pc3", "ISO full bleed A3 (420.00 x 297.00 MM)", "M", "L", "N", "W", f"{X0[n]},0", f"{X0[n] + 420 * k},{297 * k}",
              "F", "C", "Y", "acad.ctb", "Y", "A", f'"{f}"', "N", "Y"]
    return "\n".join(b) + "\n_QUIT Y\n"


if __name__ == "__main__":
    keluar = Path(sys.argv[1]).resolve(); keluar.mkdir(parents=True, exist_ok=True); nomor = [int(a) for a in sys.argv[2:]] or list(range(1, N + 1))
    for n in nomor: (keluar / f"S-{n:02d}.pdf").unlink(missing_ok=True)
    s = Path(tempfile.gettempdir()) / "cetak-bendung.scr"; s.write_text(skrip(keluar, nomor), encoding="utf8"); t = time.time()
    r = subprocess.run([EXE, "/i", str(DWG), "/readonly", "/s", str(s), "/l", "en-US"], capture_output=True, timeout=300)
    log = r.stdout.decode("utf-16-le", "ignore")
    for n in nomor:
        f = keluar / f"S-{n:02d}.pdf"
        if not f.exists(): print(log[-1500:]); sys.exit(f"gagal: {f.name}")
        p = pymupdf.open(f); assert len(p) == 1 and abs(p[0].rect.width - 1190.6) < 2, p[0].rect; p[0].get_pixmap(dpi=110).save(f.with_suffix(".png"))
    if nomor == list(range(1, N + 1)):
        g = pymupdf.open(); [g.insert_pdf(pymupdf.open(keluar / f"S-{n:02d}.pdf")) for n in nomor]
        g.set_metadata({"title": "Studi Bendung Perjaya, OKU Timur", "author": "Bagaskara Amukti Palapa"}); g.save(DWG.with_name("Gambar-Bendung-Perjaya-A3.pdf"), deflate=True, garbage=4)
    print(len(nomor), "lembar,", round(time.time() - t, 1), "dtk")
