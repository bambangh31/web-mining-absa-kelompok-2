# Analisis Sentimen Berbasis Aspek pada Ulasan SATUSEHAT Mobile: Perbandingan Delapan Model dengan Label LLM yang Diverifikasi Manusia

Kelompok 2, Mata Kuliah Web Mining

- Bambang Herlambang (5803024019)
- Efraim Melvyn Rafelino Lahai (5803024009)
- Jap Robertus Kurniawan Setiabudi (5803024004)
- Robertus Geraldyn Alexandro Gabeler (5803024025)

## Abstrak

Ulasan pengguna aplikasi SATUSEHAT Mobile di Google Play umumnya dianalisis
pada tingkat dokumen, sehingga tidak terlihat aspek aplikasi mana yang
dikeluhkan. Penelitian ini membangun analisis sentimen berbasis aspek (ABSA)
dengan delapan kategori aspek dan empat label (`tidak_disebut`, `positif`,
`negatif`, `netral`) pada 39.995 ulasan berbahasa Indonesia. Label latih dan
validasi (500 ulasan) dibuat oleh Gemini (`gemini-3.5-flash-lite`) lalu
diverifikasi manusia dengan lembar dua langkah; label uji (150 ulasan) dibuat
satu anotator tanpa melihat label LLM. Delapan model dibandingkan pada 150
ulasan uji yang sama: tiga model TF-IDF (regresi logistik, SVM linear, Naive
Bayes), BiLSTM dengan fastText, IndoBERT-p1 base dan large, serta dua LLM yang
dipakai langsung (Gemini dan `qwen3.5:4b`). Gemini memperoleh F1 pasangan
tertinggi (0,842), diikuti IndoBERT base (0,790 ± 0,012), IndoBERT large
(0,782 ± 0,023), Qwen (0,741), SVM (0,706), regresi logistik (0,697), Naive
Bayes (0,627), dan BiLSTM (0,433 ± 0,042). Selisih Gemini dengan IndoBERT
tidak konsisten secara statistik pada 150 ulasan uji. Pemeriksa mengoreksi
2,4% sel label LLM; koreksi terbanyak pada aspek pembaruan aplikasi (8,0%).
Model terlatih gagal pada aspek yang jarang muncul, dan hampir seluruh
sentimen pada set uji negatif (90,7%), sehingga hasil sentimen per aspek
harus dibaca hati-hati. Keluhan yang paling sering muncul pada ulasan
berlabel manusia adalah performa, pembaruan aplikasi, dan akun login.

**Kata kunci:** analisis sentimen berbasis aspek, SATUSEHAT Mobile, IndoBERT,
LLM sebagai pelabel, verifikasi manusia, ulasan Google Play

## 1. Pendahuluan

SATUSEHAT Mobile adalah aplikasi Kementerian Kesehatan Republik Indonesia yang
menggantikan PeduliLindungi sejak 1 Maret 2023. Pada 3 November 2026 halaman
Google Play aplikasi ini mencatat 1.117.764 rating, 444.063 ulasan, dan skor
rata-rata 3,38. Ulasan pengguna memuat keluhan yang spesifik, misalnya gagal
login, data vaksin tidak muncul, atau aplikasi menutup sendiri setelah
pembaruan. Studi sentimen SATUSEHAT Mobile yang kami temukan umumnya bekerja pada tingkat dokumen (positif, negatif, netral), yang tidak menunjukkan aspek mana yang menjadi sumber keluhan.

Analisis sentimen berbasis aspek (ABSA) memisahkan sentimen per aspek dalam
satu ulasan. Dua masalah praktis menyulitkan penerapannya pada ulasan
Indonesia: label aspek manual mahal dibuat, dan model yang dilatih dengan
data sedikit belum tentu mengungguli model bahasa besar yang dipakai langsung.
Penelitian ini menjawab tiga pertanyaan:

1. **RQ1.** Seberapa sesuai label LLM dengan label manual pada set uji, dan
   berapa persen label LLM dikoreksi saat diverifikasi manusia?
2. **RQ2.** Bila dilatih pada data terverifikasi yang sama, model mana yang
   terbaik secara keseluruhan dan per aspek: TF-IDF (LR, SVM, NB), BiLSTM,
   IndoBERT base dan large, atau LLM yang dipakai langsung?
3. **RQ3.** Aspek mana yang paling sering dikeluhkan, dan bagaimana
   proporsinya berubah antarversi aplikasi?

