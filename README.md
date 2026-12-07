# Web Mining - ABSA Kelompok 2

Proyek mata kuliah Web Mining Kelompok 2: analisis sentimen berbasis aspek
(Aspect-Based Sentiment Analysis / ABSA), mencakup pengumpulan data,
preprocessing, pemodelan, dan evaluasi.

## Status dan anggota

Topik (disetujui kelompok 3 November 2026, menunggu konfirmasi dosen): ABSA
ulasan Google Play SATUSEHAT Mobile, dengan perbandingan label manual dan
label LLM serta pelacakan sentimen aspek per versi aplikasi. Rincian ada di
[usulan week 10](docs/week-10/README.md) dan
[keputusan metode](docs/project/method-decisions.md). Masukan dosen
6 November 2026 sudah diterapkan: data latih sama untuk semua model (label
LLM yang diverifikasi anggota), set uji manual tanpa label LLM, IndoBERT-p1,
tugas multi-aspek dengan delapan kategori, dan delapan model yang
dilaporkan per aspek. Kode pipeline lengkap tersedia (lihat
[cara menjalankan dan menguji](docs/project/pipeline.md)); hasil akhir
tersedia untuk delapan model pada 150 ulasan uji berlabel satu anotator (Jap). Sejak 8 Desember 2026 seluruh 500 label latih/validasi sudah diverifikasi empat anggota dan B1, B4, B2, serta B2-L dilatih ulang (lihat [hasil terbaru](results/verifikasi_500/README.md) dan [status implementasi](docs/project/implementation-status.md)).

| Anggota | NRP | Peran awal |
|---|---|---|
| Bambang Herlambang | 5803024019 | Preprocessing dan anotasi |
| Efraim Melvyn Rafelino Lahai | 5803024009 | Pengumpulan dan eksplorasi data |
| Jap Robertus Kurniawan Setiabudi | 5803024004 | Pemodelan ABSA |
| Robertus Geraldyn Alexandro Gabeler | 5803024025 | Evaluasi dan analisis |

