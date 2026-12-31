<p align="center">
  <img src="docs/banner.svg" width="100%" alt="Code-Driven Motion: pita film dari lembar nori keluar dari rol berbentuk ayam gulung, tiap petaknya adegan dari film">
</p>

Dua film promosi restoran yang tidak pernah menyentuh video editor. Setiap mangkuk, gerakan kamera, partikel, dan nada musiknya dihitung oleh kode, lalu dirender menjadi video 60 fps.

*Two restaurant promo films written entirely as code: hand-written WebGL2, procedural SVG artwork, and a score synthesised from scratch. No video editor, no stock assets, no 3D library.*

**[Showreel](#showreel-40-detik)** · **[Flyover](#flyover-145-detik)** · **[Cara kerja](#cara-kerja)** · **[Coba sendiri](#coba-sendiri)** · **[Pemeriksaan](#diperiksa-seperti-perangkat-lunak)**

> Versi ini dibuat untuk portofolio. Semua brand, menu, kota, dan outlet di dalamnya fiktif.

## Showreel, 40 detik

<p align="center">
  <a href="video/showreel.mp4?raw=true"><img src="docs/showreel.webp" width="100%" alt="Cuplikan showreel: tetes kuah, jam yang terisi kuah, mie yang menganyam huruf, deretan mangkuk, dan partikel yang menjadi semangkuk bakmi"></a>
</p>
<p align="center"><sub><b><a href="video/showreel.mp4?raw=true">Unduh film lengkap dengan musiknya (9 MB)</a></b></sub></p>

Satu tetes kuah berubah menjadi semangkuk bakmi lewat sebelas adegan. Beberapa bagian yang paling seru dibuat:

- **Kuah yang benar-benar mengalir.** Tekstur kuah dihitung shader di setiap piksel, lengkap dengan gelembung minyaknya.
- **40 helai mie yang menganyam huruf.** Separuh helai lewat di depan tulisan MIE, separuh lagi di belakangnya, lalu semuanya tergulung menjadi sarang.
- **31.989 partikel menjadi semangkuk bakmi.** Awan partikel runtuh, meledak, lalu tiap titik pulang ke warna aslinya di gambar mangkuk.
- **Dunia di dalam dunia.** Di detik ke-29 semua adegan sebelumnya muncul bertumpuk, makin lama makin cepat.

## Flyover, 14,5 detik

<p align="center">
  <a href="video/flyover.mp4?raw=true"><img src="docs/flyover.webp" width="80%" alt="Cuplikan flyover: kamera melayang miring di atas halaman web, kartu dan foto ikut terangkat"></a>
</p>
<p align="center"><sub><b><a href="video/flyover.mp4?raw=true">Unduh film lengkap dengan musiknya (2 MB)</a></b></sub></p>

[Halaman web biasa](flyover/site/index.html) difilmkan seperti pemandangan dari udara. Kartu, foto, dan label dipotong otomatis dari halamannya, lalu diberi ketinggian, kemiringan, dan bayangan sendiri. Fokus kamera mengikuti apa pun yang lewat di tengah layar, jadi bagian dekat dan jauh ikut buram seperti di lensa sungguhan.

Isi halamannya diganti? Jalankan ulang, dan filmnya ikut berubah.

## Cara kerja

Kuncinya satu: setiap frame adalah fungsi dari waktu. Tidak ada timer dan tidak ada animasi yang "sedang berjalan", hanya `seek(t)`.

```js
seek(21.3)   // selalu gambar yang sama persis
```

Karena itu filmnya bisa dirender dalam potongan terpisah, dan motion blur cukup dibuat dengan menghitung beberapa titik waktu lalu merata-ratakannya.

```mermaid
flowchart TB
    A["art/<br>gambar dari Python"] --> S[("23 file SVG")]
    S --> P["Halaman web"]
    P -->|"dipotong per lapisan"| F["flyover/film.js<br>kamera dan fokus"]
    S --> R["showreel/reel.js<br>sebelas adegan"]
    F --> K["Chrome tanpa layar<br>seek(t) per frame"]
    R --> K
    K --> V["ffmpeg"]
    M["music.py dan score.py<br>musik dari numpy"] --> V
    V --> H(["Video 60 fps"])
```

| Bagian | Dibuat dengan |
|---|---|
| **Gambar** | Python yang menulis SVG: 13 hidangan, 6 suasana, meja makan, lambang, dan maskot |
| **Gerak** | JavaScript dan WebGL2 langsung, tanpa three.js atau library lain |
| **Musik** | numpy dan scipy: dawai, tiup, piano, drum, sampai gema ruangannya. Tidak ada rekaman |
| **Render** | Chrome atau Edge yang sudah terpasang, dikendalikan lewat DevTools |

Gambar dan musik memakai ketukan yang sama. Jarum jam di detik ke-4 sampai ke-7 bergerak tepat saat bunyi tiknya, dan 18 toko mendarat bersama 18 nada piano.

## Coba sendiri

Perlu Windows, Python 3.10 atau lebih baru, dan Chrome atau Edge.

```
pip install -r requirements.txt
python buat.py lihat showreel
```

Film langsung diputar di browser tanpa dirender. Ganti `showreel` dengan `flyover` untuk film satunya.

Untuk merender videonya:

```
python buat.py showreel --cepat
```

Pilihan `--cepat` memakai 30 fps dan blur yang lebih sederhana. Tanpa pilihan itu, hasilnya 60 fps dengan mutu penuh. Video tersimpan di folder `keluaran/`.

## Diperiksa seperti perangkat lunak

Film juga bisa punya bug: patah-patah, kamera mundur sedikit, atau kilatan yang mengganggu mata. Karena semuanya angka, semuanya bisa dites.

| Pemeriksaan | Hasil di film ini |
|---|---|
| **Kilatan cahaya**, batas aman tiga kali per detik | Paling banyak 3 di showreel dan 2 di flyover |
| **Frame kembar** yang membuat gerak tersendat | Tidak ada di flyover. Di showreel hanya di jeda gelap yang disengaja dan satu frame saat mie menutup layar |
| **Laju kamera** saat melintasi halaman | Rata di 775 piksel per detik, tidak pernah mundur |
| **Teks** keluar dari layar | Tidak ada |
| **Hening** sebelum ledakan di detik ke-34 | Di bawah -50 dB, lalu masuk tepat waktu |

```
python -m unittest discover tests
python tools/check_film.py lembar.jpg video/showreel.mp4
```

Perintah kedua menghitung kilatan dan frame kembar dari video jadi, lalu membuat lembar cuplikan setiap setengah detik.

<details>
<summary><b>Isi repo</b></summary>
<br>

| Lokasi | Isi |
|---|---|
| `buat.py` | Satu pintu untuk menggambar, memutar, dan merender |
| `art/` | Kode gambar, dengan hasilnya di `art/hasil/` |
| `showreel/` | Film 40 detik, musik, dan skrip rendernya |
| `flyover/` | Halaman web, film 14,5 detik, musik, dan pemeriksa kamera |
| `tools/` | Penghubung ke Chrome dan pemeriksa kilatan |
| `video/` | Kedua film dalam ukuran kecil |
| `tests/` | Tes gambar, musik, dan film |

</details>

## Batasan

- Huruf judulnya memakai Bahnschrift bawaan Windows. Di sistem lain hurufnya berganti dan tata letaknya bisa bergeser.
- Render mutu penuh perlu sekitar 6 sampai 8 menit per film di laptop dengan grafis Intel Iris Xe, dan browsernya harus mendukung WebGL2.
- Teks dan urutan adegan diubah langsung di kode, belum ada panel pengaturannya.

## Lisensi

Repo ini dibagikan sebagai portofolio dan belum memakai lisensi terbuka. Silakan hubungi saya dulu kalau ingin memakai kodenya.

Font Geist dan Instrument Serif di folder `fonts/` memakai [SIL Open Font License](fonts/OFL.txt).