Kontribusi penelitian ini adalah (a) label ABSA delapan aspek untuk ulasan
SATUSEHAT Mobile dengan set uji yang dilabeli tanpa label LLM, (b)
pengukuran tingkat koreksi manusia atas label LLM, dan (c) perbandingan
delapan model pada data latih dan data uji yang sama, lengkap dengan
batasan-batasannya.

## 2. Tinjauan Pustaka

**Pelabelan dengan bantuan LLM.** Schroeder dkk. (2025) menemukan bahwa saran
LLM pada tugas anotasi subjektif tidak mempercepat kerja tetapi menaikkan
keyakinan anotator; anotator banyak mengikuti saran, sebaran label bergeser,
dan skor model tampak lebih tinggi bila label berbantuan LLM dipakai untuk
evaluasi. Temuan ini mendasari keputusan kami untuk melabeli set uji tanpa
label LLM. Hellwig dkk. (2026) melatih model ringan dengan label hasil LLM
untuk prediksi tuple sentimen aspek dan memperoleh F1 49,85 pada ASQP Rest16,
mendekati prompting Gemma-3-27B (51,10) dengan biaya komputasi jauh lebih
rendah; bahasa yang diuji tidak mencakup bahasa Indonesia. Hellwig dkk.
(2025) melaporkan bahwa LLM few-shot mendekati model yang di-*fine-tune* pada
TASD (68,93 vs 72,76 F1) tetapi masih jauh pada ASQP (51,54 vs 60,39).

**ABSA ulasan aplikasi Indonesia.** Pangestu dkk. (2025) menganalisis 55.688
ulasan Mobile JKN dengan aspek dari LDA dan pelabelan dibantu Gemini 2.0
Flash; IndoBERT terbaik dengan akurasi sentimen 96% dan aspek 91%. Menurut
abstraknya, tidak ada verifikasi manusia atau set uji manual. Alfiana dkk.
(2026) membandingkan SVM dan XGBoost dengan TF-IDF, BiLSTM dengan embedding
IndoBERT, mBERT, XLM-R, dan IndoBERT pada ulasan Access by KAI; IndoBERT
terbaik dengan F1 aspek 0,785, F1 sentimen 0,752, dan F1 gabungan
aspek-sentimen 0,549. Angka gabungan itu menjadi gambaran skor yang realistis
untuk tugas multi-aspek.

**Perbandingan algoritma.** Pada benchmark IndoNLU (Wilie dkk., 2020), tugas
multi-aspek CASA (ulasan mobil, 810 data latih) dan HoASA (ulasan hotel)
memberi F1 IndoBERT base 93,23 dan 92,07, serta IndoBERT large 95,69 dan 93,75;
model tanpa pretraining bahasa tertinggal jauh. Sebaliknya, Zahra dkk. (2026)
menemukan SVM linear (macro-F1 0,5510) mengungguli IndoBERT (0,5088) pada
ulasan produk Tokopedia ketika IndoBERT hanya dilatih pada sebagian data.
Karena itu SVM dan model klasik lain tetap perlu menjadi pembanding.

**Celah.** Dari penelusuran kami (6 November 2026, tidak sistematis) belum
kami temukan penelitian yang sekaligus (1) memakai label ABSA bahasa
Indonesia dari LLM yang diverifikasi manusia dengan tingkat koreksi terukur
dan set uji tanpa label LLM, (2) memakai ulasan SATUSEHAT Mobile dengan label
aspek manusia, dan (3) melacak keluhan per aspek antarversi aplikasi.
Penelusuran ini tidak menjamin ketiadaan penelitian semacam itu.

## 3. Metode

### 3.1 Data

Ulasan diambil dengan `google-play-scraper` 1.2.7 (bahasa dan negara `id`)
pada 4 November 2026 untuk semua ulasan sejak 1 Maret 2023, menghasilkan
39.995 ulasan (rentang 1 Maret 2023 sampai 3 November 2026). Median panjang
ulasan 9 kata. Bintang 1, 2, 3, 4, dan 5 masing-masing 25.998, 2.845, 1.820,
1.344, dan 7.988 ulasan. Maret 2023, bulan pergantian nama aplikasi,
menyumbang 16.392 ulasan (41%), dengan 63,7% berbintang 1.

Preprocessing memakai 13 aturan: buang ulasan kosong, ulasan kurang dari tiga
kata, dan duplikat persis; samarkan NIK, telepon, email, dan URL; huruf kecil,
ubah emoji menjadi teks, dan rapikan huruf berulang untuk model; tanpa
stopword removal dan tanpa stemming karena negasi dan imbuhan membawa makna;
serta normalisasi slang (Salsabila dkk., 2018) hanya untuk model TF-IDF. Hasilnya
32.035 ulasan *pool* setelah penghapusan duplikat.

