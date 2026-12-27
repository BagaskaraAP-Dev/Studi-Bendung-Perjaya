Oleh [Bagaskara Amukti Palapa](https://mooncrust.my.id/bagaskara), 261420008, mahasiswa Teknik Informatika Universitas Bina Darma semester 1. 27 Desember 2026.

Bendung Perjaya membelokkan air Sungai Komering ke saluran irigasi di OKU Timur, Sumatera Selatan. Umurnya sekitar 30 tahun dan masih dipakai. Saya mencari tahu kenapa bangunan ini kokoh, dengan membaca gambar as-built-nya, menghitung ulang bagian yang ukurannya terbaca, lalu menggambarnya lagi di AutoCAD.

![Potongan Bendung Perjaya dari pintu FG1 sampai FG3](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/potongan-fg1.jpg)

*Potongan FG1 sampai FG3. Air mengalir dari kiri ke kanan.*

Saya mahasiswa Teknik Informatika, jadi soal bendung saya belajar dari nol. Batas amannya saya ambil dari KP-02, buku kriteria bangunan irigasi Kementerian PU [2].

## Isi karya

1. Riwayat, 1939 sampai 2025
2. Ukuran dan cara menghitungnya
3. Tubuh beton menahan dorongan air dengan beratnya
4. Rembesan dipaksa berputar
5. Tujuh pintu untuk banjir 2.200 m³ per detik
6. Kolam olak menghabiskan tenaga air
7. Ujung hilir dilindungi, pasir dikuras
8. Beton dibagi per blok dan diuji di laboratorium
9. Yang masih perlu diperhatikan

Tiap nomor punya halaman sendiri dengan tabel dan gambar yang lebih lengkap di [mooncrust.my.id/karya/bendung-perjaya](https://mooncrust.my.id/karya/bendung-perjaya).

## 1. Riwayat, 1939 sampai 2025

Irigasi di daerah ini lebih tua dari bendungnya. Pemerintah Hindia Belanda mulai membangun irigasi dan bendungan lama di Sungai Komering pada 1939, dan saluran induknya sepanjang 55 km selesai pada 1941 [5]. Letak bendungan lama itu sekitar 10 km di hilir Bendung Perjaya, jadi keduanya bangunan yang berbeda [6].

Rencana induk irigasi Komering disusun pada 1982 dengan bantuan teknis dari Jepang [4]. Buku hitungan rancangan bendungnya terbit pada Juli 1986. Pembangunannya baru mulai pada Oktober 1991 [3].

Tahun selesainya berbeda di tiap sumber. Banyak tulisan menyebut 1995, sedangkan evaluasi JICA mencatat bendung dan pintunya selesai pada Februari 1996 [3]. Keduanya masih di masa pemerintahan Presiden Soeharto.

## 2. Ukuran dan cara menghitungnya

Semua ukuran saya baca dari tiga lembar gambar as-built di jurnal Lestari (2014) [1]. Beberapa angkanya kecil dan sulit dibaca, jadi potongan ukurannya saya jumlahkan lalu saya cocokkan dengan panjang total bendung:

7 x 20 + 3 x 12,5 + 10 x 3 + 8 = 215,5 m

Isinya tujuh pintu pelimpah, tiga pintu pembilas, sepuluh pilar, dan tangga ikan.

![Denah Bendung Perjaya dengan sepuluh pintu dan bangunan pengambilan](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/denah.jpg)

*Denah bendung. Air datang dari bawah gambar.*

Ukurannya saya simpan di satu file Python. Skrip hitungan dan skrip yang menggambar di AutoCAD membaca file yang sama.

## 3. Tubuh beton menahan dorongan air dengan beratnya

Saat semua pintu ditutup, air di hulu mendorong bendung ke arah hilir. Saya menghitungnya untuk irisan selebar 1 m di FG1 sampai FG3.

| Gaya | Besar | Arah |
|---|---|---|
| Dorongan air dan lumpur | 347 kN | ke hilir |
| Berat beton | 4.362 kN | ke bawah |
| Berat air di atas beton | 250 kN | ke bawah |
| Gaya angkat air rembesan | 2.045 kN | ke atas |

Air mendorong setara berat 35 ton, sedangkan betonnya sekitar 445 ton. Hampir separuh berat itu terasa hilang karena air rembesan ikut mengangkat dari bawah, dan sisanya 2.567 kN.

![Gaya yang bekerja pada Bendung Perjaya saat pintu tertutup](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/gaya-normal.jpg)

*W adalah berat beton, U gaya angkat air.*

Gesekannya dengan dasar kerikil 0,50 x 2.567 / 347 = 3,70 kali dorongan air. Untuk dasar pasir angkanya 2,96. Syarat KP-02 untuk keadaan normal 2,0.

## 4. Rembesan dipaksa berputar

Air selalu mencari jalan lewat tanah di bawah beton. Kalau jalurnya pendek, air keluar deras sambil membawa butir tanah, dan lama-lama fondasinya berongga.

Di Bendung Perjaya, air itu harus menyusuri lantai hulu 20 m, turun mengikuti dinding halang, lewat di bawah tubuh bendung, lalu melewati seluruh lantai kolam olak. Jalurnya sekitar 88 m, sedangkan beda tinggi airnya hanya 6,7 m.

![Jalur rembesan di bawah beton Bendung Perjaya](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/rembesan.jpg)

*Garis hijau kebiruan adalah jalur rembesan, dari titik 1 sampai 13.*

KP-02 menilainya dengan angka Lane. Di FG1 sampai FG3 hasilnya 5,51. Tanah pasir kasar butuh 5,0 dan kerikil halus 4,0, jadi keduanya lolos. Kalau lantai hulunya dihilangkan, angkanya turun menjadi 4,32 dan tidak lolos untuk pasir kasar.

## 5. Tujuh pintu untuk banjir 2.200 m³ per detik

Tujuh pintu pelimpah selebar 20 m memberi jalan air 140 m. Rancangannya untuk banjir 100 tahunan sebesar 2.200 m³ per detik. Catatan operasi 2000 sampai 2011 (tanpa 2002) menunjukkan aliran harian terbesar 1.079 m³ per detik, sekitar separuhnya [1].

![Tampak depan Bendung Perjaya dari hulu, pilar 1 sampai 5](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/tampak-hulu.jpg)

*Tampak dari hulu. Kotak bersilang jingga adalah pintunya.*

Pada uji model, jarak dari muka air ke puncak tembok saat banjir rencana masih 1,16 m. Syarat di pengujian itu 0,75 m [1].

## 6. Kolam olak menghabiskan tenaga air

Air yang jatuh dari mercu mencapai sekitar 13 m per detik, atau 48 km per jam. Di belakang mercu ada kolam olak, lantai beton yang lebih rendah daripada dasar sungai. Air yang cepat bertemu air yang lebih dalam dan pelan di sana, naik mendadak, lalu bergolak.

![Loncat air di kolam olak Bendung Perjaya saat banjir rencana](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/loncat-air.jpg)

*Aliran saat banjir 2.200 m³ per detik di FG1 sampai FG3.*

Golakan itu membuang sekitar 40% tenaga air, dan airnya keluar dengan kecepatan sekitar 2 m per detik. Kolam FG1 sampai FG3 panjangnya 30 m, sedangkan yang diperlukan 28,8 m.

## 7. Ujung hilir dilindungi, pasir dikuras

Di ujung kolam ada ambang setinggi 2 sampai 3 m, koperan yang ditanam lebih dalam, lalu hamparan batu kosong. Batu ini boleh bergerak sedikit mengikuti dasar sungai tanpa merusak betonnya.

![Detail ambang ujung dan batu kosong Bendung Perjaya](https://raw.githubusercontent.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya/main/gambar/ambang-ujung.jpg)

*Ambang ujung, koperan, dan batu kosong.*

Untuk pasir, ada tiga pintu bawah di dasar bendung, 4 m lebih rendah daripada mercu FG1 sampai FG5. Kalau dibuka, air di dasar mengalir deras dan mendorong pasir ke hilir. Pasir yang terlanjur masuk ke pengambilan turun di bak pengendap berukuran 45 x 140 m, lalu dibuang kembali ke sungai.

## 8. Beton dibagi per blok dan diuji di laboratorium

Beton sepanjang 215,5 m mudah retak kalau dicor tanpa sambungan. Karena itu ada siar, sambungan yang sengaja dibuat supaya tiap blok bisa bergerak sedikit sendiri-sendiri. Jaraknya umumnya 23 m. Saya mencocokkan sepuluh siar dengan letak sebelas pilar, dan semuanya jatuh di antara pilar.

Bentuk bendungnya diuji di saluran kaca pada 1986. Setelah bendungnya jadi, laboratorium yang sama menguji model 1:50 [1]. Debit di model diperkecil 17.678 kali, jadi banjir 2.200 m³ per detik cukup diwakili sekitar 124 liter per detik.

## 9. Yang masih perlu diperhatikan

- Angka aman geser FG4 dan FG5 saat gempa 0,1 g di atas pasir 1,24, sedikit di bawah syarat 1,25. Berat pilar dan jembatan belum saya masukkan.
- Tebal lantai kolam olaknya 3,00 m dan 3,50 m, sedangkan yang diperlukan 3,01 m dan 3,59 m.
- Muka air hilir saat banjir pada data 2011 sekitar 3 m lebih rendah daripada rancangan 1986 [1].
- Rehabilitasinya sudah masuk kontrak Waskita Karya senilai Rp318,54 miliar pada 2025 [8].

Jenis tanah fondasi, tulangan, dan mutu beton tidak ada di sumber yang saya temukan. Studi ini untuk belajar dan tidak bisa dipakai menilai keamanan bendung yang sebenarnya.

## Berkasnya

- [Halaman lengkap per nomor](https://mooncrust.my.id/karya/bendung-perjaya)
- [Laporan 12 halaman (PDF)](https://mooncrust.my.id/assets/karya/bendung-perjaya/laporan-kenapa-bendung-perjaya-kokoh.pdf)
- [10 lembar AutoCAD A3 (PDF)](https://mooncrust.my.id/assets/karya/bendung-perjaya/gambar-bendung-perjaya-a3.pdf)
- [File DWG dan hitungan Python di GitHub](https://github.com/BagaskaraAP-Dev/Studi-Bendung-Perjaya)

Bendung ini juga saya buat sebagai [map Roblox](https://mooncrust.my.id/bendungan-perjaya). Karya saya yang lain ada di [Karya Bagaskara Amukti Palapa](https://mooncrust.my.id/karya).

## Sumber

- [1] [Lestari, S. (2014), Jurnal Teknik Hidraulik](https://sda.pu.go.id/jurnal/jurnalth/index.php/JTH/article/view/304)
- [2] [Kementerian Pekerjaan Umum, KP-02: Bangunan Utama](https://luk.staff.ugm.ac.id/atur/sda/kp/KP02-BangunanUtama.pdf)
- [3] [JICA, evaluasi proyek irigasi dan pengendalian banjir, 2002](https://www.jica.go.jp/Resource/english/our_work/evaluation/oda_loan/post/2002/pdf/051_full.pdf)
- [4] [JICA, evaluasi Komering Irrigation Project (2), 2004](https://www.jica.go.jp/english/our_work/evaluation/oda_loan/post/2004/pdf/2-15_full.pdf)
- [5] [Disnakertrans Sumatera Selatan, Database Ketransmigrasian 2023](https://static2.sumselgo.id/disnaker/document/2025/8ec478e209d80a2c7108bdf5841b3479603875.pdf)
- [6] [Wisata dan Budaya, Melaju Beriring Irigasi Komering, 2009](http://wisatadanbudaya.blogspot.com/2009/07/melaju-beriring-irigasi-komering.html)
- [8] [Metro TV News, kontrak Waskita Karya, 16 Oktober 2025](https://www.metrotvnews.com/read/b3JCpwVP-waskita-karya-kantongi-kontrak-baru-proyek-irigasi-rp31854-miliar-di-sumsel)
