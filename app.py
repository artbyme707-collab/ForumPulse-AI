"""Antarmuka web dengan Streamlit. Jalankan: streamlit run app.py"""
from pathlib import Path

import streamlit as st

from src.analysis import chat_overview, find_action_items, participant_stats, top_keywords
from src.chatbot import DiscussionChatbot
from src.preprocess import anonymize, parse_any
from src.summarizer import summarize, summarize_by_day
from src.whatsapp import filter_by_date, nama_hari

st.set_page_config(page_title="Perangkum Diskusi WhatsApp", page_icon="💬", layout="wide")
st.title("💬 Chatbot Perangkum Diskusi WhatsApp")
st.caption("Proyek Pengantar Kecerdasan Buatan - tema AI in Social Network")

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("Pengaturan")
    method = st.radio("Metode ringkasan", ["extractive", "abstractive"])
    auto = st.checkbox("Jumlah poin otomatis", value=True)
    manual_n = st.slider("Jumlah poin (jika manual)", 1, 10, 3, disabled=auto)
    anonim = st.checkbox("Samarkan nama peserta", value=False)
    st.info(
        "Cara ekspor chat: buka chat WhatsApp → menu ⋮ → Lainnya → Ekspor chat → "
        "**Tanpa media**, lalu unggah file .txt di sini.\n\n"
        "Abstractive butuh `transformers` & `torch`."
    )
    st.warning("Chat asli berisi data pribadi. Jangan diunggah ke GitHub.")

# ---------------- Input diskusi ----------------
sample_path = Path("data/sample_whatsapp.txt")
default_text = sample_path.read_text(encoding="utf-8") if sample_path.exists() else ""

uploaded = st.file_uploader("Unggah ekspor chat WhatsApp (.txt)", type=["txt"])
if uploaded is not None:
    raw_text = uploaded.read().decode("utf-8-sig", errors="replace")
else:
    raw_text = st.text_area(
        "...atau tempel chat di sini (format WhatsApp atau 'Nama: pesan'). Contoh sudah terisi.",
        value=default_text,
        height=220,
    )

messages = parse_any(raw_text)
if anonim:
    messages = anonymize(messages)

# Filter periode jika ada informasi tanggal
timed = [m["time"].date() for m in messages if m.get("time")]
if timed:
    first_day, last_day = min(timed), max(timed)
    picked = st.date_input("Periode", value=(first_day, last_day), min_value=first_day, max_value=last_day)
    if isinstance(picked, tuple) and len(picked) == 2:
        messages = filter_by_date(messages, picked[0], picked[1])

st.write(f"**{len(messages)} pesan** dianalisis.")
n_points = None if auto else manual_n

# ---------------- Tab ----------------
tab_sum, tab_daily, tab_stats, tab_chat = st.tabs(["📝 Ringkasan", "📅 Per hari", "📊 Statistik", "🤖 Chatbot"])

with tab_sum:
    if st.button("Rangkum diskusi", type="primary"):
        with st.spinner("Merangkum..."):
            try:
                st.markdown(summarize(messages, method=method, max_sentences=n_points))
            except RuntimeError as err:
                st.error(str(err))

with tab_daily:
    if not timed:
        st.info("Ringkasan per hari hanya tersedia untuk ekspor WhatsApp (ada tanggalnya).")
    else:
        for day, text in summarize_by_day(messages).items():
            st.subheader(nama_hari(day))
            st.markdown(text)

with tab_stats:
    info = chat_overview(messages)
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Peserta")
        stats = participant_stats(messages)
        if stats:
            st.bar_chart(dict(stats))
        if "jam_teramai" in info:
            st.subheader("Aktivitas per jam")
            st.bar_chart({f"{h:02d}": c for h, c in info["per_jam"].items()})
    with col2:
        st.subheader("Kata kunci")
        for word, count in top_keywords(messages, 8):
            st.write(f"- **{word}** ({count}x)")
        st.subheader("Tindak lanjut terdeteksi")
        for item in find_action_items(messages) or ["Tidak ada."]:
            st.write(f"- {item}")

with tab_chat:
    # Bot dibuat ulang tiap interaksi dari data & pengaturan terbaru; riwayat disimpan di session_state
    bot = DiscussionChatbot(messages, method=method)
    if "history" not in st.session_state:
        st.session_state.history = [("assistant", "Halo! Ketik 'bantuan' untuk melihat perintah.")]

    for role, content in st.session_state.history:
        with st.chat_message(role):
            st.text(content)

    if prompt := st.chat_input("Coba: 'rangkum', 'harian', 'statistik', 'tugas', 'rangkum 1 hari terakhir'"):
        st.session_state.history.append(("user", prompt))
        st.session_state.history.append(("assistant", bot.respond(prompt)))
        st.rerun()