Dengan seed 42 dan stratifikasi rating, *pool* dibagi menjadi 50 ulasan
kalibrasi, 400 latih, 100 validasi, 300 uji, dan sisanya tanpa label. Hanya
150 dari 300 ulasan uji yang dilabeli manusia dan dipakai pada evaluasi
(lihat Bagian 3.3).

### 3.2 Skema aspek

Tugasnya adalah *aspect category sentiment analysis* multi-aspek: setiap
ulasan mendapat satu label untuk masing-masing dari delapan aspek: `akun_login`,
`registrasi_data`, `fitur_kesehatan`, `performa`, `kemudahan_penggunaan`,
`pembaruan_aplikasi`, `layanan_pelanggan`, dan `umum`. Label bernilai
`tidak_disebut`, `positif`, `negatif`, atau `netral`. Aspek `pembaruan_aplikasi`
dan `layanan_pelanggan` ditambahkan setelah pelabelan manual 354 ulasan
percobaan menemukan 121 penyebutan tentang pembaruan atau peralihan dari
PeduliLindungi dan 24 tentang layanan pelanggan, yang tidak tertampung enam
kategori awal. Aspek `umum` tidak boleh bersama aspek khusus. Anotasi rinci
dicatat per penyebutan (kata aspek, kategori, sentimen, bukti), lalu
digabung menjadi satu label per aspek per ulasan: netral bila semua
penyebutan netral, selain itu mayoritas positif atau negatif, dan seri
dihitung negatif.

### 3.3 Pelabelan

**Pra-label LLM.** Gemini (`gemini-3.5-flash-lite`, suhu 0, prompt v1 dengan
panduan delapan aspek dan 12 contoh few-shot buatan tim, bukan ulasan dataset)
melabeli 800 ulasan: 400 latih, 100 validasi, dan 300 uji. Model ini dipilih
karena kuota gratis tersedia; kuota hanya 20 permintaan per hari per model
sehingga pelabelan dilakukan bertahap. Label LLM untuk ulasan uji hanya dipakai
sebagai prediksi pembanding (B3-Gemini).

**Verifikasi manusia.** Seluruh 500 ulasan latih dan validasi diverifikasi
oleh empat anggota, masing-masing 125 ulasan. Lembar verifikasi memakai dua
langkah: pemeriksa menandai `setuju` atau `salah` untuk tiap aspek, dan
label pengganti diisi hanya bila `salah`. Rancangan dua langkah ini
mengikuti temuan bahwa pemeriksa lebih jarang mengoreksi bila setiap koreksi
wajib langsung disertai pengganti. Setiap ulasan diperiksa satu orang,
sehingga konsistensi antar-pemeriksa tidak dapat diukur.

**Set uji.** Satu anotator (Jap) melabeli 150 ulasan `gold_test` tanpa
melihat label LLM. Rancangan awal adalah 300 ulasan dilabeli dua orang dengan
adjudikasi pihak ketiga; kelompok memutuskan pada 11 November 2026 untuk
memakai satu anotator, sehingga tidak ada kappa antar-anotator. Distribusi
label uji: dari 216 penyebutan aspek pada 150 ulasan (rata-rata 1,44 aspek
per ulasan), 196 negatif (90,7%), 15 positif, dan 5 netral. Dua ulasan tidak
memuat aspek apa pun.

### 3.4 Model

Semua model terlatih memakai 400 ulasan latih yang sama, set validasi yang
sama untuk memilih konfigurasi, dan menerapkan aturan `umum` yang sama pada
keluarannya.

| Kode | Model | Catatan |
|---|---|---|
| B1-LR, B1-SVM, B1-NB | TF-IDF kata 1-2 gram (`sublinear_tf`) + regresi logistik, SVM linear, Naive Bayes multinomial; satu pengklasifikasi per aspek | Bobot kelas seimbang untuk LR dan SVM; `C` atau `alpha` dipilih pada validasi; satu run (seed 42) |
| B4 | BiLSTM 1 lapis (128 unit per arah) + fastText `cc.id.300` (Grave dkk., 2018) dibekukan; delapan kepala keluaran | Adam 1e-3, batch 32, maksimal 30 epoch, patience 3; cakupan fastText 94,1% kata latih; seed 42-44 |
| B2 | IndoBERT-p1 base (Wilie dkk., 2020), klasifikasi sentence-pair (ulasan, deskripsi aspek) | Panjang 160 token, lr 2e-5, batch 16, maksimal 10 epoch, patience 2; seed 42-44 |
| B2-L | IndoBERT-p1 large, cara sama | lr 1e-5, micro-batch 4 dengan akumulasi 4 (batch efektif 16); seed 42-44 |
| B3-Gemini | Gemini langsung, prompt v1 | Tanpa pelatihan |
| B3-Qwen | `qwen3.5:4b` lewat Ollama, prompt v1 | Tanpa pelatihan; satu run |

