import streamlit as st
import google.generativeai as genai
import toml
import json

# --- Konfigurasi & Inisialisasi API ---
def init_gemini():
    try:
        config = toml.load("config.toml")
        api_key = config["gemini"]["api_key"]
        genai.configure(api_key=api_key)
        return genai.GenerativeModel("models/gemini-2.5-flash")
    except FileNotFoundError:
        st.error("❌ config.toml tidak ditemukan. Pastikan file ada di direktori yang sama.")
    except KeyError:
        st.error("❌ Bagian [gemini] atau 'api_key' tidak ada di config.toml.")
    except Exception as e:
        st.error(f"❌ Gagal inisialisasi Gemini API: {e}")
    st.stop()

def build_prompt(image_parts):
    # promp f string
    prompt = f"""
    PERAN: Anda adalah juri ahli untuk kompetisi "Fashion Show Kemerdekaan Impacta" 🇮🇩.
    TEMA: "Merajut Karya, Meraih Cita".
    ATURAN UTAMA: Peserta hanya menggunakan 2 lembar jarik untuk membuat busana yang sopan, kreatif, dan sesuai nilai perusahaan dengan menutup aurat dan tidak ketat, jika jarik lebih dari 2 maka kurangi penialiannya.

    TUGAS ANDA:
    1. Analisis setiap foto peserta yang diberikan.
    2. Berikan penilaian objektif berdasarkan 5 kriteria di bawah ini, dengan skor masing-masing 1-10.
    3. Tentukan peringkat untuk setiap peserta berdasarkan total skor.
    4. Berikan output dalam format JSON yang valid TANPA markdown formatting (```json ... ```).

    🎯 KRITERIA PENILAIAN (Skala 1-10 per kriteria):
    1.  Kreativitas & Inovasi Jarik: Seberapa unik 2 lembar jarik diubah menjadi busana, hanya 2 jarik saja jika lebih dari 2 maka kurangi skornya? (1: biasa, 10: luar biasa).
    2.  Relevansi Tema Kemerdekaan: Seberapa kuat busana memancarkan semangat kemerdekaan RI? (1: tidak relevan, 10: sangat kuat & cerdas).
    3.  Kesesuaian Aturan & Value: Kepatuhan pada aturan yaitu sopan, tidak ketat, dan menutup aurat. Ini poin krusial. (1: melanggar, 10: patuh & modis).
    4.  Estetika & Harmoni Desain: Keindahan visual, komposisi, proporsi, dan kerapian. (1: berantakan, 10: sangat indah & harmonis).
    5.  Interpretasi Slogan "Merajut Karya, Meraih Cita": Apakah desain mencerminkan keterampilan (karya) dan visi (cita-cita)? (1: asal jadi, 10: penuh konsep & matang).

    FORMAT JAWABAN (WAJIB JSON):
    {{
        "judgement": [
            {{
                "image_index": 0,
                "scores": {{
                    "kreativitas_jarik": 9,
                    "tema_kemerdekaan": 8,
                    "kesesuaian_aturan": 10,
                    "estetika_desain": 9,
                    "interpretasi_slogan": 8
                }},
                "total": 44,
                "comment": "Komentar singkat yang konstruktif untuk peserta 0.",
                "rank": 1
            }},
            {{
                "image_index": 1,
                "scores": {{
                    "kreativitas_jarik": 7,
                    "tema_kemerdekaan": 8,
                    "kesesuaian_aturan": 10,
                    "estetika_desain": 7,
                    "interpretasi_slogan": 6
                }},
                "total": 38,
                "comment": "Komentar singkat yang konstruktif untuk peserta 1.",
                "rank": 2
            }}
        ],
        "winner_index": 0,
        "overall_summary": "Ringkasan singkat dan jelas mengapa pemenang terpilih, menyoroti keunggulan utamanya berdasarkan kriteria."
    }}
    """
    
    prompt_parts = [prompt]
    # Input gambar
    for i, img in enumerate(image_parts):
        prompt_parts.append(f"\n--- FOTO PESERTA {i+1} ---\n")
        prompt_parts.append(img)
    return prompt_parts

# Analisa gambar
def get_analysis(uploaded_files):
    """Mengirim gambar ke AI dan mem-parsing respons JSON."""
    if not uploaded_files:
        return None, "Mohon unggah minimal 1 foto."
    
    image_parts = [
        {"mime_type": f.type, "data": f.getvalue()}
        for f in uploaded_files
    ]
    
    try:
        prompt_parts = build_prompt(image_parts)
        response = model.generate_content(prompt_parts)
        
        raw_text = response.text.strip()
        # format json code block
        if raw_text.startswith("```json"):
            raw_text = raw_text[len("```json"):].strip()
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3].strip()
            
        parsed_json = json.loads(raw_text)
        return parsed_json, None
    except json.JSONDecodeError as e:
        st.error(f"❌ Gagal mem-parsing JSON dari AI: {e}")
        st.code(response.text, language="text")
        return None, "Terjadi kesalahan format pada respons AI."
    except Exception as e:
        return None, f"❌ Terjadi kesalahan saat analisis AI: {e}"

# Streamlit
st.set_page_config(layout="wide", page_title="Juri Fashion Show Kemerdekaan")
model = init_gemini()

st.header("Juri Fashion Show Kemerdekaan Impacta 🇮🇩")
st.info("Tema: **Merajut Karya, Meraih Cita.**")

uploaded_files = st.file_uploader(
    "Tolong Unggah Foto Peserta Sekaligus",
    type=["jpg", "jpeg", "png", "webp"],
    accept_multiple_files=True
)

if st.button("Nilai", use_container_width=True, type="primary"):
    if not uploaded_files:
        st.warning("⚠️ Silakan unggah foto peserta terlebih dahulu!")
    else:
        with st.spinner("⏳ Juri sedang menilai, tunggu bentar y g y"):
            results, error = get_analysis(uploaded_files)
        
        if error:
            st.error(error)
        elif results and "judgement" in results:
            st.subheader("Penilaian AI")
            
            # Mengurutkan hasil berdasarkan peringkat
            judgements = sorted(results.get("judgement", []), key=lambda x: x.get("rank", 999), reverse=True)
            
            for j in judgements:
                idx = j.get("image_index")
                # Validasi untuk memastikan index tidak di luar jangkauan
                if idx is None or not (0 <= idx < len(uploaded_files)):
                    continue
                
                # Menampilkan hasil per peserta
                with st.container(border=True):
                    col1, col2 = st.columns([1, 2])
                    with col1:
                        st.image(uploaded_files[idx], caption=f"Peserta {idx+1}", use_container_width=True)
                        if idx == results.get("winner_index"):
                            st.success("🏆 **PEMENANG UTAMA**")
                    
                    with col2:
                        rank = j.get('rank', 'N/A')
                        total_score = j.get('total', 'N/A')
                        
                        st.metric(label=f"Peringkat", value=f"#{rank}")
                        st.metric(label="Total Skor", value=f"{total_score} / 50")
                        
                        st.markdown("**Detail Skor:**")
                        st.json(j.get("scores", {}))
                        
                        st.markdown(f"**Komentar Juri:**")
                        st.info(j.get('comment', 'Tidak ada komentar.'))
            
            st.subheader("✨ Ringkasan Pemenang")
            st.success(results.get("overall_summary", "Tidak ada ringkasan."))