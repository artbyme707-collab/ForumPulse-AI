# 💬 Chatbot Perangkum Diskusi WhatsApp

Chatbot berbasis Python yang meringkas diskusi grup WhatsApp (dan teks diskusi biasa).
Proyek mata kuliah **Pengantar Kecerdasan Buatan**, tema **AI in Social Network**.

## Latar Belakang
Grup WhatsApp bisa berisi ratusan pesan per hari. Anggota yang terlambat membaca sulit
mengejar konteks. Chatbot ini membaca file ekspor chat WhatsApp, lalu menampilkan ringkasan,
ringkasan per hari, statistik aktivitas, dan daftar tindak lanjut.

## Fitur
- Membaca ekspor chat WhatsApp **Android & iOS** (pesan multi-baris, pesan sistem, media, dan pesan terhapus otomatis dibersihkan)
- Ringkasan **extractive** (ringan) dan **abstractive** (model mT5 Hugging Face, opsional)
- Ringkasan per hari, N hari terakhir, atau rentang tanggal tertentu
- Statistik: peserta teraktif, hari & jam paling ramai, kata kunci, tugas/komitmen
- Opsi **anonimisasi** nama peserta
- Chatbot terminal + antarmuka web (Streamlit) + unit test + evaluasi ROUGE

## Cara Mengekspor Chat WhatsApp
- **Android**: buka chat → ⋮ → Lainnya → Ekspor chat → **Tanpa media**
- **iPhone**: buka chat → ketuk nama grup → Ekspor chat → **Tanpa media**

Simpan file `.txt` hasil ekspor ke laptop (misalnya di `data/private/`).

> ⚠️ **Privasi**: chat asli berisi data pribadi orang lain. Jangan di-commit ke GitHub
> (`.gitignore` sudah memblokir `data/private/` dan `WhatsApp Chat*.txt`). Gunakan data dummy
> atau fitur anonimisasi untuk demo dan screenshot, dan minta izin anggota grup.

## Struktur Proyek
```
├── app.py                   # UI web Streamlit
├── data/
│   ├── sample_whatsapp.txt      # contoh chat WhatsApp (dummy)
│   ├── sample_discussion.json   # contoh diskusi format JSON
│   └── eval_samples.json        # data evaluasi + ringkasan referensi
├── src/
│   ├── whatsapp.py          # parser ekspor WhatsApp & filter tanggal
│   ├── preprocess.py        # pembersihan teks, deteksi format, anonimisasi
│   ├── summarizer.py        # extractive, abstractive, ringkasan harian
│   ├── analysis.py          # peserta, kata kunci, action items, statistik
│   ├── chatbot.py           # logika chatbot + mode terminal
│   └── evaluate.py          # ROUGE-1 / ROUGE-2
├── tests/test_whatsapp.py   # unit test
└── requirements.txt
```

## Instalasi
```bash
git clone https://github.com/USERNAME/discussion-summarizer-chatbot.git
cd discussion-summarizer-chatbot
python -m venv venv
venv\Scripts\activate          # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```
Untuk metode abstractive (opsional): `pip install transformers torch sentencepiece`

## Cara Menjalankan
```bash
python -m src.chatbot          # chatbot di terminal
streamlit run app.py           # versi web (unggah file ekspor WhatsApp)
python -m src.evaluate         # evaluasi ROUGE
python -m unittest discover -s tests -t . -v   # unit test
```

### Perintah chatbot (terminal)
| Perintah | Fungsi |
|---|---|
| `muat data/private/chat.txt` | Memuat chat WhatsApp / teks / JSON |
| `rangkum` | Ringkas seluruh diskusi |
| `rangkum 7 hari terakhir` | Ringkas N hari terakhir |
| `harian` | Ringkasan per hari |
| `periode 01/11/2025 05/11/2025` | Batasi tanggal (`periode 7 hari`, `periode semua`) |
| `statistik` | Peserta, hari & jam paling ramai |
| `peserta`, `topik`, `tugas` | Daftar peserta, kata kunci, tindak lanjut |
| `anonim` | Samarkan nama peserta |
| `metode abstractive` | Ganti metode ringkasan |

## Cara Kerja Singkat
1. **Parsing**: regex mengenali baris `tanggal jam - Nama: pesan` (Android) atau `[tanggal, jam] Nama: pesan` (iOS). Format tanggal hari/bulan atau bulan/hari dideteksi otomatis.
2. **Pembersihan**: buang link, emoji, tawa (wkwk/haha), huruf berulang, dan stopword.
3. **Extractive**: tiap kalimat diberi skor dari frekuensi kata pentingnya (dinormalisasi panjang kalimat), lalu kalimat berskor tertinggi diambil sesuai urutan asli.
4. **Abstractive**: chat dipecah per potongan, tiap potongan diringkas model mT5, lalu hasilnya diringkas lagi.

## Hasil Evaluasi
| Metode      | ROUGE-1 F1 | ROUGE-2 F1 |
|-------------|-----------:|-----------:|
| Extractive  | 0.382      | 0.216      |
| Abstractive | (isi hasil kalian) | (isi hasil kalian) |

> Dihitung pada 3 sampel kecil di `data/eval_samples.json`. Tambahkan lebih banyak sampel
> (idealnya potongan chat WhatsApp dummy) agar hasil lebih meyakinkan.

## Keterbatasan & Etika
- Chat WhatsApp penuh singkatan, bahasa campuran, dan sarkasme sehingga ringkasan bisa meleset.
- Extractive tidak menulis kalimat baru; abstractive bisa berhalusinasi dan butuh sumber daya besar.
- Deteksi tugas berbasis kata kunci, sehingga bisa salah pada kalimat ambigu.
- Ekspor WhatsApp tidak menyertakan isi media (gambar, suara, dokumen), jadi konteksnya hilang.
- Data pribadi: gunakan izin, anonimisasi, dan jangan mengunggah chat asli ke repositori publik.

## Anggota Kelompok
| Nama | NIM | Kontribusi |
|------|-----|------------|
|      |     |            |