IndoBERT dilatih di Google Colab (GPU Tesla T4); model klasik dilatih di laptop.

### 3.5 Evaluasi

Metrik utama adalah **F1 pasangan**: micro-F1 atas tuple (ulasan, aspek,
sentimen) yang labelnya bukan `tidak_disebut`; prediksi benar bila aspek dan
sentimennya sama. Metrik pendukung adalah F1 deteksi aspek (micro dan macro),
presisi, recall, dan macro-F1 sentimen per aspek. Untuk model dengan tiga seed,
kami melaporkan rata-rata dan simpangan baku sampel. Perbedaan model diuji
dengan *paired bootstrap* (1.000 sampel ulang atas 150 ulasan uji, seed 42)
pada selisih F1 pasangan antara model teratas dan tiap model lain; selisih
dianggap nyata bila interval 95% tidak memuat nol. Uji dilakukan per run
(per seed), bukan atas rata-rata tiga seed.

### 3.6 Analisis keluhan per aspek dan per versi

Proporsi ulasan dengan aspek negatif dihitung dari label manusia (150 uji
ditambah 500 latih/validasi terverifikasi, 650 ulasan) dan dari prediksi
B1-LR pada 32.843 ulasan bersih (termasuk duplikat, agar tiap versi cukup
besar). Per versi, hanya versi dengan paling sedikit 50 ulasan yang dipakai
(66 versi; 6.889 ulasan tanpa versi dikeluarkan), dengan interval Wilson 95%.
Aspek yang F1 pasangan ujinya di bawah 0,6 pada B1-LR ditandai tidak andal
dan tidak digambar. Model ini dipakai karena kuota gratis Gemini tidak cukup
untuk puluhan ribu ulasan.

## 4. Hasil dan Pembahasan

### 4.1 Kualitas label LLM dan koreksi manusia (RQ1)

Pada 150 ulasan uji, label Gemini sama dengan label manual pada 94,6% sel
(1.200 keputusan), dengan 67,3% ulasan sama persis pada kedelapan aspek dan
kappa rata-rata 0,777 (Tabel 1). Kappa terendah pada `kemudahan_penggunaan`
(0,491) dan `umum` (0,740), aspek dengan sedikit contoh, dan tertinggi pada
`akun_login` (0,893).

**Tabel 1.** Kesepakatan Gemini dengan label manual pada 150 ulasan uji (kappa
per aspek, empat label).

| Aspek | Kappa |
|---|---|
| Akun login | 0,893 |
| Pembaruan aplikasi | 0,875 |
| Performa | 0,844 |
| Fitur kesehatan | 0,800 |
| Layanan pelanggan | 0,795 |
| Registrasi data | 0,777 |
| Umum | 0,740 |
| Kemudahan penggunaan | 0,491 |

Pada verifikasi 500 ulasan latih dan validasi, pemeriksa mengoreksi 96 dari
4.000 sel (2,4%) dan menerima 419 ulasan (83,8%) tanpa perubahan. Waktu
rata-rata 52,8 detik per ulasan (tiga dari empat pemeriksa; satu pemeriksa
tidak mencatat waktu). Tingkat koreksi per pemeriksa berkisar 1,7% sampai
3,2%. Aspek yang paling sering dikoreksi adalah `pembaruan_aplikasi` (8,0%
sel), disusul `performa` (3,0%) dan `akun_login` (2,6%); aspek lain di bawah
2,5%. Koreksi terbanyak pada aspek pembaruan adalah `netral` menjadi `negatif`
(13 sel) dan `positif` menjadi `negatif` (11 sel), umumnya ulasan yang
membandingkan aplikasi baru dengan PeduliLindungi. Satu pemeriksa menerapkan
aturan "perbandingan dengan aplikasi lama" lebih luas daripada yang lain.
Karena tiap ulasan hanya punya satu pemeriksa, selisih seperti itu tidak dapat
dipisahkan dari perbedaan ulasan yang diperiksa.

Tingkat koreksi yang rendah berarti label yang dipakai untuk melatih model
terutama label Gemini dengan sedikit perbaikan. Karena itu model terlatih
belajar terutama dari keputusan Gemini, dan kesalahan sistematis Gemini yang tidak dikoreksi pemeriksa dapat ikut terbawa.

### 4.2 Perbandingan model (RQ2)

