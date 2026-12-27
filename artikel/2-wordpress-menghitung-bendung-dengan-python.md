Oleh [Bagaskara Amukti Palapa](https://mooncrust.my.id/bagaskara) ([mooncrust.my.id](https://mooncrust.my.id))

Bendung Perjaya di OKU Timur panjangnya 215,5 m dan punya sepuluh pintu. Saya menyimpan ukurannya di satu file Python sepanjang 125 baris, lalu memakai file itu untuk menghitung kekuatannya dan menggambar sepuluh lembar di AutoCAD.

![Potongan Bendung Perjaya hasil gambar skrip di AutoCAD](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/potongan-fg1.jpg)

Hasil studinya, yaitu kenapa bendung ini kokoh, ada di [mooncrust.my.id/karya/bendung-perjaya](https://mooncrust.my.id/karya/bendung-perjaya). Tulisan ini tentang kodenya.

## Data dipisah dari hitungan

Ukurannya saya baca dari gambar as-built di jurnal Lestari (2014). Tiap bagian bendung jadi satu baris di `data_bendung.py`:

```python
TIPE = {
    "A": dict(pintu="FG1-FG3", mercu=77.0, kolam=71.0, ambang=73.0,
              dasar=68.0, halang=67.0, panjang_kolam=30.0),
    "B": dict(pintu="FG4-FG5", mercu=77.0, kolam=70.0, ambang=73.0,
              dasar=66.5, halang=65.5, panjang_kolam=40.0),
}
```

Angka 77.0 dan lainnya adalah elevasi dalam meter. Lereng betonnya selalu 1:2, jadi fungsi `profil()` bisa menyusun seluruh potongan bendung dari enam angka itu dan letak ambang ujungnya.

Angka di gambar cetak ulang mudah salah baca. Cara saya mengeceknya dengan menjumlahkan potongan ukuran, lalu mencocokkannya dengan panjang total yang tertulis:

```
7 x 20 + 3 x 12,5 + 10 x 3 + 8 = 215,5 m
```

## Berat beton dari luas poligon

Potongan bendung adalah poligon, jadi luas dan titik beratnya bisa dihitung dengan rumus shoelace:

```python
def poligon(titik):
    a = cx = cz = 0.0
    for (x1, z1), (x2, z2) in zip(titik, titik[1:] + titik[:1]):
        s = x1 * z2 - x2 * z1
        a += s; cx += (x1 + x2) * s; cz += (z1 + z2) * s
    a /= 2
    return abs(a), cx / (6 * a), cz / (6 * a)
```

Luas potongan FG1 sampai FG3 keluar 181,75 m². Dikali berat beton 24 kN per m³, tiap meter lebar bendung beratnya 4.362 kN. Air di hulu mendorongnya dengan 347 kN.

## Tekanan air di bawah beton

Air merembes lewat tanah di bawah bendung dan ikut mengangkatnya. Tekanannya turun sepanjang jalur rembesan. Skrip menyimpan jalur itu sebagai daftar titik, lalu mencari tekanan di 540 irisan kecil sepanjang dasar bendung dan menjumlahkannya. Hasilnya 2.045 kN ke atas.

![Tekanan air di dasar tubuh Bendung Perjaya](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/gaya-angkat.jpg)

Berat yang tersisa 2.567 kN. Gesekannya dengan dasar kerikil 3,7 kali dorongan air, dan syarat di buku KP-02 dari Kementerian PU 2,0.

## Loncat air dicari dengan membagi dua

Air yang jatuh dari mercu makin cepat dan makin tipis. Kedalamannya ada di persamaan yang tidak bisa langsung dibalik, jadi saya memakai bisection: ambil batas bawah dan atas, cek tengahnya, buang separuh yang salah, lalu ulangi 80 kali.

```python
def loncat(q, energi):
    lo, hi = 1e-3, (q * q / G) ** (1 / 3)
    for _ in range(80):
        y = (lo + hi) / 2
        if y + q * q / (2 * G * y * y) > energi: lo = y
        else: hi = y
```

Dari situ keluar kecepatannya, 13,4 m per detik, dan panjang kolam yang diperlukan, 28,8 m. Kolam yang terpasang 30 m.

![Loncat air di kolam olak Bendung Perjaya](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/loncat-air.jpg)

## Dicocokkan dengan uji laboratorium

Rumus bisa saja dipakai dengan ukuran yang salah. Untungnya jurnal itu memuat hasil uji model 1:50, lengkap dengan debit dan muka airnya. Saya memasukkan muka air dari laboratorium ke rumus pelimpah, lalu membandingkan debitnya.

| Debit di model | Hasil rumus | Selisih |
|---|---|---|
| 600 m³/dtk | 671 | 12% |
| 1.000 m³/dtk | 1.061 | 6% |
| 1.400 m³/dtk | 1.417 | 1% |
| 1.900 m³/dtk | 1.865 | 2% |
| 2.200 m³/dtk | 2.251 | 2% |

Di debit besar hasilnya dekat. Di debit kecil rumusnya meleset, misalnya 149 untuk debit 100.

## AutoCAD digambar oleh skrip

`gambar.py` menyambung ke AutoCAD lewat COM dan menggambar sepuluh lembar A3. Angka hasil hitungan ikut diambil langsung dari `hitung.py`, jadi angka di gambar tidak saya ketik ulang.

![File Bendung-Perjaya.dwg dibuka di AutoCAD](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/jendela-autocad.png)

AutoCAD sering menolak perintah COM saat masih sibuk. Semua panggilan saya bungkus fungsi yang menunggu 0,15 detik lalu mencoba lagi. Pencetakan PDF-nya memakai `accoreconsole`, AutoCAD tanpa jendela.

## Coba sendiri

Hitungannya hanya butuh Python 3, tanpa pustaka tambahan:

```
git clone https://github.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya
cd Studi-Bendung-Perjaya
python hitungan/hitung.py
```

Kode, file DWG, dan laporannya ada di [GitHub: Studi-Bendung-Perjaya](https://github.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya). Jenis tanah fondasi dan mutu beton tidak ada di sumber yang saya temukan, jadi hitungan ini untuk belajar saja. Kalau menemukan salah hitung, kabari saya di sana.

Saya Bagaskara Amukti Palapa, mahasiswa Teknik Informatika Universitas Bina Darma semester 1. Karya lain ada di [mooncrust.my.id/karya](https://mooncrust.my.id/karya).

Sumber: [Lestari, S. (2014), Jurnal Teknik Hidraulik](https://sda.pu.go.id/jurnal/jurnalth/index.php/JTH/article/view/304) dan [KP-02: Bangunan Utama](https://luk.staff.ugm.ac.id/atur/sda/kp/KP02-BangunanUtama.pdf).
