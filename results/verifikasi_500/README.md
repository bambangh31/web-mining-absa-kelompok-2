# Hasil setelah verifikasi manusia atas 500 ulasan

Dicatat 8 Desember 2026. Folder ini memuat pelatihan ulang model pada label
latih/validasi yang seluruhnya sudah diverifikasi manusia. Hasil lama
(`results/predictions/`, `results/indobert/`, `results/indobert_large/`,
`results/bilstm/`) tidak diubah dan menjadi pembanding.

## Apa yang berubah pada data

Sebelumnya `verified.csv` berisi 500 ulasan, tetapi hanya 125 yang diperiksa
manusia (Jap); 375 lainnya masih label Gemini mentah. Sekarang keempat
anggota memeriksa 125 ulasan masing-masing.

| Pemeriksa | Ulasan | Sel dikoreksi | Ulasan diterima utuh | Waktu |
|---|---|---|---|---|
| Jap | 125 | 25 (2,5%) | 105 (84,0%) | tidak dicatat |
| Bambang | 125 | 22 (2,2%) | 108 (86,4%) | 2 jam |
| Efraim | 125 | 17 (1,7%) | 108 (86,4%) | 1,5 jam |
| Geraldyn | 125 | 32 (3,2%) | 98 (78,4%) | 2 jam |
| Gabungan | 500 | 96 dari 4.000 (2,4%) | 419 (83,8%) | 52,8 detik per ulasan (tiga pemeriksa) |

- Aspek yang paling sering dikoreksi: `pembaruan_aplikasi` (8,0% sel),
  terutama `netral` atau `positif` menjadi `negatif` pada ulasan yang
  membandingkan dengan PeduliLindungi. Sumber: `results/verifikasi/ringkasan.json`.
- Setiap ulasan diperiksa satu orang, jadi konsistensi antar-pemeriksa tidak
  dapat diukur. Geraldyn menerapkan aturan "perbandingan dengan aplikasi
  lama" lebih luas daripada pemeriksa lain.
- 125 baris Jap identik dengan `verified.csv` sebelumnya.
- Tanggal Mulai/Selesai lembar Efraim dan Geraldyn dikoreksi dari 8 ke 7
  Desember, karena file tersimpan 8 Desember pukul 00:23, sebelum waktu yang
  tertulis. Durasi tidak berubah.
- Label uji tetap sama: `final_v1/gold.csv`, 150 ulasan, satu anotator (Jap).
  Verifikasi hanya menyentuh ulasan latih dan validasi, sehingga tidak ada
  kebocoran ke set uji.

## Hasil B1 (dilatih ulang di laptop)

Perintah dan masukan sama dengan hasil lama; hanya `--labels` yang berubah.
Sebelum itu, menjalankan ulang kode dengan `verified.csv` lama menghasilkan
prediksi yang identik byte demi byte dengan `results/predictions/B1-*_42.csv`,
sehingga selisih di bawah berasal dari label, bukan dari kode.

```text
python src/models_classic.py --labels data/annotations/verified.csv --predict-split gold_test --out results/verifikasi_500/b1
python src/evaluate.py --gold data/annotations/final_v1/gold.csv --ids-split gold_test --out results/verifikasi_500/evaluasi_b1 --pred ...
```

F1 pasangan pada 150 ulasan uji (seed 42, satu run):

| Model | Label latih lama | Label latih terverifikasi penuh | Selisih | Selisih bootstrap 95% |
|---|---|---|---|---|
| B1-LR | 0,727 | 0,697 | -0,030 | [0,011; 0,053] lama lebih tinggi |
| B1-SVM | 0,705 | 0,706 | +0,001 | [-0,027; 0,026] tidak nyata |
| B1-NB | 0,621 | 0,627 | +0,006 | [-0,016; 0,030] tidak nyata |

- Penurunan B1-LR bukan perbaikan. Pemilihan `C` pada validasi bergeser dari
  10 ke 1 (F1 validasi 0,723 menjadi 0,744). Parameter tidak disetel ulang
  berdasarkan skor uji.