**Tabel 2.** Hasil pada 150 ulasan uji manual. Rata-rata ± simpangan baku
sampel untuk model tiga seed; model lain satu run.

| Model | F1 pasangan | Presisi | Recall | F1 deteksi (micro) | Macro-F1 sentimen |
|---|---|---|---|---|---|
| Gemini | **0,842** | 0,811 | 0,875 | 0,869 | 0,765 |
| IndoBERT base | 0,790 ± 0,012 | 0,786 | 0,797 | 0,824 | 0,414 |
| IndoBERT large | 0,782 ± 0,023 | 0,804 | 0,762 | 0,822 | 0,389 |
| Qwen | 0,741 | 0,694 | 0,796 | 0,784 | 0,664 |
| SVM linear | 0,706 | 0,805 | 0,630 | 0,738 | 0,292 |
| Regresi logistik | 0,697 | 0,767 | 0,639 | 0,727 | 0,305 |
| Naive Bayes | 0,627 | 0,794 | 0,519 | 0,661 | 0,249 |
| BiLSTM | 0,433 ± 0,042 | 0,329 | 0,637 | 0,464 | 0,310 |

Gemini memperoleh F1 pasangan tertinggi. Selisihnya dengan Qwen (0,100,
interval 95% [0,045; 0,149]), model TF-IDF (0,135 sampai 0,214), dan BiLSTM
(0,367 sampai 0,450) nyata menurut bootstrap. Selisihnya dengan IndoBERT lebih
kecil dan tidak konsisten antar seed: untuk IndoBERT base 0,047 [-0,002; 0,098],
0,042 [-0,001; 0,090], dan 0,065 [0,021; 0,113]; untuk IndoBERT large 0,033
[-0,011; 0,081], 0,073 [0,026; 0,125], dan 0,072 [0,028; 0,122]. Dengan hanya
150 ulasan uji, kami tidak dapat membedakan Gemini dari IndoBERT dengan
meyakinkan, tetapi kami juga tidak dapat menyatakan keduanya setara; arah
selisih selalu menguntungkan Gemini.

IndoBERT large tidak lebih baik daripada base (0,782 vs 0,790; simpangan baku
kedua model sebanding dengan selisihnya). Hasil large juga lebih bervariasi:
seed 42 mencapai 0,809 sedangkan seed 43 dan 44 mencapai 0,768 dan 0,770.
Seed 42 dijalankan pada sesi Colab terpisah dari dua seed lain, dengan commit,
hash data, dan perintah pelatihan yang sama.

Pola presisi dan recall berbeda antar kelompok. Model TF-IDF konservatif:
presisi 0,77 sampai 0,81 tetapi recall hanya 0,52 sampai 0,64, karena
aspek yang jarang hampir tidak terdeteksi. Gemini sebaliknya cenderung
menambah aspek (recall 0,875, presisi 0,811). BiLSTM menebak terlalu banyak
aspek (presisi 0,329) dan hampir tidak pernah memprediksi ulasan dengan benar
pada kedelapan aspek sekaligus (9,1% ulasan persis sama). Hasil BiLSTM
rendah dan bervariasi antar seed (0,392 sampai 0,475); kami melaporkannya
tanpa mengubah parameter berdasarkan skor uji.

### 4.3 Hasil per aspek

**Tabel 3.** F1 pasangan per aspek pada 150 ulasan uji. Jumlah ulasan adalah
ulasan uji yang menyebut aspek tersebut (label manual).

| Aspek | Ulasan | Gemini | IndoBERT base | IndoBERT large | Qwen | SVM | BiLSTM |
|---|---|---|---|---|---|---|---|
| Akun login | 46 | 0,92 | 0,89 ± 0,02 | 0,91 ± 0,02 | 0,83 | 0,83 | 0,55 ± 0,07 |
| Performa | 47 | 0,89 | 0,87 ± 0,02 | 0,86 ± 0,04 | 0,75 | 0,83 | 0,52 ± 0,09 |
| Pembaruan aplikasi | 43 | 0,86 | 0,93 ± 0,01 | 0,91 ± 0,03 | 0,87 | 0,79 | 0,52 ± 0,03 |
| Fitur kesehatan | 27 | 0,81 | 0,66 ± 0,01 | 0,63 ± 0,05 | 0,73 | 0,64 | 0,27 ± 0,04 |
| Registrasi data | 26 | 0,81 | 0,74 ± 0,05 | 0,74 ± 0,02 | 0,74 | 0,64 | 0,37 ± 0,04 |
| Umum | 12 | 0,76 | 0,40 ± 0,15 | 0,11 ± 0,18 | 0,48 | 0,00 | 0,04 ± 0,06 |
| Kemudahan penggunaan | 11 | 0,52 | 0,41 ± 0,06 | 0,38 ± 0,06 | 0,64 | 0,00 | 0,00 ± 0,00 |
| Layanan pelanggan | 4 | 0,80 | 0,00 ± 0,00 | 0,36 ± 0,04 | 0,23 | 0,00 | 0,13 ± 0,04 |

