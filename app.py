import streamlit as st
import google.generativeai as genai
import toml
import io 
import json 

# --- Konfigurasi dan Inisialisasi API ---
try:
    # Memuat API key dari file config.toml
    config = toml.load('config.toml')
    GEMINI_API_KEY = config['gemini']['api_key']
    genai.configure(api_key=GEMINI_API_KEY)
except FileNotFoundError:
    st.error("Error: File config.toml tidak ditemukan. Pastikan file tersebut berada di direktori yang sama.")
    st.stop()
except KeyError:
    st.error("Error: Bagian [gemini] atau 'api_key' tidak ditemukan di config.toml. Periksa file konfigurasi Anda.")
    st.stop()
except Exception as e:
    st.error(f"Error saat mengkonfigurasi Gemini API: {e}. Silakan periksa API key dan koneksi internet Anda.")
    st.stop()

# --- Inisialisasi Model Gemini ---
try:
    # Menggunakan model vision yang sesuai. 'gemini-1.5-flash-latest' adalah pilihan yang cepat dan kuat.
    model = genai.GenerativeModel('models/gemini-2.5-flash-latest')
except Exception as e:
    st.error(f"Gagal memuat model Gemini. Pastikan API Key Anda benar dan model tersedia: {e}")
    st.stop()

st.set_page_config(layout="wide", page_title="AI Dress Code Judge")

# --- Fungsi Inti untuk Analisis Gambar ---
def get_dresscode_analysis(uploaded_files):
    """Menganalisis foto dress code menggunakan Gemini AI."""
    if not uploaded_files:
        return None, "Mohon unggah setidaknya satu foto."

    # Memproses file gambar yang diunggah
    image_parts = []
    for uploaded_file in uploaded_files:
        image_bytes = uploaded_file.getvalue()
        image_parts.append({
            "mime_type": uploaded_file.type,
            "data": image_bytes
        })

    # Tema dress code yang sudah ditentukan
    dress_code_theme = "Pakaian dengan palet warna dominan Hitam, Abu-abu, dan Putih. Wajib menggunakan satu aksesoris yang berhubungan dengan tim kerja yang terkait AI."

    # =========================================================================
    # ==== PROMPT DIMODIFIKASI UNTUK LOMBA DRESS CODE DITEMPATKAN DI SINI ====
    # =========================================================================
    prompt_parts = [
        f"""
        Anda adalah juri kompetisi 'Best Dress Code' yang ahli, adil, dan obyektif. Tugas Anda adalah menilai setiap foto partisipan berdasarkan seberapa baik mereka mengikuti tema dress code yang ditentukan. Berikan peringkat (ranking) dan komentar singkat untuk setiap foto, lalu nyatakan pemenangnya.

        **Tema Dress Code:** {dress_code_theme}

        **Aturan Penilaian:**
        1.  **Kepatuhan Tema**: Seberapa baik outfit mematuhi palet warna wajib (Hitam, Abu-abu, Putih).
        2.  **Kreativitas & Gaya**: Interpretasi yang unik dan modis dalam memadupadankan pakaian.
        3.  **Relevansi Aksesoris**: Seberapa kreatif dan relevan aksesoris yang dipilih dengan tema "tim AI", dan seberapa serasi aksesoris tersebut dengan keseluruhan outfit.
        4.  **Peringkat**: Berikan peringkat numerik (1, 2, 3...) untuk setiap partisipan, di mana 1 adalah yang terbaik.

        **Format Output (WAJIB JSON):**
        Sertakan hanya objek JSON, tanpa teks pendahuluan atau penutup lainnya.
        ```json
        {{
            "judgement": [
                {{
                    "image_index": 0,
                    "relevance_score": "Sangat Sesuai/Cukup Sesuai/Kurang Sesuai",
                    "comment": "Komentar singkat mengenai outfit berdasarkan aturan penilaian (kepatuhan warna, kreativitas, dan aksesoris).",
                    "rank": 1
                }},
                {{
                    "image_index": 1,
                    "relevance_score": "...",
                    "comment": "...",
                    "rank": 2
                }}
            ],
            "winner_index": 0,
            "overall_summary": "Ringkasan singkat mengapa outfit pemenang terpilih, menyoroti kombinasi kepatuhan tema, kreativitas, dan pemilihan aksesoris yang cerdas."
        }}
        ```
        """
    ]
    # =========================================================================
    # ================= AKHIR DARI PROMPT YANG DIMODIFIKASI ===================
    # =========================================================================

    # Menambahkan setiap gambar ke dalam prompt untuk dianalisis oleh AI
    for i in range(len(uploaded_files)):
        prompt_parts.append(f"Foto partisipan {i}:")
        prompt_parts.append(image_parts[i]) 

    # --- Memanggil AI dan Memproses Respons ---
    try:
        response = model.generate_content(prompt_parts)
        
        # Membersihkan respons untuk memastikan hanya JSON yang tersisa
        json_string = response.text.strip()
        if json_string.startswith("```json"):
            json_string = json_string[len("```json"):].strip()
        if json_string.endswith("```"):
            json_string = json_string[:-len("```")].strip()
            
        # Mengurai string JSON menjadi objek Python
        parsed_data = json.loads(json_string)
        return parsed_data, None

    except json.JSONDecodeError as e:
        error_msg = f"AI mengembalikan format JSON yang tidak valid: {e}. Respon AI mentah:\n{response.text}"
        st.error(error_msg)
        return None, error_msg
    except Exception as e:
        error_msg = f"Terjadi kesalahan saat menganalisis foto dengan AI: {e}"
        st.error(error_msg)
        st.info("AI mungkin tidak dapat memahami tema atau foto dengan baik, atau ada masalah dengan koneksi API.")
        st.write(f"Respon AI mentah (untuk debugging, jika ada): {response.text if 'response' in locals() else 'Tidak ada respon'}")
        return None, error_msg