- Interval bootstrap hanya mengukur variasi pemilihan 150 ulasan uji, bukan
  variasi pelatihan. Satu run dan satu seed tidak cukup untuk menyimpulkan
  bahwa verifikasi menurunkan LR.
- Di antara model yang dievaluasi di sini, urutannya tidak berubah: Gemini
  (0,842), Qwen (0,741), lalu B1-LR/SVM/NB. Tabel lengkap dan confusion matrix ada di `evaluasi_b1/`.

## Hasil B4, B2, dan B2-L (dilatih ulang di Colab T4)

Dijalankan 8 Desember 2026 pada commit `ce26de6` (hasil gabungan PR #27) dengan
Tesla T4, `torch` 2.14.1, `transformers` 5.22.2. Hash empat masukan
(`reviews_clean.csv`, `split.csv`, `verified.csv`, `gold.csv`) dicek dengan
`assert` di Colab untuk B4 dan dicatat di `manifest.json` untuk B2 dan B2-L;
ketiga manifest berisi hash yang sama. Kode `src/` untuk IndoBERT tidak berubah
sejak commit yang dipakai hasil lama (`f8f8f2b`), sehingga selisih berasal dari
label latih. Hasil lama tetap di `colab_v1/`; hasil baru di `colab_v2/`:

- `results/bilstm/colab_v2/` (B4, seed 42/43/44; cakupan fastText 94,1%, sama
  dengan sebelumnya)
- `results/indobert/colab_v2/` (B2, seed 42/43/44)
- `results/indobert_large/colab_v2/` (B2-L, seed 42/43/44)

F1 pasangan pada 150 ulasan uji manual yang sama:

| Model | Label latih lama | Label latih terverifikasi penuh |
|---|---|---|
| B1-LR (seed 42) | 0,727 | 0,697 |
| B1-SVM (seed 42) | 0,705 | 0,706 |
| B1-NB (seed 42) | 0,621 | 0,627 |
| B4 BiLSTM, rata-rata 3 seed | 0,373 ± 0,016 | 0,433 ± 0,042 (0,392; 0,475; 0,433) |
| B2 IndoBERT base, rata-rata 3 seed | 0,775 ± 0,013 | 0,790 ± 0,012 (0,795; 0,800; 0,777) |
| B2-L IndoBERT large, rata-rata 3 seed | 0,765 ± 0,020 | 0,782 ± 0,023 (0,809; 0,768; 0,770) |
| B3-Gemini (tanpa pelatihan) | 0,842 | 0,842 |
| B3-Qwen (tanpa pelatihan) | 0,741 | 0,741 |

Tabel lengkap, per aspek, bootstrap, dan confusion matrix ada di
`evaluasi_semua/`. Untuk B4 dan B2 rata-rata tiga seed ada di
`rata_rata_seed.json` pada folder `colab_v2`.

Pembacaan yang aman dari angka ini:

- Gemini tetap tertinggi (0,842). Selisih dengan B2 dan B2-L tidak nyata pada
  bootstrap untuk sebagian seed (B2 seed 42 [-0,002; 0,098], seed 43
  [-0,001; 0,090], B2-L seed 42 [-0,011; 0,081]), tetapi nyata untuk B2 seed
  44 [0,021; 0,113] dan semua model B1, B4, dan Qwen. Dengan 150 ulasan uji,
  selisih kecil tidak dapat dibedakan.
- Model neural naik setelah seluruh label diverifikasi, sedangkan B1-LR turun
  dan B1-SVM/NB hampir tidak berubah. Ini satu eksperimen per kondisi; tidak
  diuji apakah kenaikan B2 (0,775 menjadi 0,790) melebihi variasi antar seed,
  yang sendiri sekitar 0,012.
- B2-L naik dari 0,765 ke 0,782 (rata-rata tiga seed), selisih 0,017 yang
  lebih kecil daripada simpangan baku kedua kondisi (0,020 dan 0,023); tidak
  diuji apakah selisih itu melebihi variasi antar seed. Seed 42 (0,809) lebih
  tinggi daripada dua seed lain (0,768 dan 0,770). Selisih dengan Gemini tidak
  nyata untuk seed 42 ([-0,011; 0,081]) tetapi nyata untuk seed 43 ([0,026;
  0,125]) dan seed 44 ([0,028; 0,122]); karena itu klaim "B2-L setara Gemini"
  tidak didukung oleh tiga seed ini.
- B4 bervariasi besar antar seed (0,392 sampai 0,475). Skor rata-ratanya masih
  jauh di bawah model lain.

### Cara menjalankan

Pelatihan dijalankan lewat Colab MCP Server (commit `b9ab3899` dari
`googlecolab/colab-mcp`) yang menjalankan sel notebook 03, 04, dan 05 di tab
Colab. Berbeda dari notebook: pelatihan memakai `subprocess` dengan keluaran
ditangkap dan tidak mengunduh ZIP per seed; hasil hanya dikemas dan diunduh
setelah selesai. Perintah pelatihan dan argumennya sama. Evaluasi
(`src/evaluate.py` dan `rata_rata_seed.json`) dihitung di laptop dari prediksi
yang diunduh, bukan di Colab. Hash `.tar.gz` yang diunduh dicocokkan dengan
hash yang dicetak di Colab sebelum dipakai.

### B2-L: asal ketiga seed

Sesi Colab pertama kehabisan unit komputasi (0,18 unit tersisa) setelah seed
42; seed 43 yang berjalan saat itu dihentikan. Seed 43 dan 44 dijalankan di
sesi Colab kedua (T4, 492 detik untuk seed 43) pada commit dan hash masukan yang
sama dengan seed 42 (`manifest_seed43.json`; hanya `started_utc` yang berbeda).
Koneksi Colab MCP terputus saat seed 44 berjalan. Seed 44 tetap selesai di VM
dan arsipnya (`hasil_indobert_large_seed43_44.tar.gz`) diunduh ulang sesudahnya;
hash arsip cocok dengan yang dicetak di Colab dan prediksi seed 43 di arsip itu
identik byte demi byte dengan yang diunduh lebih dulu.

### Catatan lain

Hash `verified.csv` yang tercatat di `data/annotations/final_v1/report.json`
dan `results/kesepakatan/ringkasan.json` dihitung dari berkas di Windows (akhir
baris CRLF). Hash di notebook (`e4fd03e264430846ab8b25eaa42deee2a32c3a8daca48dac5c07571b41988949`)
dihitung dari isi di Git (LF), karena Colab mengunduh dari Git. Notebook 03, 04,
dan 05 sudah diperbarui ke commit `ce26de6` dan hash baru.

## Analisis keluhan per aspek dan per versi (diulang pada label baru)

Analisis RQ3 diulang dengan `src/version_analysis.py` setelah seluruh 500 label
latih/validasi diverifikasi, dengan keluaran di `analisis_versi/` dan
`figures/keluhan_per_versi.png`:

```text
python src/version_analysis.py --test-metrics results/verifikasi_500/evaluasi_semua/metrik.json --out results/verifikasi_500/analisis_versi
```

- Label manusia kini 650 ulasan (150 uji + 500 latih/validasi), sebelumnya
  275. Urutan keluhan: performa 31,8%, pembaruan aplikasi 30,9%, akun login
  28,0%, fitur kesehatan 20,0%, registrasi data 16,0%. Tiga teratas
  berinterval tumpang tindih; sebelumnya pembaruan aplikasi berada di puncak.
- B1-LR baru (`C` = 1) dipakai untuk 32.843 ulasan bersih; lima aspek yang
  F1 pasangan ujinya di atas 0,6 ditampilkan (sama dengan sebelumnya). Puncak
  per aspek bergeser sedikit pada registrasi data (6.2.2) dan pembaruan
  aplikasi tetap di 5.3.2 (51,2%).
- Perubahan kode: kolom `sumber` pada `ringkasan.json` sebelumnya tertulis
  tetap "150 uji manual + 125 latih/validasi terverifikasi"; sekarang dihitung
  dari data. Hasil lama di `results/analisis_versi/` tidak diubah.
- Angka per versi bersifat indikatif karena berasal dari prediksi model
  dengan F1 pasangan 0,67 sampai 0,83.
