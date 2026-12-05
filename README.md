# SIMPLIFY-ED: Penyederhana Materi Ajar

Aplikasi Streamlit untuk mengubah teks/PDF materi yang rumit menjadi penjelasan sederhana
untuk siswa SMA (ringkasan, penjelasan bertahap, analogi sehari-hari, dan istilah penting).
Tugas Pertemuan 11 - Tema C. Model: LLM pretrained via Groq API.

## Menjalankan secara lokal
```bash
pip install -r requirements.txt
cp .env.example .env        # lalu isi GROQ_API_KEY
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud
1. Push repo ini ke GitHub (file `.env` dan `secrets.toml` sudah di-ignore).
2. Buka share.streamlit.io, pilih repo, branch `main`, file utama `app.py`.
3. Di Advanced settings > Secrets isi: `GROQ_API_KEY = "..."`.
4. Klik Deploy dan salin URL aplikasi.

## Keamanan
API key tidak ditulis di kode. Dibaca dari `st.secrets` (cloud) atau `.env` (lokal).
