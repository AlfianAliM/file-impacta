import streamlit as st
from openai import OpenAI
import toml
import json
import pandas as pd
import io
import os

# --- Konfigurasi & Inisialisasi API ---


def init_openai():
    """Menginisialisasi client OpenAI dari file config."""
    try:
        config = toml.load("config.toml")
        # PERUBAHAN DI SINI: Membaca key 'api_key_openai'
        api_key = config["openai"]["api_key_openai"]
        return OpenAI(api_key=api_key)
    except FileNotFoundError:
        st.error(
            "❌ config.toml tidak ditemukan. Pastikan file ada di direktori yang sama.")
    except KeyError:
        st.error(
            "❌ Bagian [openai] atau 'api_key_openai' tidak ada di config.toml.")
    except Exception as e:
        st.error(f"❌ Gagal inisialisasi OpenAI API: {e}")
    st.stop()


def build_messages_for_multiple_csv(csv_data_list):
    """Membangun pesan (System & User) untuk OpenAI."""

    # 1. Menggabungkan Data CSV
    combined_csv_content = ""
    for item in csv_data_list:
        combined_csv_content += f"--- DATA KARYAWAN: {item['filename']} ---\n"
        combined_csv_content += item['content']
        combined_csv_content += "\n--- AKHIR DATA ---\n\n"

    # 2. System Prompt (Instruksi)
    system_instruction = """
    PERAN: Anda adalah seorang analis produktivitas dan manajer ahli.

    TUGAS ANDA:
    1.  Analisa data dari beberapa blok dokumen CSV yang diberikan oleh user. Setiap blok data mewakili satu karyawan.
    2.  Nama karyawan dapat diidentifikasi dari nama file ('DATA KARYAWAN: ...') atau dari kolom 'Nama' di dalam data.
    3.  Untuk setiap karyawan, berikan penilaian objektif berdasarkan 5 kriteria (skor 1-10 per kriteria).
    4.  Tentukan peringkat untuk setiap karyawan berdasarkan total skor.
    5.  Hitung "Workload Realization": Jumlah total 'Timebox' kerja untuk setiap karyawan.
    6.  OUTPUT HARUS JSON VALID.

    🎯 KRITERIA PENILAIAN (Skala 1-10):
    1.  Jumlah Jam Kerja (jumlah_jam)
    2.  Kualitas Hasil (kualitas_hasil)
    3.  Konsistensi & Keteraturan (keteraturan)
    4.  Kerapihan Pencatatan (kerapihan)
    5.  Kelengkapan Data (kelengkapan)

    FORMAT RESPONS JSON:
    {
        "workload_realization": [
            {"employee_name": "Nama A", "total_timebox": 15.5},
            {"employee_name": "Nama B", "total_timebox": 12.0}
        ],
        "employee_judgements": [
            {
                "employee_name": "Nama A",
                "scores": {"jumlah_jam": 9, "kualitas_hasil": 8, "keteraturan": 10, "kerapihan": 9, "kelengkapan": 8},
                "total": 44,
                "comment": "Komentar singkat.",
                "rank": 1
            }
        ],
        "top_performer_name": "Nama A",
        "overall_summary": "Ringkasan singkat."
    }
    """

    # 3. User Prompt (Data)
    user_content = f"""
    Berikut adalah gabungan data CSV dari beberapa karyawan yang perlu dianalisis:

    {combined_csv_content}

    Silakan berikan analisis JSON sesuai instruksi sistem.
    """

    return [
        {"role": "system", "content": system_instruction},
        {"role": "user", "content": user_content}
    ]


def get_analysis_for_multiple_files(uploaded_files):
    """Mengirim data ke OpenAI dan mem-parsing respons JSON."""
    if not uploaded_files:
        return None, "Mohon unggah minimal satu file CSV."

    try:
        csv_data_list = []
        for file in uploaded_files:
            filename = os.path.splitext(file.name)[0]
            content = file.getvalue().decode("utf-8")
            csv_data_list.append({"filename": filename, "content": content})

        messages = build_messages_for_multiple_csv(csv_data_list)
        client = init_openai()

        # Request ke OpenAI
        response = client.chat.completions.create(
            model="gpt-5.1",
            messages=messages,
            response_format={"type": "json_object"},
            temperature=0.2
        )

        raw_text = response.choices[0].message.content.strip()

        parsed_json = json.loads(raw_text)
        return parsed_json, None

    except json.JSONDecodeError as e:
        st.error(f"❌ Gagal mem-parsing JSON dari AI: {e}")
        return None, "Terjadi kesalahan format pada respons AI."
    except Exception as e:
        return None, f"❌ Terjadi kesalahan saat analisis AI: {e}"


# --- Tampilan Streamlit ---
st.set_page_config(
    layout="wide", page_title="Juri Produktivitas Karyawan (OpenAI)")

st.header("Juri Produktivitas Karyawan TEAM ACQ (OpenAI Version)")
st.info("Analisis produktivitas beberapa karyawan sekaligus menggunakan Model GPT-4o-mini. Unggah semua file CSV laporan kerja harian.")

uploaded_files = st.file_uploader(
    "Unggah File CSV (Satu File per Karyawan)",
    type=["csv"],
    accept_multiple_files=True
)

if uploaded_files:
    st.write(f"**Total File Terunggah:** {len(uploaded_files)}")
    with st.expander("Lihat Preview Data (File Pertama)"):
        try:
            df_preview = pd.read_csv(io.StringIO(
                uploaded_files[0].getvalue().decode('utf-8')))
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

            judgements = sorted(results.get(
                "employee_judgements", []), key=lambda x: x.get("rank", 999))

            for j in judgements:
                name = j.get("employee_name", "N/A")
                rank = j.get('rank', 'N/A')
                total_score = j.get('total', 'N/A')

                with st.container(border=True):
                    st.subheader(f"Peringkat #{rank}: {name}")

                    col1, col2 = st.columns([1, 2])
                    with col1:
                        st.metric(label="Total Skor",
                                  value=f"{total_score} / 50")
                        st.markdown("**Detail Skor:**")
                        st.json(j.get("scores", {}))

                    with col2:
                        st.markdown(f"**Komentar Juri:**")
                        st.info(j.get('comment', 'Tidak ada komentar.'))

            st.subheader("✨ Ringkasan Performa Terbaik")
            st.success(
                f"**Peraih Peringkat Teratas:** {results.get('top_performer_name', 'N/A')}")
            st.markdown(results.get("overall_summary", "Tidak ada ringkasan."))
