# Status implementasi ABSA

Catatan awal: 1 November 2026. Ini adalah status fondasi repository;
pembaruan berikutnya mengikuti commit dan pekerjaan nyata.

Bagian bertanggal di bawah adalah catatan pada tanggalnya dan tidak diubah
setelahnya. **Status terkini ada di
[Verifikasi 500 ulasan lengkap (8 Desember 2026)](#verifikasi-500-ulasan-lengkap-8-desember-2026)**
(bagian terakhir); angka sebelum tanggal itu memakai label latih yang baru
125 dari 500 ulasannya diperiksa manusia.

## Sudah tersedia

| Bagian | Hasil | Batas |
|---|---|---|
| Struktur kerja | data/raw, processed, annotations; notebooks; src; results; docs | Berisi petunjuk; belum ada dataset atau implementasi ABSA |
| Kolaborasi | CONTRIBUTING, SECURITY, template issue/PR, empat nama/NRP, peran dan rencana per minggu; kalender Rabu dengan acuan week 11 pada 4 November 2026 | Pembagian dapat disesuaikan dengan beban nyata; tanggal kelas bukan otomatis tenggat pengumpulan |
| Python | Acuan 3.14 (diganti dari 3.12 pada 3 November 2026), requirements.txt, format file dan ignore | Library model ditambahkan saat kodenya tersedia |
| CI | Instalasi requirements, pip check, sintaks .py dalam src | Belum menjalankan scraping, notebook, ekstraksi aspek, atau sentimen |
| Dependabot | Pembaruan pip/Actions bulanan; alerts dan PR perbaikan keamanan | PR perlu diperiksa; bukan audit dataset atau hasil model |
| Pengaturan repo | Private, main, squash merge, hapus branch setelah merge | Auto-merge nonaktif; tidak mengklaim branch protection aktif |

CI fondasi pada commit `43aa953` telah berhasil:
[Python CI](https://github.com/bambangh31/web-mining-absa-kelompok-2/actions/runs/41279423912).
Keberhasilan itu membuktikan setup awal dapat dijalankan, bukan kualitas
hasil ABSA. Status CI perubahan berikutnya diperiksa pada commit terkait.

## Usulan topik dan pilot data (3 November 2026)

| Bagian | Hasil | Batas |
|---|---|---|
| Topik dan metode | [Usulan week 10](../week-10/README.md): ACSA ulasan SATUSEHAT Mobile, label manual vs label LLM, analisis per versi | Disetujui kelompok 3 November 2026; menunggu konfirmasi dosen |
| Keputusan teknis | [Keputusan metode](method-decisions.md): LLM, encoder, preprocessing, pembagian data, format file, metrik | Batas kuota Gemini belum diperiksa di akun kelompok |
| Pengambilan data | `src/scrape_reviews.py` diuji lokal (Python 3.14, `google-play-scraper` 1.2.7): 15.000 ulasan tersimpan dengan 9 kolom | File uji ada di laptop Efraim, belum dibagikan |
| Eksplorasi data | `src/pilot_stats.py`; statistik 2.000 dan 15.000 ulasan di [data/README.md](../../data/README.md) | Persentase aspek masih perkiraan kata kunci, bukan label |
| Panduan anotasi | Kategori aspek, label, dan format file di [data/annotations](../../data/annotations/README.md) | Belum dikalibrasi |

## Perangkat anotasi Bambang (3 November 2026)

- `src/annotation.py`: lembar kalibrasi yang sama (50 ulasan per anggota),
  pembagian gold 275 penugasan per anggota (800 ulasan unik; set uji ganda),
  pemeriksaan label/ID/teks, kappa per aspek sebelum adjudikasi, dan ekspor
  label tanpa teks setelah perbedaan diselesaikan.
- [Alur penggunaan](annotation-workflow.md): bahan dari Efraim, kalibrasi,
  format keputusan, dan penyelesaian perbedaan oleh pihak ketiga.
- `tests/test_annotation.py`: delapan tes perilaku dengan 850 ulasan buatan
  dalam folder sementara, bukan dataset atau hasil anotasi nyata.
  CI ditambah untuk menjalankan tes pada Python 3.14.
- Pengguna mengonfirmasi dataset belum dibagikan. Belum ada kalibrasi
  manusia, kappa kelompok, gold aktual, atau pedoman yang diklaim final.
  Preprocessing/model serta tugas Efraim, Jap, dan Geraldyn tetap mengikuti
  keputusan yang ada.

## Revisi masukan dosen dan pipeline ABSA (10 November 2026)

| Bagian | Hasil | Batas |
|---|---|---|
| Skema | Delapan kategori aspek (tambah `pembaruan_aplikasi`, `layanan_pelanggan`), aturan agregasi penyebutan ke label per ulasan (`src/absa_schema.py`); `annotation.py` memakai skema yang sama | Lembar kalibrasi/gold lama berisi enam kolom; buat workspace baru sebelum diisi |
| Preprocessing | Hash clean/split diulang dan sama persis; normalisasi slang B1 diterapkan (75,1% ulasan, 12,7% token berubah); tokenisasi untuk BiLSTM | Kamus slang tidak berlisensi eksplisit, diunduh terpisah |
| Lembar label manual | 354 ulasan, 674 penyebutan diperiksa terhadap data asli; 33 koreksi (kata aspek tidak cocok dengan bukti, kategori tertukar, opini terlewat); versi kosong dikembalikan kosong; ditambah lembar Kategori Aspek dan Label per Ulasan | Hanya 5 ulasan termasuk set uji; bukan pengganti 300 ulasan uji dua anotator |
| Label LLM | `src/llm_label.py`, prompt v1, `gemini-3.5-flash-lite`; lembar Excel versi LLM; perbandingan `src/compare_labels.py` | Kuota gratis kecil (20 permintaan/hari per model pada gemini-3.5-flash). 300 ulasan uji sudah dilabeli (`data/annotations/llm_gemini-3.5-flash-lite.csv`); 500 ulasan latih/validasi dilanjutkan pada hari berikutnya |
| Verifikasi | Lembar dua langkah per anggota dan ekspor `verified.csv` + tingkat koreksi (`src/verification.py`) | Menunggu label LLM 800 ulasan dan pengisian anggota |
| Model | Kode B1-LR/SVM/NB, B4, B2, B2-L, B3 (Gemini/Ollama) dengan data dan aturan keluaran yang sama | IndoBERT berhenti karena RAM laptop habis setelah model termuat; dijalankan di Colab. fastText belum diunduh |
| Evaluasi | Metrik keseluruhan dan per aspek, kappa, paired bootstrap (`src/evaluate.py`); pratinjau 5-fold B1 pada lembar manual (`src/preview_cv.py`) | Pratinjau bukan hasil set uji |
| Tes | 30 tes data buatan lulus (sebelumnya 15) | Tes tidak menilai kualitas label manusia atau model pada data asli |

Cara menjalankan setiap langkah dan keluarannya ada di
[pipeline](pipeline.md).

## Label satu anotator, verifikasi, dan evaluasi (11 November 2026)

Keputusan kelompok: kalibrasi, gold, dan verifikasi hanya dikerjakan Jap.
Lembar anggota lain dihapus; rancangan disesuaikan, bukan diisi otomatis.

| Bagian | Hasil | Batas |
|---|---|---|
| Kalibrasi | 50 ulasan lengkap (`data/annotations/kalibrasi_v1/`) | Tidak ada kappa antar-anggota |
| Set uji | 150 ulasan `gold_test` milik Jap, tanpa label LLM (`data/annotations/final_v1/gold.csv`) | 150 ulasan uji lain tidak berlabel manusia; tanpa adjudikasi |
| Verifikasi | 125 ulasan, 2,5% sel dikoreksi, 84,0% diterima utuh (`results/verifikasi/ringkasan.json`); `verified.csv` berisi 500 ulasan, 375 tetap label Gemini (`verifier` kosong) | Waktu Mulai/Selesai tidak diisi |
| Kesepakatan | Manual vs Gemini pada 150 uji: 94,6% sel, kappa rata-rata 0,777; verifikasi vs Gemini 0,850 (`results/kesepakatan/`) | Pengganti kappa antar-manusia. Baris latih/validasi lembar gold identik dengan verifikasi |
| Model | B1-LR 0,727, B1-SVM 0,705, B1-NB 0,621, B3-Gemini 0,842 F1 pasangan uji; Gemini nyata lebih baik (bootstrap) (`results/metrics/uji/`) | B4, B2, B2-L, B3-Qwen belum dijalankan |
| Ablasi | B1 dari label Gemini mentah: selisih paling besar 0,010 (`results/ablasi_tanpa_verifikasi/`) | Hanya 25 sel yang berubah |
| Analisis versi | Keluhan per aspek (275 ulasan diperiksa manusia) dan per versi dengan B1-LR (`results/analisis_versi/`, `results/figures/keluhan_per_versi.png`) | Per versi bersifat indikatif |
| Laporan | `docs/laporan/Laporan ABSA SATUSEHAT.docx` bagian 10.7-10.12 | Perbarui daftar isi di Word (klik kanan, Update Field) |

## Laporan pertama week 13 (14 November 2026)

Status terbaru ini menggantikan daftar pekerjaan awal yang belum tersedia
pada 3 November. Hasil sebelumnya tetap dicatat pada bagian bertanggal di atas.

| Tahap | Bukti yang tersedia | Batas |
|---|---|---|
| Week 10 | Dataset 39.995 ulasan, contoh dan karakteristik data, BOD, rancangan algoritma; bab 1-5 | Penggunaan data dan BOD dijelaskan dalam lingkup proyek |
| Week 11-12 | Preprocessing dan split; label manual/LLM; verifikasi; kode dan prediksi LR, SVM, NB, Gemini | 150 ulasan uji dilabeli satu anotator; 375 label latih/validasi belum diverifikasi |
| Evaluasi | F1 pasangan LR 0,727, SVM 0,705, NB 0,621, Gemini 0,842; per aspek, bootstrap, dan analisis versi | Skor dihitung ulang dari prediksi yang sudah ada; tanpa pelatihan baru |
| Revisi dosen | Confusion matrix empat label gabungan dan delapan aspek per model; tabel kesalahan dan perbandingan empat model | Matriks gabungan berisi 1.200 keputusan aspek dari 150 ulasan, bukan 1.200 ulasan |
| Week 13 | [Laporan pertama DOCX](../laporan/Week_13_Laporan_Pertama_ABSA_SATUSEHAT.docx) dan [PDF](../laporan/Week_13_Laporan_Pertama_ABSA_SATUSEHAT.pdf), 45 halaman; daftar isi diperbarui dan tata letak diperiksa | Dokumen siap untuk review kelompok dan pengumpulan; tidak ada bukti pengumpulan ke dosen |
| Pengujian revisi | 34 tes: 33 lulus, 1 tes BiLSTM dilewati karena PyTorch tidak terpasang; sintaks dan konsistensi matriks diperiksa | Pemeriksaan lokal memakai Python 3.12; CI memakai Python 3.14 |

Cara menghitung ulang dan definisi confusion matrix ada di
[hasil evaluasi](../../results/metrics/README.md). Nilai mentah berada di
`results/metrics/uji/metrik.json` dan `confusion_matrix/matriks.csv`.

## Hasil IndoBERT base diterima (17 November 2026)

- Pelatihan base selesai di Colab Tesla T4 untuk seed 42, 43, dan 44:
  F1 pasangan uji 0,774194; 0,763636; dan 0,788546. Rata-rata ± SD:
  **0,775459 ± 0,012503** pada 150 ulasan manual yang sama.
- Input 400 latih, 100 validasi, 150 uji; hash empat sumber cocok dengan
  commit `f8f8f2b`. Prediksi dan seluruh skor tujuh run diverifikasi ulang.
  [Bukti dan ringkasan](../../results/indobert/README.md) membedakan hasil
  setiap seed, rata-rata, dan pemilihan matriks seed 44 berdasarkan validasi.
- Saat pembaruan base, tersedia lima jenis model. Gemini tetap tertinggi secara F1 pasangan;
  IndoBERT base tertinggi di antara model terlatih. Tidak menyatakan
  signifikansi perbandingan rata-rata tiga seed tanpa pengujian khusus.
- Laporan week 12 dan 13 diperbarui berikut tabel keseluruhan/per aspek,
  matriks lima model, dan batas eksperimen. Pembaruan large tercatat di bawah; BiLSTM dan Qwen
  belum dievaluasi; label uji masih berasal dari satu anotator.

## Tahap berikutnya

- Review kelompok dan penyerahan laporan pertama ke dosen melalui kanal kelas.
- Week 14: percobaan tambahan jika diminta dosen; seluruh delapan jenis model
  sudah memiliki hasil pada 150 ulasan yang tersedia.
- Week 15: artikel bahasa Indonesia berdasarkan hasil aktual dan template dosen.
- Week 16: slide dan latihan presentasi.

Ketentuan tugas tidak mencantumkan batas tanggal dan waktu pengumpulan.
Tanggal kelas pada timeline merupakan acuan kerja, bukan tenggat resmi.

## Format pembaruan status

Saat satu bagian selesai, catat tanggal, commit/versi, cara menjalankan,
hasil pemeriksaan, tautan bukti, keterbatasan, dan ketergantungan yang tersisa.
Bedakan hasil otomatis, pemeriksaan manual, rencana, serta keputusan kelompok.
Jika ada demo atau deployment di kemudian hari, dokumentasikan cara akses
dan status aktual setelah implementasinya tersedia.

## Hasil IndoBERT large diterima (17 November 2026)

Tiga seed 42/43/44 telah selesai pada T4: F1 0,742857; 0,781553; 0,770642. Rata-rata ± SD sampel **0,765018 ± 0,019952**, pada 150 ulasan yang sama. Hash input, ID, label, konfigurasi, dan skor dihitung ulang. Micro-batch 4 × akumulasi 4 = batch efektif 16. [Audit](../../results/indobert_large/README.md) mencatat seed 43 sebagai matriks perwakilan berdasarkan validasi. Kini tersedia enam jenis model; laporan Week 12/13 dan matriks enam model telah diperbarui. Selisih dengan base tidak diklaim signifikan. BiLSTM dibahas pada pembaruan berikutnya; Qwen belum dievaluasi.

## Arsip persiapan BiLSTM Colab sebelum hasil diterima

- [Notebook 05](../../notebooks/05_bilstm_colab.ipynb) menyiapkan unduhan
  fastText Indonesia, subset kata latih, pelatihan tiga seed, evaluasi pada
  150 ID manual yang sama, dan ekspor ZIP kemajuan/akhir.
- Kosakata B4 diperbaiki menjadi hanya dari latih. CPU/CUDA dipilih secara
  eksplisit dan dicatat; fastText wajib untuk hasil eksperimen.
- Sebanyak 41 tes lulus pada Python 3.12.14/PyTorch 2.15.0 CPU. Alur notebook
  juga diuji menggunakan fixture sintetis 400/100/150: tiga seed satu epoch,
  pemulihan antar-seed lengkap, simulasi gagal, evaluasi 13 run, dan ZIP.
- Sel koneksi Colab dan unduhan internet tidak dijalankan dalam uji fixture.
  Pelatihan GPU dan eksperimen B4 aktual belum dijalankan; laporan tidak
  ditambah skor sintetis. Qwen tetap belum dievaluasi.

## Hasil BiLSTM diterima (17 November 2026)

BiLSTM + fastText selesai pada Colab T4 untuk seed 42/43/44. F1 pasangan uji
0,355062; 0,380841; 0,383901, rata-rata ± SD sampel **0,373268 ± 0,015841**.
Input tetap 400 latih, 100 validasi, dan 150 uji manual. Hash empat input,
seluruh kode sumber, dan kosakata train-only cocok; semua 13 metrik dalam
paket dihitung ulang dari prediksi. Cakupan fastText tercatat 1.419/1.508 kata
latih (94,1%). ZIP tidak memuat vektor, sehingga hash byte vektor tidak
diperiksa ulang secara lokal. [Audit dan hasil](../../results/bilstm/README.md).
Laporan Week 12/13 kini memuat tujuh jenis model dan confusion matrix terbaru.
Prediksi BiLSTM hanya negatif/tidak disebut; hasil rendah tetap dilaporkan
tanpa mengubah parameter berdasarkan uji. Qwen belum dievaluasi.

## Arsip persiapan Qwen Colab sebelum hasil diterima

[Notebook 06](../../notebooks/06_qwen_colab.ipynb) menyiapkan inferensi
qwen3.5:4b melalui Ollama di VM Colab T4, hanya pada 150 ulasan uji manual
yang sama. Prompt v1 dan agregasi sama dengan Gemini; batch dua ulasan,
temperature 0, seed 42, thinking diminta nonaktif, konteks 8.192 token.
Ini satu run inferensi tanpa pelatihan. Versi Ollama, digest model, hash
input/kode/prompt, respons mentah, serta penggunaan VRAM dicatat.

Checkpoint disimpan setiap batch dan ZIP kemajuan ditawarkan setiap 30
ulasan. ZIP dapat dipulihkan pada runtime baru jika konfigurasi identik.
Evaluasi akhir membandingkan 14 run (delapan jenis model jika Qwen selesai).
Sebanyak 47 tes kode lulus; notebook diuji dengan fixture sintetis dan API
tiruan sampai ekspor ZIP, termasuk kegagalan/resume/pemulihan ZIP. Pemasangan
Ollama, unduhan model, dan inferensi GPU aktual belum dieksekusi dalam uji
lokal. Belum ada skor Qwen aktual; laporan tetap memuat tujuh jenis model.

## Hasil Qwen diterima dan delapan model lengkap (17 November 2026)

Qwen3.5:4b selesai sebagai satu run inferensi langsung pada Colab T4 melalui
Ollama 0.40.16: 150 ulasan, 75 batch dua ulasan, schema ids-count-v2.
F1 pasangan **0,741379**, presisi **0,693548**, recall **0,796296**,
F1 deteksi micro **0,784483**, macro-F1 sentimen **0,663589**. Ini run baru
penuh dari sumber 30fdae6, tanpa pencampuran checkpoint parsial sebelumnya.

Hash lima input/kode cocok; 75 respons mentah diparsing ulang, agregasi dan
CSV prediksi cocok. Semua 14 metrik dihitung ulang dan identik dengan paket.
Audit kutipan mencatat 38 masalah pada 28 ulasan (17 frasa aspek, 21 bukti).
Tidak ada perubahan label setelah melihat skor. [Audit lengkap](../../results/qwen/README.md).
Laporan Week 12/13 serta confusion matrix delapan model telah diperbarui.
Seluruh model kini memiliki hasil. Pada tanggal itu 375 label latih/validasi
belum diverifikasi; hal itu diselesaikan pada 8 Desember 2026 (bagian akhir).
Sisa rencana 150 ulasan uji dan anotator kedua tidak dikerjakan (lihat
keputusan satu anotator).

## Verifikasi 500 ulasan lengkap (8 Desember 2026)

Keempat anggota memverifikasi 125 ulasan latih/validasi masing-masing, sehingga
seluruh 500 label di `data/annotations/verified.csv` kini diperiksa manusia
(sebelumnya 125). Sel dikoreksi 2,4%, ulasan diterima utuh 83,8%, 52,8 detik
per ulasan (tiga pemeriksa; Jap tidak mencatat waktu). Rincian per pemeriksa,
hasil B1 yang dilatih ulang, dan langkah yang tersisa ada di
[results/verifikasi_500](../../results/verifikasi_500/README.md).

- B1-LR/SVM/NB dilatih ulang di laptop: F1 pasangan uji 0,697; 0,706; 0,627
  (sebelumnya 0,727; 0,705; 0,621). Penurunan B1-LR tercatat apa adanya.
- B4, B2, dan B2-L dilatih ulang di Colab T4 (commit `ce26de6`): F1 pasangan
  uji B4 0,433 ± 0,042, B2 0,790 ± 0,012 (tiga seed), B2-L 0,782 ± 0,023
  (tiga seed: 0,809; 0,768; 0,770). Gemini
  (0,842) tetap tertinggi. Hasil lama tetap di `colab_v1`; hasil baru di
  `colab_v2`.
- Label uji tetap satu anotator (150 ulasan, Jap). 150 ulasan `gold_test`
  lain tidak berlabel manusia dan tidak dipakai. Anotator kedua tidak
  dikerjakan, sehingga kappa antar-anotator tidak ada; yang tersedia adalah
  kesepakatan manual vs Gemini dan tingkat koreksi verifikasi.
- Ketiga seed B2-L berasal dari dua sesi Colab (seed 42 sesi pertama; seed 43
  dan 44 sesi kedua) dengan commit dan hash masukan yang sama. Seed 42 lebih
  tinggi (0,809) daripada seed 43 dan 44 (0,768; 0,770).
- Dokumen metode, alur anotasi, pipeline, README, dan README hasil lama
  disesuaikan pada 8 Desember 2026. Laporan Week 12/13 (DOCX/PDF) tidak
  diubah karena merupakan dokumen yang sudah disusun; angka barunya ada di
  README repository dan [results/verifikasi_500](../../results/verifikasi_500/README.md).

### Tahap berikutnya (diperbarui 8 Desember 2026)

- Artikel bahasa Indonesia (week 15) dari hasil aktual.
- Slide tidak dikerjakan sesuai arahan dosen.
- Penyelesaian PR Dependabot dan pembersihan cabang lama.