# --- Antarmuka Pengguna (UI) Streamlit ---
st.header("Juri Best Dresscode")
st.markdown("---")

# Menampilkan tema lomba secara statis
dress_code_theme_display = "Pakaian dengan palet warna dominan **Hitam, Abu-abu, dan Putih**. Wajib menggunakan satu **aksesoris** yang berhubungan dengan tim kerja yang terkait AI."
st.subheader("Tema")
st.info(dress_code_theme_display)

# Komponen untuk mengunggah file
uploaded_files = st.file_uploader(
    "Unggah Foto",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True
)

# Tombol untuk memulai penilaian
if st.button("Nilai!"):
    if not uploaded_files:
        st.warning("Mohon unggah setidaknya satu foto partisipan.")
    else:
        with st.spinner("AI sedang menilai... Mohon tunggu sebentar..."):
            analysis_results, error = get_dresscode_analysis(uploaded_files)

        if analysis_results:
            st.subheader("🎉 Hasil Penilaian")
            st.markdown("---")

            winner_index = analysis_results.get("winner_index")
            overall_summary = analysis_results.get("overall_summary", "Tidak ada ringkasan keseluruhan dari AI.")
            judgements = analysis_results.get("judgement", [])

            # Mengurutkan hasil berdasarkan peringkat
            judgements.sort(key=lambda x: x.get('rank', float('inf')))

            # Menampilkan hasil untuk setiap partisipan
            for item in judgements:
                img_index = item.get("image_index")
                if img_index is not None and 0 <= img_index < len(uploaded_files):
                    col1, col2 = st.columns([1, 2])
                    with col1:
                        st.image(uploaded_files[img_index], caption=f"Partisipan {img_index+1}", use_container_width=True)
                        if img_index == winner_index:
                            st.success("✨ PEMENANG ✨")
                    with col2:
                        st.markdown(f"**Peringkat:** `{item.get('rank', 'N/A')}`")
                        # Mengubah label agar lebih sesuai
                        st.markdown(f"**Kesesuaian Tema:** `{item.get('relevance_score', 'N/A')}`") 
                        st.markdown(f"**Komentar Juri AI:**")
                        st.markdown(f"> {item.get('comment', 'Tidak ada komentar.')}")
                    st.markdown("---")
                else:
                    st.warning(f"AI merujuk pada foto dengan indeks {img_index} yang tidak valid.")

            # Menampilkan ringkasan pemenang
            st.subheader("Ringkasan Pemenang dari Juri AI")
            st.success(overall_summary)

        elif error:
            # Pesan error sudah ditampilkan di dalam fungsi, jadi tidak perlu lagi di sini
            pass
        else:
            st.error("Gagal mendapatkan analisis dari AI. Mohon coba lagi.")

st.markdown("---")