# Kenapa Bendung Perjaya Kokoh?

Studi Bendung Perjaya di Sungai Komering, OKU Timur, Sumatera Selatan: laporan, 10 lembar gambar AutoCAD, dan hitungannya dalam Python. Dibuat oleh [Bagaskara Amukti Palapa](https://mooncrust.my.id/bagaskara), [mooncrust.my.id](https://mooncrust.my.id). 27 Desember 2026.

Bacaan per nomor ada di [mooncrust.my.id/karya/bendung-perjaya](https://mooncrust.my.id/karya/bendung-perjaya).

Versi videonya, 4 menit 37 detik, bisa ditonton di [halaman studi](https://mooncrust.my.id/karya/bendung-perjaya#video) atau di [Instagram](https://www.instagram.com/reel/DhfumejsKxT/).

![Potongan Bendung Perjaya FG1 sampai FG3](autocad/lembar/S-06.png)

## Isi repo

| Berkas | Isi |
|---|---|
| [`laporan/`](laporan) | Laporan 12 halaman, Word dan PDF |
| [`autocad/Bendung-Perjaya.dwg`](autocad) | Gambar kerja, satuan meter |
| [`autocad/Gambar-Bendung-Perjaya-A3.pdf`](autocad/Gambar-Bendung-Perjaya-A3.pdf) | 10 lembar A3 siap cetak |
| [`data_bendung.py`](data_bendung.py) | Semua ukuran bendung, dibaca dari gambar as-built |
| [`hitungan/hitung.py`](hitungan/hitung.py) | Hitungan, hasilnya di `hasil.json` |
| [`gambar/`](gambar) | Potongan gambar yang dipakai di artikel |

## Delapan alasan

| Alasan | Angka yang mendukung |
|---|---|
| Tubuh betonnya berat | Tebal 9 m. Angka aman geser 3,0 sampai 3,7, syaratnya 2,0 |
| Rembesan dipaksa berputar | Jalur air di bawah beton sekitar 88 m untuk beda tinggi 6,7 m |
| Banjir punya jalan lebar | Tujuh pintu selebar 20 m untuk banjir 2.200 m³ per detik |
| Tenaga air dihabiskan di kolam olak | Air masuk 13 m per detik, keluar sekitar 2 m per detik |
| Ujung hilir dilindungi | Ambang ujung 2 sampai 3 m, lalu hamparan batu kosong |
| Pasir dikuras | Tiga pintu bawah di dasar bendung dan bak pengendap 45 x 140 m |
| Beton dibagi per blok | Siar umumnya tiap 23 m, tidak ada yang di bawah pilar |
| Diuji sebelum dibangun | Saluran kaca tahun 1986, lalu model 1:50 |

Dua angka tidak lolos dan ditulis apa adanya di laporan. Angka aman geser FG4 dan FG5 saat gempa 0,1 g di atas pasir 1,24, syaratnya 1,25. Tebal lantai kolam olak 3,00 m dan 3,50 m, sedangkan yang diperlukan 3,01 m dan 3,59 m.

## Menjalankan

Hitungannya hanya butuh Python 3, tanpa pustaka tambahan:

```
python hitungan/hitung.py
```

Untuk menggambar ulang di AutoCAD 2027 (Windows, dengan `pywin32` dan `pymupdf`):

```
python autocad/gambar.py
python autocad/cetak.py autocad/lembar
```

Skrip hitungan dan skrip gambar membaca `data_bendung.py` yang sama. Kalau satu ukuran diubah, jalankan keduanya lagi.

## Batasnya

Jenis tanah fondasi, tulangan, dan mutu beton tidak ada di sumber yang ditemukan, jadi hitungannya dibuat untuk pasir dan kerikil. Studi ini untuk belajar dan tidak bisa dipakai menilai keamanan bendung yang sebenarnya.

## Sumber utama

- Lestari, S. (2014), [Jurnal Teknik Hidraulik](https://sda.pu.go.id/jurnal/jurnalth/index.php/JTH/article/view/304), memuat gambar as-built dan hasil uji model
- Kementerian Pekerjaan Umum, [Kriteria Perencanaan KP-02: Bangunan Utama](https://luk.staff.ugm.ac.id/atur/sda/kp/KP02-BangunanUtama.pdf)

Daftar lengkapnya ada di laporan.

## In English

A student study of the Perjaya barrage on the Komering River in South Sumatra, Indonesia. It contains a 12-page report in Indonesian, ten A3 AutoCAD sheets redrawn from published as-built drawings, and a Python script that checks sliding, overturning, seepage (Lane), stilling basin length and scour (Lacey) against the Indonesian KP-02 criteria. All dimensions live in `data_bendung.py`, which both the calculation and the drawing scripts read. Foundation soil and concrete grade were not available, so this is for learning only.

## Tulisan tentang studi ini

- [Kenapa Bendung Perjaya Kokoh? Hitungan dan Gambar AutoCAD](https://bagaskaraamuktipalapa.blogspot.com/2026/12/kenapa-bendung-perjaya-kokoh-hitungan.html) (Blogspot)
- [Menghitung Bendung Perjaya dengan Satu File Python](https://bagaskaraamuktipalapa.wordpress.com/2026/12/27/menghitung-bendung-perjaya-dengan-python/) (WordPress)
- [Kenapa Bendung Perjaya Tidak Terdorong Air?](https://medium.com/@karabagas580/kenapa-bendung-perjaya-tidak-terdorong-air-3343e5e34e18) (Medium)
- [Angka yang tidak lolos di Bendung Perjaya](https://bagaskaraamuktipalapa.substack.com/p/angka-yang-tidak-lolos-di-bendung) (Substack)
- [Bendung Perjaya OKU Timur: 9 tanya jawab singkat](https://telegra.ph/Bendung-Perjaya-OKU-Timur-9-tanya-jawab-singkat-12-27) (Telegraph)
- [Data Bendung Perjaya: ukuran dan hasil hitungan](https://rentry.co/bagaskara-data-bendung-perjaya) (Rentry)

Naskahnya ada di folder [`artikel/`](artikel).

## Karya lain tentang bendung ini

- [Cerita 3D Bendung Perjaya](https://mooncrust.my.id/bendungan-perjaya)
- [Map Roblox Bendungan Perjaya](https://github.com/BagaskaraAP-Dev/Bendungan-Perjaya-Roblox-Luau)

© 2026 Bagaskara Amukti Palapa, [mooncrust.my.id](https://mooncrust.my.id)
