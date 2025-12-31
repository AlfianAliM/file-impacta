# 🤖 AI Judge Applications Collection

Kumpulan aplikasi berbasis **Streamlit** yang menggunakan **AI (Google Gemini & OpenAI)** untuk berbagai keperluan penilaian dan analisis otomatis.

## 📋 Daftar Isi

- [Deskripsi Proyek](#-deskripsi-proyek)
- [Aplikasi yang Tersedia](#-aplikasi-yang-tersedia)
- [Teknologi yang Digunakan](#-teknologi-yang-digunakan)
- [Instalasi](#-instalasi)
- [Konfigurasi](#-konfigurasi)
- [Cara Menjalankan](#-cara-menjalankan)
- [Panduan Penggunaan](#-panduan-penggunaan)
- [Struktur Proyek](#-struktur-proyek)

---

## 🎯 Deskripsi Proyek

Proyek ini berisi 5 aplikasi Streamlit yang memanfaatkan kemampuan AI untuk melakukan penilaian objektif dan analisis terhadap berbagai jenis input:

1. **Penilaian Dress Code** menggunakan analisis gambar
2. **Penilaian Fashion Show** dengan tema Kemerdekaan
3. **Analisis Produktivitas Karyawan** berdasarkan data CSV

Setiap aplikasi dirancang untuk memberikan penilaian yang objektif, konsisten, dan mendetail berdasarkan kriteria yang telah ditentukan.

---

## 🚀 Aplikasi yang Tersedia

### 1. `app.py` - AI Dress Code Judge
**Deskripsi:** Juri AI untuk menilai dress code peserta berdasarkan tema tertentu.

**Fitur:**
- Upload multiple foto peserta
- Penilaian berdasarkan tema dress code
- Analisis menggunakan Google Gemini Vision AI
- Ranking otomatis dengan penentuan pemenang
- Detail scoring dan komentar per peserta

### 2. `app2.py` - Juri Fashion Show (Versi 1)
**Deskripsi:** Juri AI untuk kompetisi Fashion Show Kemerdekaan Impacta dengan tema "Merajut Karya, Meraih Cita".

**Fitur:**
- Penilaian 5 kriteria (Kreativitas Jarik, Tema Kemerdekaan, Kesesuaian Aturan, Estetika, Interpretasi Slogan)
- Skor total maksimal 50 poin
- Validasi aturan: maksimal 2 jarik, busana sopan dan menutup aurat
- Tampilan papan peringkat
- Ringkasan pemenang

### 3. `app3.py` - Juri Fashion Show (Versi 2)
**Deskripsi:** Versi improved dari app2 dengan UI yang lebih baik.

**Fitur:**
- Semua fitur dari app2
- Tampilan container yang lebih rapi
- Validasi data yang lebih robust
- Komentar juri yang lebih detail

### 4. `app4.py` - Juri Produktivitas Karyawan (Gemini)
**Deskripsi:** Analisis produktivitas karyawan berdasarkan data CSV laporan kerja harian menggunakan Google Gemini.

**Fitur:**
- Upload multiple CSV files (satu file per karyawan)
- Analisis 5 kriteria produktivitas
- Perhitungan Workload Realization (total timebox)
- Preview data CSV
- Ranking karyawan berdasarkan performa
- Detail scoring per kriteria

**Kriteria Penilaian:**
1. Jumlah Jam Kerja
2. Kualitas Hasil
3. Konsistensi & Keteraturan
4. Kerapihan Pencatatan
5. Kelengkapan Data

### 5. `app5.py` - Juri Produktivitas Karyawan (OpenAI)
**Deskripsi:** Sama dengan app4, tetapi menggunakan OpenAI GPT model.

**Fitur:**
- Semua fitur dari app4
- Menggunakan model GPT-5.1
- JSON response mode untuk hasil yang lebih konsisten
- Temperature 0.2 untuk penilaian yang stabil

---

## 🛠 Teknologi yang Digunakan

- **Python 3.x**
- **Streamlit** - Framework web app
- **Google Generative AI (Gemini)** - AI untuk analisis gambar dan teks
- **OpenAI API** - GPT model untuk analisis
- **Pandas** - Data manipulation
- **TOML** - Configuration file format

---

## 📦 Instalasi

### 1. Clone atau Download Proyek

```bash
cd "okr 2"
```

### 2. Buat Virtual Environment (Opsional tapi Direkomendasikan)

```bash
python -m venv env
```

### 3. Aktifkan Virtual Environment

**MacOS/Linux:**
```bash
source env/bin/activate
```

**Windows:**
```bash
env\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

**Isi `requirements.txt`:**
```
streamlit
google-generativeai
toml
openai
```

---

## ⚙️ Konfigurasi

### Buat File `config.toml`

Buat file `config.toml` di root directory dengan struktur berikut:

```toml
[gemini]
api_key = "YOUR_GEMINI_API_KEY_HERE"

[openai]
api_key_openai = "YOUR_OPENAI_API_KEY_HERE"
```

### Cara Mendapatkan API Keys:

#### Google Gemini API Key:
1. Kunjungi [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in dengan akun Google
3. Klik "Create API Key"
4. Copy API key dan paste ke `config.toml`

#### OpenAI API Key:
1. Kunjungi [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign in atau buat akun
3. Klik "Create new secret key"
4. Copy API key dan paste ke `config.toml`

> ⚠️ **PENTING:** Jangan commit file `config.toml` ke Git! File ini sudah ada di `.gitignore`.

---

## 🏃 Cara Menjalankan

### Menjalankan Aplikasi Tertentu

```bash
# AI Dress Code Judge
streamlit run app.py

# Juri Fashion Show (Versi 1)
streamlit run app2.py

# Juri Fashion Show (Versi 2)
streamlit run app3.py

# Juri Produktivitas Karyawan (Gemini)
streamlit run app4.py

# Juri Produktivitas Karyawan (OpenAI)
streamlit run app5.py
```

Aplikasi akan otomatis terbuka di browser pada `http://localhost:8501`

---

## 📖 Panduan Penggunaan

### Untuk Aplikasi Penilaian Dress Code/Fashion Show (`app.py`, `app2.py`, `app3.py`)

1. **Upload Foto:**
   - Klik tombol "Unggah Foto"
   - Pilih satu atau lebih foto peserta (format: JPG, JPEG, PNG, WEBP)

2. **Mulai Penilaian:**
   - Klik tombol "Nilai!" atau "Nilai Sekarang!"
   - Tunggu AI menganalisis (biasanya 10-30 detik tergantung jumlah foto)

3. **Lihat Hasil:**
   - Papan peringkat dengan ranking peserta
   - Detail skor per kriteria
   - Komentar juri untuk setiap peserta
   - Ringkasan pemenang

### Untuk Aplikasi Produktivitas Karyawan (`app4.py`, `app5.py`)

1. **Persiapan Data CSV:**
   - Siapkan file CSV laporan kerja harian
   - Setiap file mewakili satu karyawan
   - Format minimal: kolom `Nama`, `Aktivitas`, `Timebox`

2. **Upload File CSV:**
   - Klik "Unggah File CSV"
   - Pilih semua file CSV yang ingin dianalisis

3. **Preview Data (Opsional):**
   - Klik expander "Lihat Preview Data" untuk melihat preview file pertama

4. **Mulai Analisis:**
   - Klik tombol "Analisis Produktivitas"
   - Tunggu AI menganalisis

5. **Lihat Hasil:**
   - Workload Realization: Total timebox per karyawan
   - Ranking produktivitas
   - Detail skor per kriteria
   - Komentar juri untuk setiap karyawan
   - Ringkasan performa terbaik

---

## 📁 Struktur Proyek

```
okr 2/
│
├── app.py                 # AI Dress Code Judge
├── app2.py                # Juri Fashion Show (v1)
├── app3.py                # Juri Fashion Show (v2)
├── app4.py                # Juri Produktivitas (Gemini)
├── app5.py                # Juri Produktivitas (OpenAI)
│
├── config.toml            # File konfigurasi API keys (JANGAN di-commit!)
├── requirements.txt       # Python dependencies
├── .gitignore            # Git ignore file
│
├── env/                   # Virtual environment (JANGAN di-commit!)
└── README.md             # Dokumentasi proyek ini
```

---

## 🔒 Keamanan

- **API Keys:** Jangan pernah commit `config.toml` atau hardcode API keys di code
- **Environment Variables:** Alternatifnya, gunakan environment variables untuk production
- **Git Ignore:** Pastikan `.gitignore` mencakup `config.toml` dan `env/`

---

## 🐛 Troubleshooting

### Error: "config.toml tidak ditemukan"
**Solusi:** Pastikan file `config.toml` ada di directory yang sama dengan aplikasi yang dijalankan.

### Error: "Gagal inisialisasi Gemini/OpenAI API"
**Solusi:** 
- Periksa API key sudah benar
- Pastikan format `config.toml` sesuai
- Cek koneksi internet
- Verifikasi API key masih aktif di dashboard

### Error: JSON parsing failed
**Solusi:** 
- Coba jalankan ulang aplikasi
- Pastikan input data (foto/CSV) valid
- Jika masih error, periksa response AI di error message

### Aplikasi loading terlalu lama
**Solusi:**
- Kurangi jumlah file yang di-upload
- Pastikan file tidak terlalu besar
- Cek koneksi internet
- Beberapa model AI memang memerlukan waktu lebih lama

---

## 📝 Catatan Penting

1. **Quota API:** Perhatikan quota dan billing API Gemini/OpenAI Anda
2. **Model Availability:** 
   - Gemini menggunakan model `gemini-2.5-flash`
   - OpenAI menggunakan model `gpt-5.1`
   - Pastikan model tersedia untuk API key Anda
3. **File Size Limits:** Ada batasan ukuran file yang bisa di-upload ke AI
4. **Response Time:** Waktu response bervariasi tergantung kompleksitas input

---

## 🤝 Kontribusi

Jika ingin berkontribusi atau melaporkan bug:
1. Fork repository
2. Buat branch baru untuk fitur/perbaikan
3. Commit changes
4. Push ke branch
5. Buat Pull Request

---

## 📄 Lisensi

Proyek ini dibuat untuk kebutuhan internal. Silakan hubungi maintainer untuk informasi lisensi.

---

## 👨‍💻 Maintainer

Untuk pertanyaan atau dukungan, silakan hubungi tim developer.

---

**Last Updated:** 31 Desember 2025

---

## 🎨 Tips Penggunaan

### Untuk Hasil Penilaian Terbaik:

1. **Foto yang Bagus:**
   - Gunakan foto dengan resolusi tinggi
   - Pencahayaan yang baik
   - Background yang tidak terlalu ramai
   - Fokus jelas pada subjek

2. **Data CSV yang Bersih:**
   - Pastikan format konsisten
   - Isi semua kolom yang diperlukan
   - Gunakan naming convention yang jelas
   - Hindari karakter special yang aneh

3. **Batching yang Efisien:**
   - Upload 3-10 item per batch untuk hasil optimal
   - Terlalu banyak file sekaligus bisa memperlambat

---

Selamat menggunakan! 🚀
