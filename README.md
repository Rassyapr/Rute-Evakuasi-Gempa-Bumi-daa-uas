# Rute Evakuasi Gempa Bumi pada Apartemen 10 Lantai dengan 4 Jalur Evakuasi

# Overview
Proyek Rute Evakuasi Gempa Bumi Apartemen 10 Lantai adalah studi kasus dan implementasi pada mata kuliah Desain dan Analisis Algoritma untuk memodelkan serta mengoptimalkan evakuasi darurat akibat gempa bumi pada gedung apartemen 10 lantai dengan 4 jalur evakuasi (Jalur A, B, C, D). Ruang lingkup implementasi mencakup analisis kasus dan pemodelan graf gedung, penyaringan keterjangkauan lantai menggunakan BFS, pencarian rute tercepat berbasis bobot waktu dengan Dijkstra, alokasi kapasitas dan identifikasi bottleneck menggunakan Edmonds-Karp (Max-Flow), analisis kompleksitas waktu dan ruang, pengujian skenario normal maupun darurat (jalur terblokir), serta dokumentasi teknis, materi presentasi, dan publikasi ilmiah.

# Project Status
Seluruh komponen perancangan, implementasi kode sumber Python, pengujian skenario, dokumentasi teknis, materi presentasi, hingga publikasi ilmiah disusun secara terstruktur:
- Dokumentasi (docs/)                : Memuat dokumen analisis kasus dan matriks masalah (D01–D03), trace algoritma dan analisis kompleksitas (D06–D07), rencana dan bukti pengujian (D08), panduan reproduksi (D09), serta draf artikel ilmiah JITUS UPJ dan ringkasan publikasi (D11–D13).
- Kode Sumber (src/)                 : Memuat implementasi utama algoritma BFS, Dijkstra, dan Edmonds-Karp dalam bahasa Python (evakuasi_gempa.py) beserta simulasi dataset gedung 10 lantai (240 penghuni).
- Pengujian & Evaluasi (tests/)      : Memuat skenario pengujian fungsional untuk kondisi normal (S1), 1 jalur terblokir (S2), seluruh jalur terblokir (S3), serta catatan perbaikan bug.
- Presentasi & Aset Visual (assets/) : Memuat diagram alur algoritma, model graf gedung, bukti hasil eksekusi pengujian, dan slide presentasi untuk live demo serta viva (D10).

# Environment & Dependencies
Bahasa Pemrograman: Python 3.x
- Standard Library     : collections.deque (untuk antrean BFS dan BFS residual) dan heapq (untuk min-priority queue pada algoritma Dijkstra).
- IDE / Editor         : Visual Studio Code, PyCharm, atau terminal/command prompt yang mendukung eksekusi skrip Python.
- Asumsi Sistem & Data : Model graf terdiri dari sekitar 55 simpul dan 100 sisi (10 lantai, 24 penghuni/lantai, total 240 orang, kapasitas 60 orang/menit per jalur, kecepatan horizontal 1,2 m/s, dan kecepatan turun tangga 0,7 m/s dengan panjang lintasan 6 m antar lantai).
  Catatan Model        : Seluruh data gedung dan simulasi bersifat statis dan sintetis. Perilaku panik, interaksi antarindividu, orang berkebutuhan khusus, serta perubahan blokir secara dinamis saat evakuasi berlangsung tidak disimulasikan.

Repository Structure
Rute-Evakuasi-Gempa-Bumi-daa-uas/

├── .gitignore

├── README.md

├── assets/

│   ├── diagrams/

│   │   ├── flowchart_solusi.png

│   │   └── model_graf_gedung.png

│   ├── evidence/

│   │   ├── Screenshot 2026-12-20 195828.png

│   │   ├── Screenshot 2026-12-20 195841.png

│   │   ├── Screenshot 2026-12-20 195854.png

│   │   ├── Screenshot 2026-12-20 195905.png

│   │   ├── Screenshot 2026-12-20 195919.png

│   │   └── Screenshot 2026-12-20 195933.png

├── docs/

│   ├── Rute Evakuasi Gempa Bumi pada Apartemen 10 Lantai dengan 4 Jalur Evakuas

└── src/

    └── Untitled-1.py

# How to Run
1. Pastikan lingkungan Python 3.x telah terpasang pada sistem operasi Anda
2. Unduh atau clone repositori ini, lalu arahkan terminal ke direktori berkas kode sumber utama Untitled-1.py
3. Jalankan perintah berikut melalui terminal:python src/Untitled-1.py
4. Program akan mencetak status keterjangkauan simpul dari BFS, hasil waktu tempuh minimum Dijkstra, serta estimasi alokasi beban dan bottleneck dari Edmonds-Karp.

# Algorithm Summary & Test Results
Algoritma            : BFS

Fungsi dalam Solusi  : Memeriksa keterjangkauan tiap lantai ke titik kumpul (T) setelah sisi terblokir dibuang

Kompleksitas Waktu   : O(V + E)

Kompleksitas Ruang   : O(V)


Algoritma            : Dijkstra

Fungsi dalam Solusi  : Menghitung waktu tempuh minimum dari tiap lantai ke pintu keluar berdasarkan bobot waktu

Kompleksitas Waktu   : O((V + E)log V)

Kompleksitas Ruang   : O(V + E)


Algoritma            : Edmonds-Karp

Fungsi dalam Solusi  : Mengalokasikan penghuni ke 4 jalur sesuai kapasitas dan mendeteksi jalur bottleneck

Kompleksitas Waktu   : O(V . E^2)

Kompleksitas Ruang   : O(V^2)


Test ID          : TC-01

Skenario Uji     : Skenario Normal (10 lantai, 4 jalur aktif, 240 orang)

Expected Result  : Evakuasi sukses < 600 detik

Actual Result    : Waktu: ~200 detik

Status           : PASSED


Test ID          : TC-02

Skenario Uji     : 1 Jalur Terblokir (Jalur B terblokir di bawah lantai 5)

Expected Result  : Alokasi beralih ke Jalur A, C, D

Actual Result    : Berhasil dialihkan (~225 detik)

Status           : PASSED


Test ID          : TC-03

Skenario Uji     : Seluruh Jalur Terblokir (Kapasitas A, B, C, D = 0)

Expected Result  : Deteksi lantai terjebak

Actual Result    : Lantai terisolasi tercatat

Status           : PASSED

# Contributors & Course Information
Mata Kuliah  : Desain dan Analisis Algoritma
Prodi        : Informatika, Universitas Pembangunan Jaya

Nama                   : Rassya Pratama Ramadhan

NIM                    : 2025071021

Pembagian Tugas Utama  : Analisis kasus & desain solusi (D01–D03), implementasi kode Python & dataset (D04–D05), trace & analisis kompleksitas (D06–D07), pengujian (D08–D09), slide presentasi (D10), serta penyusunan artikel ilmiah/publikasi (D11–D13). Model graf, Code Program, Evidence, Github.

Nama                   : Fatih Arsa Bayanaka

NIM                    : 2025071024

Pembagian Tugas Utama  : PPT Presentasi, Editing video, Docs membantu sedikit
