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

# --- Prompt Inti ---
def build_prompt(image_parts):
    prompt = f"""
    PERAN: Anda adalah juri ahli untuk kompetisi "Fashion Show Kemerdekaan Impacta" 🇮🇩.
    TEMA: "Merajut Karya, Meraih Cita".
    ATURAN: Peserta hanya menggunakan 2 jarik. Busana harus sopan, tidak ketat, menutup aurat.

    TUGAS:
    1. Nilai tiap foto peserta dengan 5 kriteria (skor 1–10).
    2. Hitung total skor (maksimal 50).
    3. Beri komentar singkat & peringkat.
    4. Hanya keluarkan JSON valid (tanpa ```json).

    🎯 KRITERIA:
    1. Kreativitas & Inovasi Jarik
    2. Relevansi Tema Kemerdekaan
    3. Kesesuaian Aturan & Value
    4. Estetika & Harmoni Desain
    5. Interpretasi Slogan "Merajut Karya, Meraih Cita"

    FORMAT JSON:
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
                "comment": "Komentar singkat peserta 0.",
                "rank": 1
            }}
        ],
        "winner_index": 0,
        "overall_summary": "Ringkasan alasan pemenang."
    }}
    """
    prompt_parts = [prompt]
    for i, img in enumerate(image_parts):
        prompt_parts.append(f"\n--- FOTO PESERTA {i+1} ---\n")
        prompt_parts.append(img)
    return prompt_parts

# --- Analisis Gambar ---
def get_analysis(uploaded_files):
    if not uploaded_files:
        return None, "Mohon unggah minimal 1 foto."

    image_parts = [{"mime_type": f.type, "data": f.getvalue()} for f in uploaded_files]

    try:
        response = model.generate_content(build_prompt(image_parts))
        raw_text = response.text.strip()
        if raw_text.startswith("```json"):
            raw_text = raw_text[len("```json"):].strip()
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3].strip()
        parsed_json = json.loads(raw_text)
        return parsed_json, None
    except json.JSONDecodeError as e:
        st.error(f"❌ JSON AI tidak valid: {e}")
        st.code(response.text, language="text")
        return None, "Format JSON AI salah."
    except Exception as e:
        return None, f"❌ Gagal analisis AI: {e}"

# --- UI Streamlit ---
st.set_page_config(layout="wide", page_title="Juri Fashion Show Kemerdekaan")
model = init_gemini()

st.header("👗 Juri AI Fashion Show Kemerdekaan Impacta 🇮🇩")
st.info("Tema: **Merajut Karya, Meraih Cita**. Dinilai berdasarkan kreativitas, tema, estetika, aturan, dan interpretasi slogan.")

uploaded_files = st.file_uploader(
    "Unggah Semua Foto Peserta Sekaligus",
    type=["jpg", "jpeg", "png", "webp"],
    accept_multiple_files=True
)

if st.button("Nilai Sekarang!", use_container_width=True, type="primary"):
    if not uploaded_files:
        st.warning("⚠️ Unggah foto peserta terlebih dahulu!")
    else:
        with st.spinner("⏳ AI sedang menilai..."):
            results, error = get_analysis(uploaded_files)

        if error:
            st.error(error)
        elif results and "judgement" in results:
            st.subheader("📊 Papan Peringkat")

            judgements = sorted(results.get("judgement", []), key=lambda x: x.get("rank", 999))

            for j in judgements:
                idx = j.get("image_index")
                if idx is None or idx >= len(uploaded_files):
                    continue

                col1, col2 = st.columns([1, 2])
                with col1:
                    st.image(uploaded_files[idx], caption=f"Peserta {idx+1}", use_container_width=True)
                    if idx == results.get("winner_index"):
                        st.success("🏆 PEMENANG")

                with col2:
                    rank = j.get('rank', '-')
                    total = j.get('total', 0)
                    total = min(total, 50)  # jaga-jaga biar tidak lebih dari 50

                    st.metric(label="Peringkat", value=f"#{rank}")
                    st.metric(label="Total Skor", value=f"{total}/50")
                    st.json(j.get("scores", {}))
                    st.info(j.get("comment", '-'))

                st.markdown("---")

            st.subheader("✨ Ringkasan Pemenang")
            st.success(results.get("overall_summary", "-"))