Pada tiga aspek yang paling sering muncul (akun login, performa, pembaruan
aplikasi; masing-masing 43 sampai 47 ulasan), model terbaik mencapai F1
pasangan 0,86 sampai 0,93 dan IndoBERT mendekati atau melampaui Gemini. Pada
`pembaruan_aplikasi`, IndoBERT base (0,93) lebih tinggi daripada Gemini
(0,86). Kami menduga hal ini terkait koreksi manusia yang paling banyak
justru pada aspek ini (8,0% sel), sehingga model terlatih belajar aturan
"perbandingan dengan aplikasi lama" yang tidak diterapkan Gemini; dugaan ini
belum diuji.

Pada aspek yang jarang (`umum` 12 ulasan, `kemudahan_penggunaan` 11,
`layanan_pelanggan` 4), ketiga model TF-IDF memperoleh F1 pasangan 0,00 dan IndoBERT base memperoleh 0,00 pada `layanan_pelanggan`.
Gemini dan Qwen tidak bergantung pada frekuensi di data latih dan
tetap menghasilkan skor yang tidak nol. Perbedaan pada aspek dengan 4 sampai
12 ulasan sangat tidak stabil (misalnya IndoBERT large `umum` 0,11 ± 0,18)
dan tidak boleh digeneralisasi.

Macro-F1 sentimen per aspek tidak kami jadikan dasar kesimpulan. Sentimen
pada set uji hampir seluruhnya negatif: pada `akun_login`, 44 dari 46
penyebutan negatif; pada `performa`, 47 dari 47. Dalam kondisi itu macro-F1
atas empat label dibatasi kelas yang hampir kosong, dan beberapa aspek hanya
memuat satu contoh positif atau netral. Kolom macro-F1 sentimen pada Tabel 2
sebaiknya dibaca sebagai indikasi bahwa model terlatih hampir tidak mengenali
sentimen positif dan netral, bukan sebagai peringkat yang andal.

### 4.4 Pengaruh verifikasi penuh

Pelatihan pertama (17 November 2026) memakai `verified.csv` yang baru 125
dari 500 ulasannya diperiksa manusia (Jap); 375 lainnya label Gemini mentah.
Setelah seluruh 500 ulasan diverifikasi (8 Desember 2026), semua model
terlatih dilatih ulang dengan kode, seed, dan data uji yang sama.

**Tabel 4.** F1 pasangan uji sebelum dan sesudah verifikasi penuh.

| Model | 125 terverifikasi | 500 terverifikasi |
|---|---|---|
| IndoBERT base (3 seed) | 0,775 ± 0,013 | 0,790 ± 0,012 |
| IndoBERT large (3 seed) | 0,765 ± 0,020 | 0,782 ± 0,023 |
| BiLSTM (3 seed) | 0,373 ± 0,016 | 0,433 ± 0,042 |
| Regresi logistik | 0,727 | 0,697 |
| SVM linear | 0,705 | 0,706 |
| Naive Bayes | 0,621 | 0,627 |

Ketiga model neural naik (0,015 sampai 0,060), model TF-IDF hampir tidak
berubah, dan regresi logistik turun 0,030. Penurunan regresi logistik
terjadi bersamaan dengan bergesernya `C` terpilih pada validasi dari 10 ke 1; parameter tidak disetel ulang menurut skor uji, dan kami tidak menguji apakah pergeseran itu penyebabnya. Kenaikan IndoBERT sebanding dengan
variasi antar seed dan tidak diuji signifikansinya. Eksperimen ini tidak
memisahkan pengaruh label yang lebih bersih dari variasi pelatihan, sehingga
kami tidak menyimpulkan bahwa verifikasi penuh meningkatkan model. Yang dapat
dikatakan adalah koreksi 2,4% sel tidak mengubah peringkat model: Gemini
tetap tertinggi dan BiLSTM tetap terendah.

### 4.5 Keluhan per aspek dan per versi (RQ3)

