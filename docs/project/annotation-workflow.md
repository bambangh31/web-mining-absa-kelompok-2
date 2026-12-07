# Alur kalibrasi dan anotasi Bambang

Disiapkan 3 November 2026 untuk week 11-12 dan **tidak dijalankan sepenuhnya**:
pelaksanaan aktual (satu anotator untuk set uji; verifikasi 500 ulasan oleh empat
anggota) dijelaskan di dua bagian "Perubahan" berikut. Bagian 1-3 di bawahnya
menjelaskan alat dan rancangan awal empat anotator. Mengikuti
[keputusan metode](method-decisions.md) dan
[panduan aspek](../../data/annotations/README.md). Ini perangkat kerja,
bukan klaim bahwa kalibrasi atau anotasi manusia sudah dilakukan.

## Perubahan 11 November 2026: satu anotator

Kalibrasi dan gold hanya dikerjakan Jap. Lembar anggota lain dihapus. Yang
dipakai: 50 kalibrasi dan 150 ulasan uji (label tanpa LLM). Verifikasi
latih/validasi awalnya hanya 125 ulasan Jap; diperluas pada 8 Desember 2026
(lihat bagian berikut). `annotation.py audit/finalize`
tetap memerlukan empat lembar; untuk satu anotator gunakan
`python src/single_annotator.py --annotator jap`, yang memeriksa ID dan hash
teks yang sama. Kappa antar-manusia diganti kesepakatan dengan Gemini
(`results/kesepakatan/`). Rincian ada di [pipeline](pipeline.md).

## Perubahan 8 Desember 2026: verifikasi 500 ulasan oleh empat anggota

Keempat anggota memverifikasi 125 ulasan latih/validasi masing-masing dengan
lembar `data/annotation_workspace/verifikasi/verifikasi_<nama>.xlsx` (dua
langkah: Cek `setuju`/`salah`, Pengganti hanya bila `salah`). Hasil diekspor
dengan `python src/verification.py export --llm data/annotations/llm_gemini-3.5-flash-lite.csv`
menjadi `verified.csv` 500 ulasan, semuanya dengan `verifier` terisi (tanpa
`--fill-unverified`). Tingkat koreksi 2,4%, ulasan diterima utuh 83,8%.
Tiap ulasan hanya diperiksa satu orang, sehingga kesepakatan antar-pemeriksa
tidak dapat dihitung. Set uji tetap satu anotator (150 ulasan) dan tidak ada
anotator kedua. `single_annotator.py` hanya membaca baris `verifier == jap`,
sehingga angka kesepakatan dengan Gemini tidak berubah. Rincian di
[results/verifikasi_500](../../results/verifikasi_500/README.md).

## Perubahan 6 November 2026

