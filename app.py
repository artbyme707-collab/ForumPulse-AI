import os
import re
from collections import Counter
import streamlit as st
from google import genai

# Konfigurasi halaman web
st.set_page_config(page_title="ForumPulse AI - WhatsApp Summarizer", page_icon="💬", layout="centered")

st.title("💬 ForumPulse AI")
st.subheader("Chatbot Perangkum Diskusi Grup WhatsApp (AI in Social Network)")

# Input API Key di sidebar agar aman dan tidak ter-upload ke GitHub
with st.sidebar:
    st.header("⚙️ Pengaturan")
    api_key = st.text_input("Masukkan Gemini API Key:", type="password")
    st.info("Dapatkan API Key gratis di Google AI Studio.")

# Fungsi untuk menganalisis aktivitas anggota (Social Network Analysis dasar)
def analisis_partisipan(teks_chat):
    # Pola umum ekspor chat WhatsApp: [DD/MM/YY, HH.MM.SS] Nama: Pesan atau DD/MM/YY HH.MM - Nama: Pesan
    pola = r"(?:\[\d{1,2}/\d{1,2}/\d{2,4},?\s\d{1,2}[:.]\d{2}(?:[:.]\d{2})?\]|\d{1,2}/\d{1,2}/\d{2,4},?\s\d{1,2}[:.]\d{2}\s-\s)([^:]+):"
    pengirim = re.findall(pola, teks_chat)
    # Filter pesan sistem WhatsApp
    pengirim_bersih = [p.strip() for p in pengirim if "end-to-end" not in p.lower() and "created group" not in p.lower()]
    return Counter(pengirim_bersih)

# Pilihan input: Upload file .txt atau paste teks langsung
tab1, tab2 = st.tabs(["📂 Upload File Ekspor WA (.txt)", "📝 Paste Teks Diskusi"])

teks_diskusi = ""

with tab1:
    uploaded_file = st.file_uploader("Upload file chat WhatsApp (.txt)", type=["txt"])
    if uploaded_file is not None:
        teks_diskusi = uploaded_file.read().decode("utf-8")
        st.success(f"File '{uploaded_file.name}' berhasil dimuat!")

with tab2:
    teks_manual = st.text_area("Tempel (paste) percakapan grup di sini:", height=200, placeholder="Contoh:\n12/05/26 19.00 - Budi: Besok rapat jam berapa?\n12/05/26 19.02 - Ani: Jam 8 malam ya di Zoom.")
    if teks_manual:
        teks_diskusi = teks_manual

# Tombol proses
if st.button("🚀 Rangkum & Analisis Diskusi", type="primary"):
    if not api_key:
        st.error("Harap masukkan Gemini API Key terlebih dahulu di menu sebelah kiri.")
    elif not teks_diskusi.strip():
        st.warning("Silakan upload file chat atau masukkan teks diskusi terlebih dahulu.")
    else:
        with st.spinner("AI sedang membaca dan menganalisis dinamika diskusi..."):
            try:
                # 1. Analisis Social Network (Statistik Partisipan)
                statistik = analisis_partisipan(teks_diskusi)
                if statistik:
                    st.markdown("### 📊 Analisis Interaksi Jaringan Sosial")
                    top_user = statistik.most_common(5)
                    for nama, jumlah in top_user:
                        st.write(f"- **{nama}**: {jumlah} pesan")

                # 2. Ringkasan menggunakan Gemini AI
                client = genai.Client(api_key=api_key)
                prompt = f"""
                Kamu adalah asisten AI ahli analisis komunikasi dan jejaring sosial. 
                Tolong rangkum diskusi grup WhatsApp berikut ke dalam bahasa Indonesia yang rapi dengan format:
                1. **Topik Utama yang Dibahas**
                2. **Poin-Poin Penting & Keputusan**
                3. **Action Items / Tugas (jika ada)**
                4. **Suasana / Sentimen Diskusi** (misal: santai, serius, perdebatan, kolaboratif)

                Teks Diskusi:
                {teks_diskusi[:15000]} 
                """
                
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                )

                st.markdown("### 📝 Hasil Rangkuman AI")
                st.markdown(response.text)

            except Exception as e:
                st.error(f"Terjadi kesalahan: {e}")