Pada 650 ulasan berlabel manusia, aspek dengan keluhan terbanyak adalah
`performa` (31,8% ulasan; interval 95% 28,4% sampai 35,5%), `pembaruan_aplikasi`
(30,9%; 27,5% sampai 34,6%), dan `akun_login` (28,0%; 24,7% sampai 31,6%),
disusul `fitur_kesehatan` (20,0%) dan `registrasi_data` (16,0%). Ketiga aspek
teratas saling tumpang tindih pada interval kepercayaan, sehingga urutan
di antaranya tidak pasti. Aspek lain di bawah 7%. Sebanyak 44,0% ulasan memuat dua
aspek khusus atau lebih. Dari 87 ulasan bintang 4 atau 5, 28 (32%) hanya
berisi aspek negatif; tidak ada ulasan bintang 1 atau 2 yang hanya berisi
aspek positif. Rating bintang karenanya tidak selalu mewakili sentimen aspek.

Pada prediksi B1-LR untuk 32.843 ulasan, urutannya `pembaruan_aplikasi`
(29,5%), `akun_login` (29,3%), dan `performa` (28,6%), dengan `fitur_kesehatan`
20,2% dan `registrasi_data` 13,9%. Tiga aspek lainnya tidak dianalisis per
versi karena F1 pasangan uji B1-LR pada ketiganya 0,00.

Proporsi keluhan sangat berubah antarversi (Gambar 1). Keluhan `performa` dan
`pembaruan_aplikasi` memuncak pada versi 5.3.2 (ulasan April 2023; 60,0% dan
51,2% dari 1.919 ulasan versi itu), tidak lama setelah pergantian nama
aplikasi yang menghasilkan lonjakan ulasan. Keluhan `akun_login` memuncak pada
versi 5.14.1 (55,8% dari 790 ulasan, sejak Januari 2024) dan tetap
tinggi pada banyak versi 6.x dan 7.x. Keluhan `fitur_kesehatan` memuncak pada
versi 5.5.2 (48,4%). Pada versi 8.x keluhan `performa`, `pembaruan_aplikasi`,
dan `fitur_kesehatan` umumnya lebih rendah daripada puncaknya, sedangkan `akun_login` bervariasi antara sekitar 17% dan 53% tanpa penurunan yang jelas. Rating rata-rata versi 8.9.1 adalah 3,20,
tetapi hanya dari 70 ulasan.

![Proporsi ulasan negatif per aspek per versi aplikasi (prediksi B1-LR, versi dengan minimal 50 ulasan)](../../results/verifikasi_500/figures/keluhan_per_versi.png)

**Gambar 1.** Proporsi ulasan negatif per aspek per versi aplikasi.

Angka per versi bersifat indikatif. Sumbernya prediksi model dengan F1
pasangan uji 0,67 sampai 0,83 pada aspek yang ditampilkan, sedangkan 41% data
berasal dari Maret 2023 dan sebagian besar versi memuat sedikit ulasan.
Kami tidak menyimpulkan bahwa suatu versi menyebabkan keluhan; yang terlihat
hanya korelasi waktu, dan tidak ada analisis sebab-akibat.

## 5. Keterbatasan

1. **Set uji kecil dan satu anotator.** Hanya 150 ulasan uji dengan satu
   pelabel (Jap). Bias pelabel tidak dapat diukur, dan selisih kecil antar
   model tidak dapat dibedakan. Pedoman anotasi dan prompt dibuat oleh tim
   yang sama dengan pemberi label uji, sehingga kedekatan Gemini dengan label
   uji mungkin sebagian mencerminkan pedoman yang sama.
2. **Distribusi sentimen sangat miring.** 90,7% penyebutan pada set uji negatif
   sehingga sentimen positif dan netral hampir tidak dapat dievaluasi.
3. **Aspek jarang.** Tiga aspek hanya punya 4 sampai 12 ulasan uji; skor per
   aspeknya tidak stabil.
4. **Verifikasi tidak independen.** Setiap ulasan latih hanya diperiksa satu
   orang, tingkat koreksi hanya 2,4%, dan label latih berasal dari Gemini.
   Model terlatih karenanya belajar terutama dari keputusan Gemini, dan kesepakatan antar-pemeriksa tidak terukur.
5. **Jumlah run.** Model TF-IDF, Gemini, dan Qwen hanya satu run. Bootstrap
   mengukur variasi pemilihan ulasan uji, bukan variasi pelatihan, dan
   dilakukan per seed, bukan atas rata-rata tiga seed. IndoBERT large berasal
   dari dua sesi Colab.
6. **Analisis per versi.** Memakai B1-LR (bukan model terbaik), hanya lima
   aspek, dan menggabungkan ulasan duplikat; sebagian besar ulasan Maret 2023
   dapat memengaruhi versi awal.