Mengikuti masukan dosen, label latih dan validasi tidak lagi dibuat manual
dari nol. Rinciannya ada di
[alur label](method-decisions.md#alur-label).

| Bagian | Cara pelabelan | Status alat |
|---|---|---|
| Kalibrasi (50) | Manual oleh empat anggota, tidak berubah | Siap |
| `gold_test` (300) | Rancangan: manual oleh dua anggota tanpa label LLM. Terlaksana: 150 ulasan oleh Jap | Selesai (150) |
| `gold_train` (400), `gold_val` (100) | LLM memberi label, lalu satu anggota memverifikasi dan mengoreksi | Selesai: 500 ulasan, empat anggota |

Kebutuhan alat verifikasi, dari [tinjauan pustaka](literature-review.md#1-pelabelan-dengan-bantuan-llm):

- Untuk setiap aspek ada kolom label LLM, kolom `setuju`/`salah`, dan kolom
  label pengganti yang hanya diisi bila `salah`.
- Catat waktu mulai dan selesai per lembar, agar waktu verifikasi per ulasan
  bisa dilaporkan.
- Ekspor `verified.csv` dan ringkasan: tingkat koreksi per aspek dan
  persentase ulasan yang diterima utuh.
- Lembar `gold_test` tidak boleh berisi label LLM.

Sampai alat verifikasi tersedia, isi hanya baris `gold_test` pada lembar
`gold_<nama>.csv`. Baris latih dan validasi menunggu label LLM. Beban per
orang tetap: 100 latih dan 25 validasi untuk diverifikasi, serta 150 uji
untuk dilabeli. Split dan penugasan tidak berubah.

## Batas pekerjaan

- Efraim/Melvyn menyediakan dataset mentah, sumber, dan catatan scraping.
  Dataset lengkap tersedia sejak 4 November 2026. Preprocessing dan split
  sekarang dibuat dengan `src/preprocess.py` untuk melanjutkan pekerjaan
  Bambang. Seluruh tim menggunakan satu versi split yang sama.
- Bambang menyiapkan lembar, memeriksa label, merangkum perbedaan, memperbarui
  pedoman setelah diskusi, dan mengekspor hasil kesepakatan.
- Semua anggota memberi label secara mandiri sebelum melihat label lain.
- Geraldyn dapat memakai laporan kappa sebelum adjudikasi; implementasi
  evaluasi model/F1 tetap terpisah. Jap memakai kalibrasi final untuk prompt.

Lembar kosong dari data nyata sudah disiapkan lokal pada 4 November 2026:
50 kalibrasi dan 275 penugasan gold per orang. Hasil preprocessing ada di
[laporan preprocessing](../../results/preprocessing/v1/README.md).
Pada 4 November 2026 label gold, kappa kelompok, dan pedoman final belum
tersedia; status terkini ada di bagian "Perubahan" di atas. Jangan mengambil sampel baru yang berbeda untuk tiap anggota. Kalibrasi
tetap terpisah dari gold dan silver.

## 1. Buat lembar kosong setelah data diterima

Kode hanya memakai standard library Python; target proyek tetap Python 3.14.
Dari akar repo:

```text
python src/annotation.py prepare --reviews data/processed/reviews_clean.csv --split data/annotations/split.csv
```

Input clean harus memiliki `reviewId` dan `text_llm`; input split tepat
`reviewId,split`. Split yang diterima adalah 50 `kalibrasi`, 400 `gold_train`,
100 `gold_val`, 300 `gold_test`, serta sisanya `silver`. ID harus unik dan
ditemukan di clean. Kode ini tidak menggantikan pemeriksaan duplikasi teks
atau stratifikasi rating oleh pembuat split.

Keluaran lokal di `data/annotation_workspace/` sudah diabaikan Git:

- Empat `kalibrasi_<nama>.csv`: 50 ID dan teks yang sama untuk semua anggota.
- Empat `gold_<nama>.csv`: masing-masing 275 ulasan (100 latih, 25 validasi,
  150 uji). Setiap pasangan anggota berbagi 50 ulasan uji. Total 800 ulasan
  unik dengan 1.100 penugasan gold; kalibrasi menambah 50 per orang.
- `manifest.json`: hash SHA-256 sumber, pembagian ID, dan hash teks. Seed 42
  hanya mengacak urutan/penugasan; keanggotaan split tidak diubah.

Nama anggota pada file: `bambang`, `efraim` (Melvyn), `jap`, `geraldyn`.
Label awal sengaja kosong. Rating, jenis split, versi, dan prediksi LLM
tidak ditampilkan agar anotasi berdasarkan teks. Teks yang diawali karakter
formula diberi apostrof pada lembar kerja saja; teks model tidak diubah.

Folder keluaran harus belum ada; kode menolak menimpa hasil. Untuk putaran
baru, gunakan `--workspace` baru di dalam `data/annotation_workspace/` dan
pertahankan paket lama. Gunakan parameter workspace yang sama pada audit
dan finalize putaran tersebut.

## 2. Kalibrasi 50 ulasan secara mandiri

Bagikan satu lembar kepada masing-masing anggota secara privat. Buka di
Excel/Sheets atau editor CSV. Simpan kembali sebagai CSV UTF-8, pemisah koma,
dengan nama yang sama (UTF-8 dengan/tanpa BOM diterima).

- Hanya isi delapan aspek dan `catatan`. Jangan ubah ID, anotator, atau teks;
  jangan mengurutkan satu kolom tanpa kolom lainnya.
- Isi setiap aspek dengan `tidak_disebut`, `positif`, `negatif`, atau `netral`.
- Aspek: `akun_login`, `registrasi_data`, `fitur_kesehatan`, `performa`, `pembaruan_aplikasi`, `layanan_pelanggan`,
  `kemudahan_penggunaan`, `umum`. Umum tidak boleh bersama aspek khusus.
- Catat kasus ambigu untuk diskusi. Jangan mengisi kalibrasi atau
  `gold_test` memakai prediksi LLM; set uji harus dilabeli tanpa label LLM.

Setelah empat lembar lengkap:

```text
python src/annotation.py audit --phase kalibrasi --output data/annotation_workspace/audit_kalibrasi_v1
```

Hasil: `agreement.csv` (kesepakatan dan Cohen's kappa nominal tanpa bobot
per pasangan/per aspek), `resolutions.csv` (sel yang berbeda), dan
`report.json` (jumlah, hash input, serta metrik sebelum adjudikasi).
Jika hanya ada satu kelas yang sama, kappa tidak terdefinisi: JSON `null`,
CSV kosong, dengan catatan khusus; bukan kappa nol atau bukti sempurna.
Kode tidak menetapkan ambang lulus kalibrasi sepihak.

Bahas perbedaan berempat. Isi `final_label`, `adjudicator` (nama anggota),
dan alasan di `catatan` pada `resolutions.csv`; perbarui pedoman sesuai
kesepakatan. Simpan anotasi awal agar kappa tetap mengukur penilaian mandiri,
bukan kesepakatan setelah diskusi. Jika perlu kalibrasi ulang, simpan sebagai
putaran baru dengan versi pedoman yang dicatat.

```text
python src/annotation.py finalize --phase kalibrasi --resolutions data/annotation_workspace/audit_kalibrasi_v1/resolutions.csv --output data/annotations/kalibrasi_v1
```

## 3. Anotasi gold setelah pedoman disepakati

Isi lembar `gold_<nama>.csv` masing-masing, lalu jalankan:

```text
python src/annotation.py audit --phase gold --output data/annotation_workspace/audit_gold_v1
```

Perbedaan set uji diputuskan anggota ketiga yang bukan kedua anotator awal
pada ulasan tersebut; alat menegakkan aturan itu. Isi label, adjudicator,
dan alasan. Jangan mengubah label berdasarkan prediksi model agar skor naik.

```text
python src/annotation.py finalize --phase gold --resolutions data/annotation_workspace/audit_gold_v1/resolutions.csv --output data/annotations/final_v1
```

Jika tidak ada konflik, `--resolutions` boleh dihilangkan. Label kosong,
konflik belum selesai, atau label awal yang berubah sesudah audit ditolak.
Buat audit baru jika anotasi awal diubah. Kontradiksi umum/aspek khusus
pada label akhir juga ditolak dan perlu dibahas ulang.

Ekspor berisi `gold.csv` (800 ID, delapan label), `gold_<nama>.csv` (label awal
tanpa teks), `provenance.csv` (asal keputusan tiap sel), dan `report.json`
(metrik sebelum adjudikasi, hash input/keputusan). Teks dan catatan bebas
tidak ikut diekspor. Simpan lembar dan alasan asli di workspace privat.

Gunakan versi gold yang ditinjau bersama pada pipeline Jap/Geraldyn. Jika
pipeline memerlukan `data/annotations/gold.csv`, salin hasil final yang
sudah diperiksa ke path itu dan catat versi sumber; jangan menimpa label
lama secara diam-diam. Jangan unggah lembar kerja berisi teks.

## Pertanyaan yang perlu diselesaikan saat kalibrasi

- Bagaimana memilih satu label jika pujian dan keluhan membahas aspek sama?
- Bagaimana membedakan pertanyaan netral dari keluhan berbentuk tanya?
- Apakah keluhan CS/privasi cukup sering untuk mengubah kategori? Catat
  perubahan sebelum anotasi gold, beserta contoh dan alasan keputusan.

Ini pertanyaan terbuka, bukan penambahan label atau perubahan metode sepihak.

## Pemeriksaan kode

```text
python -m unittest discover -s tests -v
python -m compileall -q src tests
git diff --check
```

Delapan tes memakai 850 ulasan buatan di folder sementara yang otomatis
dihapus. Tes memeriksa penugasan, pemisahan ID, label kosong, kecocokan teks,
kappa yang dihitung manual, adjudikasi pihak ketiga, ekspor tanpa teks, dan
larangan menimpa hasil. Tes ini bukan penilaian anotator atau model ABSA.
