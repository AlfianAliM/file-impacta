import streamlit as st
import google.generativeai as genai
import toml
import json
import pandas as pd
import io
import os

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
    
def build_prompt_for_multiple_csv(csv_data_list):
    """Membangun prompt lengkap dengan instruksi dan gabungan data CSV untuk AI."""
    
    # Menggabungkan semua data CSV menjadi satu string, dengan pemisah yang jelas
    combined_csv_content = ""
    for item in csv_data_list:
        combined_csv_content += f"--- DATA KARYAWAN: {item['filename']} ---\n"
        combined_csv_content += item['content']
        combined_csv_content += "\n--- AKHIR DATA ---\n\n"

    prompt = f"""
    PERAN: Anda adalah seorang analis produktivitas dan manajer ahli.

    TUGAS ANDA:
    1.  Analisa data dari beberapa blok dokumen CSV yang diberikan di bawah ini. Setiap blok data mewakili satu karyawan.
    2.  Nama karyawan dapat diidentifikasi dari nama file ('DATA KARYAWAN: ...') atau dari kolom 'Nama' di dalam data. Prioritaskan nama dari konten jika ada.
    3.  Untuk setiap karyawan, berikan penilaian objektif berdasarkan 5 kriteria di bawah ini (skor 1-10 per kriteria).
    4.  Tentukan peringkat untuk setiap karyawan berdasarkan total skor (skor tertinggi mendapat peringkat 1).
    5.  Hitung "Workload Realization": Jumlah total 'Timebox' kerja untuk setiap karyawan.
    6.  Berikan output HANYA dalam format JSON yang valid TANPA markdown formatting (```json ... ```).

    🎯 KRITERIA PENILAIAN (Skala 1-10 per kriteria):
    1.  **Jumlah Jam Kerja (jumlah_jam)**: Berdasarkan total 'Timebox' yang dihabiskan.
    2.  **Kualitas Hasil (kualitas_hasil)**: Inferensi kualitas berdasarkan deskripsi 'Aktivitas'. Aktivitas yang detail dan berorientasi hasil mendapat skor lebih tinggi.
    3.  **Konsistensi & Keteraturan (keteraturan)**: Seberapa rutin karyawan dalam mencatat pekerjaan.
    4.  **Kerapihan Pencatatan (kerapihan)**: Keterbacaan dan kejelasan dalam penulisan 'Aktivitas'.
    5.  **Kelengkapan Data (kelengkapan)**: Apakah semua kolom relevan (Aktivitas, Timebox) diisi dengan baik.

    --- GABUNGAN DATA CSV DARI BEBERAPA KARYAWAN ---
    {combined_csv_content}
    --- AKHIR SEMUA DATA ---

    FORMAT JAWABAN (WAJIB JSON):
    {{
        "workload_realization": [
            {{"employee_name": "Nama Karyawan A", "total_timebox": 15.5}},
            {{"employee_name": "Nama Karyawan B", "total_timebox": 12.0}}
        ],
        "employee_judgements": [
            {{
                "employee_name": "Nama Karyawan A",
                "scores": {{"jumlah_jam": 9, "kualitas_hasil": 8, "keteraturan": 10, "kerapihan": 9, "kelengkapan": 8}},
                "total": 44,
                "comment": "Komentar singkat yang konstruktif untuk Karyawan A.",
                "rank": 1
            }},
            {{
                "employee_name": "Nama Karyawan B",
                "scores": {{"jumlah_jam": 7, "kualitas_hasil": 8, "keteraturan": 7, "kerapihan": 7, "kelengkapan": 6}},
                "total": 35,
                "comment": "Komentar singkat yang konstruktif untuk Karyawan B.",
                "rank": 2
            }}
        ],
        "top_performer_name": "Nama Karyawan A",
        "overall_summary": "Ringkasan singkat mengapa karyawan peringkat teratas terpilih, menyoroti keunggulan utamanya."
    }}
    """
    return [prompt]

def get_analysis_for_multiple_files(uploaded_files):
    """Mengirim gabungan konten CSV ke AI dan mem-parsing respons JSON."""
    if not uploaded_files:
        return None, "Mohon unggah minimal satu file CSV."

    try:
        csv_data_list = []
        for file in uploaded_files:
            # Mengambil nama file tanpa ekstensi sebagai identitas awal
            filename = os.path.splitext(file.name)[0]
            content = file.getvalue().decode("utf--8")
            csv_data_list.append({"filename": filename, "content": content})
        
        prompt_parts = build_prompt_for_multiple_csv(csv_data_list)
        model = init_gemini()
        response = model.generate_content(prompt_parts)
        
        raw_text = response.text.strip()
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

# --- Tampilan Streamlit ---
st.set_page_config(layout="wide", page_title="Juri Produktivitas Karyawan")

st.header("Juri Produktivitas Karyawan TEAM ACQ")
st.info("Analisis produktivitas beberapa karyawan sekaligus. Unggah semua file CSV laporan kerja harian.")

uploaded_files = st.file_uploader(
    "Unggah File CSV (Satu File per Karyawan)",
    type=["csv"],
    accept_multiple_files=True
)

if uploaded_files:
    st.write(f"**Total File Terunggah:** {len(uploaded_files)}")
    with st.expander("Lihat Preview Data (File Pertama)"):
        try:
            df_preview = pd.read_csv(io.StringIO(uploaded_files[0].getvalue().decode('utf-8')))
            st.dataframe(df_preview.head())
        except Exception as e:
            st.warning(f"Tidak dapat menampilkan preview: {e}")

if st.button("Analisis Produktivitas", use_container_width=True, type="primary"):
    if not uploaded_files:
        st.warning("⚠️ Silakan unggah file CSV terlebih dahulu!")
    else:
        with st.spinner("⏳ AI sedang menganalisis data dari semua file, mohon tunggu..."):
            results, error = get_analysis_for_multiple_files(uploaded_files)
        
        if error:
            st.error(error)
        elif results and "employee_judgements" in results:
            st.subheader("🏆 Hasil Analisis Produktivitas")
            
            if "workload_realization" in results:
                st.markdown("#### Workload Realization (Total Timebox)")
                df_workload = pd.DataFrame(results["workload_realization"])
                st.dataframe(df_workload, use_container_width=True)

            st.markdown("---")
            
            judgements = sorted(results.get("employee_judgements", []), key=lambda x: x.get("rank", 999))
            
            for j in judgements:
                name = j.get("employee_name", "N/A")
                rank = j.get('rank', 'N/A')
                total_score = j.get('total', 'N/A')
                
                with st.container(border=True):
                    st.subheader(f"Peringkat #{rank}: {name}")
                    
                    col1, col2 = st.columns([1, 2])
                    with col1:
                        st.metric(label="Total Skor", value=f"{total_score} / 50")
                        st.markdown("**Detail Skor:**")
                        st.json(j.get("scores", {}))
                    
                    with col2:
                        st.markdown(f"**Komentar Juri:**")
                        st.info(j.get('comment', 'Tidak ada komentar.'))
            
            st.subheader("✨ Ringkasan Performa Terbaik")
            st.success(f"**Peraih Peringkat Teratas:** {results.get('top_performer_name', 'N/A')}")
            st.markdown(results.get("overall_summary", "Tidak ada ringkasan."))