7. **Cakupan data.** Ulasan Google Play dalam bahasa dan negara Indonesia,
   sehingga tidak mewakili seluruh pengguna aplikasi.
8. **Model komersial dapat berubah.** Hasil Gemini bergantung pada versi
   model dan prompt pada saat pelabelan; kami menyimpan respons mentah dan
   ID model untuk penelusuran.

## 6. Kesimpulan

Pada 150 ulasan uji berlabel manual, LLM yang dipakai langsung (Gemini)
memberi F1 pasangan tertinggi (0,842). IndoBERT base dan large yang dilatih
dengan 400 ulasan terverifikasi mencapai 0,790 dan 0,782, dan selisihnya
dengan Gemini tidak konsisten secara statistik tetapi selalu searah.
Model TF-IDF (0,627 sampai 0,706) dan BiLSTM (0,433) lebih rendah. Model
terlatih unggul atau setara pada aspek yang sering muncul, sedangkan pada
aspek yang jarang muncul hanya LLM yang masih memberi skor bermakna.
Verifikasi manusia mengoreksi 2,4% sel label LLM, terbanyak pada
`pembaruan_aplikasi` (8,0%), dan tidak mengubah peringkat model.
Keluhan terbanyak pada ulasan berlabel manusia ada pada performa,
pembaruan aplikasi, dan akun login, dengan proporsi yang berubah jauh
antarversi.

Hasil ini terbatas oleh set uji kecil dengan satu anotator dan sentimen yang
hampir seluruhnya negatif. Pekerjaan lanjutan yang paling berguna adalah
menambah set uji dengan anotator kedua sehingga kappa antar-anotator dapat
dihitung, menambah contoh aspek yang jarang, dan menjalankan pelatihan ulang
dengan lebih banyak seed sebelum menyimpulkan perbedaan antar model terlatih.

## Ketersediaan kode dan data

Kode, label tanpa teks ulasan, prediksi, dan seluruh hasil tersedia di
repositori proyek (`bambangh31/web-mining-absa-kelompok-2`). Pelatihan ulang
dijalankan pada commit `ce26de6`; hasilnya ada di `results/verifikasi_500/`
dan folder `colab_v2` pada `results/bilstm/`, `results/indobert/`, dan
`results/indobert_large/`. Hash masukan dicatat pada berkas `manifest.json`
tiap run. <!-- TODO tim: pernyataan tentang distribusi teks ulasan mentah
menunggu keputusan kelompok (lihat catatan di PR). -->

## Daftar Pustaka

- Alfiana, H. N., Doewes, A., & Widoyono, B. (2026). Aspect-based sentiment analysis of Access by KAI application reviews using IndoBERT for multi-label classification tasks. *JUTIF, 7*(1), 286-306. https://jutif.if.unsoed.ac.id/index.php/jurnal/article/view/5402
- Grave, E., dkk. (2018). Learning word vectors for 157 languages. *LREC 2018*. https://fasttext.cc/docs/en/crawl-vectors.html
- Hellwig, N. C., Fehle, J., Kruschwitz, U., & Wolff, C. (2025). Do we still need human annotators? Prompting large language models for aspect sentiment quad prediction. arXiv. https://arxiv.org/abs/2502.13044
- Hellwig, N. C., Fehle, J., Kruschwitz, U., & Wolff, C. (2026). LLM-as-an-annotator: Training lightweight models with LLM-annotated examples for aspect sentiment tuple prediction. *LREC 2026*, 7955-7972. https://aclanthology.org/2026.lrec-1.632/
- Pangestu, A. S., Christian, E., & Lestari, A. (2025). Aspect-based sentiment analysis pada ulasan pengguna aplikasi Mobile JKN menggunakan model berbasis transformer. *JCOMS, 5*(4). https://e-journal.upr.ac.id/index.php/jcoms/article/view/25348
- Salsabila, N. A., dkk. (2018). Colloquial Indonesian lexicon. https://github.com/nasalsabila/kamus-alay
- Schroeder, H., Roy, D., & Kabbara, J. (2025). Just put a human in the loop? Investigating LLM-assisted annotation for subjective tasks. *Findings of ACL 2025*. https://arxiv.org/abs/2507.15821
- Wilie, B., dkk. (2020). IndoNLU: Benchmark and resources for evaluating Indonesian natural language understanding. *AACL-IJCNLP 2020*. https://arxiv.org/abs/2009.05387
- Zahra, N. Z., dkk. (2026). Benchmarking logistic regression, SVM, naive Bayes, and IndoBERT fine-tuning for sentiment analysis on Indonesian product reviews. arXiv. https://arxiv.org/abs/2605.03439