Rincian [pembagian per minggu](docs/project/collaboration-plan.md#pembagian-pekerjaan-per-minggu)
menjelaskan kontribusi berempat setiap minggu sesuai peran. Subtugas dapat
disesuaikan berdasarkan beban nyata; week 14 hanya jika diminta dosen.

## Tahap tugas

| Week | Kegiatan |
|---|---|
| 10 | Dataset dari Kaggle atau scraping (disarankan); contoh dan karakteristik data, BOD, serta algoritma |
| 11-12 | Coding: preprocessing, mining, evaluation |
| 13 | Laporan pertama |
| 14 | Percobaan tambahan jika diminta |
| 15 | Artikel bahasa Indonesia |
| 16 | Presentasi |

Kelas setiap Rabu, dengan acuan week 11 pada 4 November 2026.
Kalender lengkap ada di [timeline](docs/project/timeline.md).
Tanggal kelas bukan otomatis tenggat pengumpulan; tenggat, format BOD,
dan template artikel mengikuti arahan dosen.

## Struktur repository

```text
.
├── .github/
│   ├── ISSUE_TEMPLATE/
│   ├── workflows/ci.yml
│   ├── dependabot.yml
│   └── pull_request_template.md
├── .editorconfig
├── .gitattributes
├── .gitignore
├── .python-version
├── README.md
├── CONTRIBUTING.md
├── SECURITY.md
├── requirements.txt
├── data/
│   ├── raw/
│   ├── processed/
│   └── annotations/
├── notebooks/
├── src/
├── results/
│   ├── metrics/
│   └── figures/
└── docs/
    ├── project/
    ├── week-10/
    ├── laporan/
    ├── artikel/
    └── presentasi/
```

Folder berisi README penjelas. Notebook/modul dibuat saat pengerjaan dimulai.
Sumber, izin, dan petunjuk dataset dicatat di [data/README.md](data/README.md).
Data berukuran besar atau yang distribusinya dibatasi dapat disertakan melalui
tautan dan prosedur pengambilan.

## Pengembangan

Gunakan Python 3.14 sesuai `.python-version`. Cara membuat environment,
menambah dependensi, mengerjakan branch/PR, dan mencatat eksperimen ada di
[CONTRIBUTING.md](CONTRIBUTING.md). Perhatikan [SECURITY.md](SECURITY.md)
untuk kredensial, sumber teks, dan data pribadi.

Pengambilan ulasan:

```text
python src/scrape_reviews.py --app com.telkom.tracencare --count 15000
```

Pipeline ABSA (10 November 2026):

| Langkah | Kode |
|---|---|
| Skema delapan aspek dan aturan agregasi | [`src/absa_schema.py`](src/absa_schema.py) |
| Normalisasi slang dan tokenisasi | [`src/text_features.py`](src/text_features.py) |
| Lembar Excel label rinci (manual dan LLM) | [`src/label_excel.py`](src/label_excel.py) |
| Pelabelan Gemini/Ollama | [`src/llm_label.py`](src/llm_label.py) |
| Verifikasi dua langkah | [`src/verification.py`](src/verification.py) |
| B1-LR/SVM/NB, B4 BiLSTM, B2/B2-L IndoBERT-p1 | [`src/models_classic.py`](src/models_classic.py), [`src/model_bilstm.py`](src/model_bilstm.py), [`src/model_indobert.py`](src/model_indobert.py) |
| Evaluasi per aspek dan paired bootstrap | [`src/evaluate.py`](src/evaluate.py) |
| Ekspor satu anotator dan kesepakatan dengan Gemini | [`src/single_annotator.py`](src/single_annotator.py) |
| Keluhan per aspek dan per versi | [`src/version_analysis.py`](src/version_analysis.py) |
| Perbandingan lembar manual vs LLM, pratinjau | [`src/compare_labels.py`](src/compare_labels.py), [`src/preview_cv.py`](src/preview_cv.py) |

Tes: `python -m unittest discover -s tests -v`.

Perangkat kalibrasi dan anotasi manusia sudah tersedia di
[`src/annotation.py`](src/annotation.py). Ikuti
[alur anotasi](docs/project/annotation-workflow.md) setelah clean + split
dibagikan Efraim. Alat ini membuat lembar kosong dan memeriksa label, bukan
memprediksi atau mengklaim label gold sudah tersedia.

## Laporan pertama week 13

- [Laporan pertama week 13 (.docx)](docs/laporan/Week_13_Laporan_Pertama_ABSA_SATUSEHAT.docx)
  dan [PDF untuk pengumpulan](docs/laporan/Week_13_Laporan_Pertama_ABSA_SATUSEHAT.pdf).
  Satu laporan merangkum pekerjaan week 10-12: dataset, karakteristik data,
  BOD, algoritma, preprocessing, pemodelan, dan evaluasi.
- Revisi dosen: hasil LR, SVM, Naive Bayes, dan Gemini diperjelas pada
  bagian 10.9.1; confusion matrix dan pembahasannya pada bagian 10.9.2.
  [Hasil evaluasi](results/metrics/README.md) memuat skor pada 150 ulasan uji,
  matriks delapan aspek per model, dan CSV sumber gambar.
- [Status sampai week 13](docs/project/implementation-status.md#laporan-pertama-week-13-14-november-2026)
  menjelaskan hasil yang tersedia dan batasnya. Hasil berasal dari satu
  anotator; seluruh delapan jenis model kini memiliki hasil pada 150 ulasan. Pengumpulan ke dosen
  tidak ditandai selesai.
- Berkas week 10-11 dan laporan gabungan lama dipertahankan sebagai arsip;
  lihat [daftar laporan](docs/laporan/README.md).
- [Laporan progres week 12 terpisah (PDF)](docs/laporan/Week_12_Pemodelan_Evaluasi_ABSA_SATUSEHAT.pdf)
  dan [Word](docs/laporan/Week_12_Pemodelan_Evaluasi_ABSA_SATUSEHAT.docx)
  memuat pemodelan dan evaluasi delapan jenis model. Laporan week 13
  tetap merangkum seluruh pekerjaan week 10-12.

Catatan: angka di bagian bertanggal 17 November 2026 di bawah memakai label latih
sebelum verifikasi penuh (hanya 125 dari 500 ulasan diperiksa manusia). Angka
terbaru ada di bagian [Pembaruan 8 Desember 2026](#pembaruan-8-desember-2026-verifikasi-500-ulasan-dan-pelatihan-ulang).

Pembaruan 17 November 2026: [IndoBERT base sudah selesai](results/indobert/README.md)
untuk seed 42, 43, dan 44 di Colab T4. F1 pasangan pada 150 ulasan uji:
0,774; 0,764; dan 0,789 (rata-rata 0,775 ± 0,013). Hasilnya telah ditambahkan
ke laporan week 12 dan week 13. Skor pembanding serta label acuan tetap sama.

## CI dan Dependabot

CI berjalan saat push ke `main`, pull request, atau melalui pemicu manual.
Pemeriksaannya: memasang `requirements.txt`, memeriksa kompatibilitas
dependensi, sintaks `.py` di `src/`, serta tes alur anotasi dengan data buatan.
CI menjalankan tes pipeline dengan data buatan; CI tidak menjalankan scraping, notebook, pemanggilan API, atau pelatihan IndoBERT.

Dependabot memeriksa library Python dan GitHub Actions setiap bulan.
Pembaruan dibuat sebagai PR untuk diperiksa sebelum digabung; auto-merge
nonaktif. Dependabot alerts dan PR perbaikan keamanan juga diaktifkan.

## Kolaborasi dan dokumentasi

Gunakan **Issues → New issue** untuk laporan masalah atau usulan perubahan;
issue kosong tetap tersedia untuk tugas lain. Isi template saat membuat PR.
Panduan kerja dan tahapan ada di [docs/project/README.md](docs/project/README.md).
Ringkasan pemeriksaan setup ada di [review setup](docs/project/review-setup.md).

IndoBERT large juga telah selesai untuk tiga seed: **0,765 ± 0,020** F1 pasangan, dibanding base **0,775 ± 0,013**. [Audit large](results/indobert_large/README.md) memuat konfigurasi dan verifikasinya. Laporan Week 12/13 mencakup delapan model pada ringkasan di bawah.

Tahap BiLSTM: [notebook Colab 05](notebooks/05_bilstm_colab.ipynb) siap
menjalankan tiga seed dengan unduhan fastText otomatis. Pilih GPU T4 lalu
**Run all**, dan simpan `hasil_bilstm_lengkap.zip`. Hasil B4 tiga seed telah diterima dan [diverifikasi](results/bilstm/README.md):
F1 pasangan rata-rata **0,373 ± 0,016**. Hasil ini tercakup dalam perbandingan delapan model di bawah.

Qwen dapat dijalankan melalui [notebook Colab 06](notebooks/06_qwen_colab.ipynb):
pilih GPU T4 dan **Run all**. Ollama dipasang di VM Colab, lalu Qwen
memprediksi 150 ulasan uji yang sama. Simpan `hasil_qwen_lengkap.zip`.
Hasil Qwen telah [diverifikasi](results/qwen/README.md): F1 pasangan 0,741 dan macro-F1 sentimen 0,664.

## Hasil delapan model pada 17 November 2026

Seluruh model dinilai pada 150 ulasan uji manual yang sama. F1 pasangan:
Gemini **0,842**; IndoBERT base **0,775 ± 0,013**; large **0,765 ± 0,020**;
Qwen **0,741**; LR **0,727**; SVM **0,705**; NB **0,621**; BiLSTM **0,373 ± 0,016**.
SD sampel hanya untuk tiga model neural yang dijalankan tiga seed; Qwen
adalah satu run inferensi langsung. [Audit Qwen](results/qwen/README.md)
dan [evaluasi 14 run](results/metrics/uji_delapan_model/) memuat metrik,
confusion matrix, serta 38 masalah kutipan pada 28 ulasan. Label tetap berasal
dari satu anotator. Pada tanggal itu 375 label latih/validasi belum diverifikasi;
keadaan itu berubah pada 8 Desember 2026 (bagian di bawah).
Laporan Week 12/13 memakai angka 17 November 2026 dan tidak diubah.

## Pembaruan 8 Desember 2026: verifikasi 500 ulasan dan pelatihan ulang

Keempat anggota memverifikasi 125 ulasan latih/validasi masing-masing, sehingga
seluruh 500 label di `data/annotations/verified.csv` kini diperiksa manusia
(sebelumnya hanya 125 dari Jap; 375 lainnya label Gemini mentah). Sel
dikoreksi 2,4% (96 dari 4.000), ulasan diterima utuh 83,8%, 52,8 detik per
ulasan (tiga pemeriksa; Jap tidak mencatat waktu). Setiap ulasan hanya
diperiksa satu orang, jadi konsistensi antar-pemeriksa tidak dapat diukur.
Label uji tidak berubah: 150 ulasan, satu anotator (Jap), tanpa label LLM.

B1, B4, B2, dan B2-L dilatih ulang pada label baru. Gemini dan Qwen tidak
dilatih sehingga skornya tetap. F1 pasangan pada 150 ulasan uji yang sama:

| Model | Label lama (17 Nov) | Label terverifikasi penuh (8 Des) |
|---|---|---|
| Gemini (tanpa pelatihan) | 0,842 | 0,842 |
| IndoBERT base, tiga seed | 0,775 ± 0,013 | 0,790 ± 0,012 |
| IndoBERT large, tiga seed | 0,765 ± 0,020 | 0,782 ± 0,023 |
| Qwen (tanpa pelatihan) | 0,741 | 0,741 |
| Logistic Regression (seed 42) | 0,727 | 0,697 |
| Linear SVM (seed 42) | 0,705 | 0,706 |
| Naive Bayes (seed 42) | 0,621 | 0,627 |
| BiLSTM, tiga seed | 0,373 ± 0,016 | 0,433 ± 0,042 |

Gemini tetap tertinggi. Kenaikan B2, B2-L, dan B4 sebanding dengan variasi
antar seed dan tidak diuji signifikansinya; penurunan B1-LR tidak ditutupi.
Selisih Gemini dengan IndoBERT tidak nyata pada sebagian seed (150 ulasan uji).
Rincian, bootstrap, dan asal tiap seed ada di
[results/verifikasi_500](results/verifikasi_500/README.md); hasil lama tetap di
folder `colab_v1`.
