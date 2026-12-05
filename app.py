"""SIMPLIFY-ED: Peringkas dan Penyederhana Materi Ajar (Tema C)
Tugas Pertemuan 11 - Informatika
Model: LLM pretrained via Groq API (tanpa melatih model dari nol)
"""
import os

import streamlit as st
from groq import Groq
from pypdf import PdfReader

try:  # untuk menjalankan lokal dengan file .env
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# ----------------------------- Konfigurasi -----------------------------
DEFAULT_MODEL = "llama-3.3-70b-versatile"
MAX_CHARS = 12000  # batas teks agar tidak melewati batas token model
MIN_CHARS = 50

LEVEL_DESKRIPSI = {
    "SMA Kelas X": "siswa kelas X SMA yang baru mengenal topik ini",
    "SMA Kelas XI": "siswa kelas XI SMA dengan pengetahuan dasar",
    "SMA Kelas XII": "siswa kelas XII SMA yang sudah cukup paham dasar-dasarnya",
}

SYSTEM_PROMPT = """Kamu adalah guru yang ahli menyederhanakan materi teknis dan ilmiah.
Tugasmu: ubah teks yang rumit menjadi penjelasan yang mudah dipahami {level}.

Aturan:
1. Gunakan Bahasa Indonesia yang jelas, ramah, dan tidak bertele-tele.
2. Jangan menambahkan fakta yang tidak ada di teks sumber. Jika teks kurang jelas, katakan apa adanya.
3. Jelaskan istilah teknis dengan bahasa sehari-hari.
4. Gunakan analogi yang dekat dengan kehidupan siswa SMA (sekolah, kantin, ponsel, olahraga, dll).

Keluarkan jawaban dengan format Markdown persis seperti berikut:
## Ringkasan Singkat
(2-3 kalimat inti materi)

## Penjelasan Sederhana
(penjelasan bertahap dengan bahasa mudah, maksimal 3 paragraf pendek)

## Analogi Sehari-hari
(1-2 analogi yang relevan)

## Istilah Penting
(daftar istilah kunci beserta arti singkatnya)
"""


# ----------------------------- Fungsi bantu -----------------------------
def get_api_key():
    """Ambil API key dari st.secrets (cloud) atau environment/.env (lokal)."""
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY")


def get_model_name():
    try:
        if "GROQ_MODEL" in st.secrets:
            return st.secrets["GROQ_MODEL"]
    except Exception:
        pass
    return os.getenv("GROQ_MODEL", DEFAULT_MODEL)


def extract_pdf_text(uploaded_file):
    reader = PdfReader(uploaded_file)
    pages = [(page.extract_text() or "") for page in reader.pages]
    return "\n".join(pages).strip()


def simplify(text, level, temperature, api_key, model):
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=model,
        temperature=temperature,
        max_tokens=1200,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT.format(level=LEVEL_DESKRIPSI[level])},
            {"role": "user", "content": f"Materi yang harus disederhanakan:\n\n{text}"},
        ],
    )
    return response.choices[0].message.content


# ----------------------------- Tampilan -----------------------------
st.set_page_config(page_title="SIMPLIFY-ED", page_icon="📘", layout="wide")

st.title("📘 SIMPLIFY-ED: Penyederhana Materi Ajar")
st.caption("Ubah artikel ilmiah atau modul teknis yang rumit menjadi penjelasan sederhana untuk siswa SMA.")

with st.expander("Cara menggunakan", expanded=False):
    st.markdown(
        "1. Pilih **tingkat kelas** dan atur **kreativitas** di sidebar.\n"
        "2. Tempel teks materi atau unggah file PDF.\n"
        "3. Klik **Sederhanakan Materi** dan tunggu hasilnya.\n"
        "4. Unduh hasil sebagai file teks bila diperlukan."
    )

with st.sidebar:
    st.header("⚙️ Pengaturan")
    level = st.selectbox("Tingkat pemahaman siswa", list(LEVEL_DESKRIPSI.keys()), index=0)
    temperature = st.slider(
        "Temperature (kreativitas)", 0.0, 1.0, 0.3, 0.1,
        help="Nilai rendah = jawaban lebih konsisten. Nilai tinggi = lebih bervariasi.",
    )
    st.divider()
    st.caption(f"Model: `{get_model_name()}` via Groq API")
    st.caption("⚠️ Hasil AI dapat keliru. Selalu periksa kembali sebelum dipakai di kelas.")

tab_teks, tab_pdf = st.tabs(["✍️ Tempel Teks", "📄 Unggah PDF"])
source_text = ""

with tab_teks:
    typed = st.text_area(
        "Tempel materi di sini",
        height=250,
        placeholder="Contoh: Algoritma klasifikasi supervised learning memetakan fitur masukan ke label kelas...",
    )
with tab_pdf:
    pdf_file = st.file_uploader("Unggah modul/artikel (PDF)", type=["pdf"])

if st.button("✨ Sederhanakan Materi", type="primary"):
    # Prioritas: PDF jika diunggah, selain itu teks yang diketik
    try:
        if pdf_file is not None:
            source_text = extract_pdf_text(pdf_file)
            if not source_text:
                st.error("PDF tidak berisi teks yang bisa dibaca (mungkin hasil scan). Coba tempel teks manual.")
                st.stop()
        else:
            source_text = typed.strip()
    except Exception as exc:
        st.error(f"Gagal membaca PDF: {exc}")
        st.stop()

    api_key = get_api_key()
    if len(source_text) < MIN_CHARS:
        st.warning(f"Teks terlalu pendek atau kosong. Masukkan minimal {MIN_CHARS} karakter.")
    elif not api_key:
        st.error("API key belum diatur. Tambahkan GROQ_API_KEY di st.secrets atau file .env.")
    else:
        if len(source_text) > MAX_CHARS:
            st.info(f"Teks dipotong ke {MAX_CHARS} karakter pertama agar sesuai batas token model.")
            source_text = source_text[:MAX_CHARS]
        try:
            with st.spinner("Model sedang menyederhanakan materi..."):
                result = simplify(source_text, level, temperature, api_key, get_model_name())
            st.session_state["result"] = result
        except Exception as exc:
            st.session_state.pop("result", None)
            st.error(f"Gagal menghubungi API: {exc}")

if "result" in st.session_state:
    col_hasil, col_info = st.columns([3, 1])
    with col_hasil:
        st.markdown(st.session_state["result"])
    with col_info:
        st.download_button(
            "⬇️ Unduh hasil (.txt)",
            data=st.session_state["result"],
            file_name="materi_sederhana.txt",
        )
