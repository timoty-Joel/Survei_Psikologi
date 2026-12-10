import os
import io
import json
import datetime
import random
import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection
from scoring_map import (
    BIDANG_OPTIONS,
    JABATAN_OPTIONS,
    SURVEY_QUESTIONS,
    DIMENSION_COLUMNS,
    CATEGORY_METADATA,
    SUBDIMENSIONS_BY_CATEGORY,
    SUBDIMENSION_COLUMNS,
    get_question_options,
    calculate_score,
    calculate_category_scores,
    calculate_subdimension_scores,
    compute_subdimensions_for_df,
    TRAP_QUESTIONS,
    validate_survey_response,
    compute_validity_for_df,
    get_default_survey_config,
    apply_survey_config,
    DASS42_OPTIONS,
    DASS42_QUESTIONS,
    DASS42_SUBSCALE_COLUMNS,
    calculate_dass42_scores,
    compute_dass42_for_df,
    MBTI_SECTIONS,
    calculate_mbti_scores
)

LOCAL_DATA_FILE = "data_survei.csv"
LOCAL_DASS42_FILE = "data_dass42.csv"
GSHEET_DASS42_WORKSHEET = "Data_DASS42"
LOCAL_MBTI_FILE = "data_mbti.csv"
GSHEET_MBTI_WORKSHEET = "Data_MBTI"
SURVEY_CONFIG_FILE = "survey_config.json"
GSHEET_CONFIG_WORKSHEET = "Konfigurasi_Survei"

def is_gsheets_configured():
    """Mengecek apakah kredensial gsheets telah terisi di st.secrets"""
    try:
        if "connections" in st.secrets and "gsheets" in st.secrets["connections"]:
            cfg = st.secrets["connections"]["gsheets"]
            if "spreadsheet" in cfg and "ID_SPREADSHEET_ANDA" not in cfg["spreadsheet"]:
                return True
    except Exception:
        pass
    return False

def get_gsheets_connection():
    """Menginisialisasi koneksi GSheets jika terkonfigurasi"""
    if is_gsheets_configured():
        try:
            return st.connection("gsheets", type=GSheetsConnection)
        except Exception as e:
            st.sidebar.warning(f"GSheets Connection Warning: {e}")
    return None

def generate_sample_data(num_samples=30):
    """
    Membuat data sampel realistis untuk pengujian dan demo dashboard awal
    sebelum responden sungguhan mengisi survei.
    """
    records = []
    genders = ["Laki-laki", "Perempuan"]
    age_groups = ["< 25 tahun", "25 - 34 tahun", "35 - 44 tahun", "45 - 54 tahun", "≥ 55 tahun"]
    tenures = ["< 1 tahun", "1 - 3 tahun", "4 - 10 tahun", "> 10 tahun"]
    positions = JABATAN_OPTIONS
    names = [
        "Responden A", "Responden B", "Responden C", "Responden D", "Responden E",
        "Responden F", "Responden G", "Responden H", "Responden I", "Responden J",
        "Responden K", "Responden L", "Responden M", "Responden N", "Responden O",
        "Responden P", "Responden Q", "Responden R", "Responden S", "Responden T",
        "Responden U", "Responden V", "Responden W", "Responden X", "Responden Y",
        "Responden Z", "Responden AA", "Responden AB", "Responden AC", "Responden AD"
    ]

    base_time = datetime.datetime.now() - datetime.timedelta(days=15)

    for i in range(num_samples):
        bidang = BIDANG_OPTIONS[i % len(BIDANG_OPTIONS)]
        created_time = base_time + datetime.timedelta(days=i * 0.5, hours=random.randint(1, 8))
        
        dummy_answers = {}
        # 5 dari 30 responden (i % 6 == 0) dibuat 'Tidak Valid' untuk demo pengujian
        is_sample_valid = (i % 6 != 0)
        last_4_answer = None
        for cat, qs in SURVEY_QUESTIONS.items():
            for q in qs:
                qid = q["id"]
                code = q["code"]
                opts = get_question_options(code)

                if qid in TRAP_QUESTIONS:
                    if is_sample_valid:
                        dummy_answers[qid] = TRAP_QUESTIONS[qid]
                    else:
                        wrong_opts = [o for o in opts if o != TRAP_QUESTIONS[qid]]
                        dummy_answers[qid] = random.choice(wrong_opts) if wrong_opts else opts[0]
                elif code == "4":
                    ans_4 = random.choice(opts) if opts else "Tidak sama sekali"
                    dummy_answers[qid] = ans_4
                    last_4_answer = ans_4
                elif code == "5M":
                    if last_4_answer == "Tidak sama sekali":
                        dummy_answers[qid] = "Tidak Ada"
                    else:
                        valid_5m = [o for o in opts if o != "Tidak Ada"]
                        picked = random.sample(valid_5m, k=random.randint(1, min(2, len(valid_5m)))) if valid_5m else ["Tidak Ada"]
                        dummy_answers[qid] = ", ".join(picked)
                elif code == "8":
                    dummy_answers[qid] = str(random.randint(6, 10))
                else:
                    dummy_answers[qid] = random.choice(opts) if opts else "-"

        cat_scores, overall_score = calculate_category_scores(dummy_answers)
        sub_scores = calculate_subdimension_scores(dummy_answers)
        is_valid, correct_trap, total_trap, _ = validate_survey_response(dummy_answers)

        record = {
            "ID_Responden": f"RSP-{i+1:04d}",
            "Waktu_Pengisian": created_time.strftime("%Y-%m-%d %H:%M:%S"),
            "Bidang": bidang,
            "Nama_Inisial": names[i % len(names)],
            "Jenis_Kelamin": random.choice(genders),
            "Rentang_Usia": random.choice(age_groups),
            "Masa_Kerja": random.choice(tenures),
            "Jabatan": random.choice(positions),
            "Riwayat_Penyakit": "Tidak",
            "Nama_Penyakit": "Tidak Ada",
            "Berat_Badan": random.randint(50, 90),
            "Tinggi_Badan": random.randint(150, 180),
            "Status_Pernikahan": random.choice(["Sudah menikah", "Belum menikah", "Cerai mati", "Cerai hidup"]),
            "Status_Validitas": "Valid" if is_valid else "Tidak Valid",
            "Skor_Validitas": f"{correct_trap}/{total_trap}" if total_trap > 0 else "Valid"
        }

        # Tambahkan skor per dimensi
        for cat, col_name in DIMENSION_COLUMNS.items():
            record[col_name] = cat_scores.get(cat, 50.0)
        record["Skor_Rata_Rata_Total"] = overall_score

        # Tambahkan skor per sub-dimensi
        for sub_name, col_name in SUBDIMENSION_COLUMNS.items():
            record[col_name] = sub_scores.get(sub_name, 50.0)

        # Tambahkan butir jawaban individual
        for qid, ans in dummy_answers.items():
            record[qid] = ans

        records.append(record)

    df_sample = pd.DataFrame(records)
    return df_sample

def load_data():
    """
    Membaca data survei dari Google Sheets jika tersedia,
    atau dari file CSV lokal. Jika keduanya belum ada data,
    akan membuat file data_survei.csv dengan sample data awal.
    """
    # 1. Coba dari GSheets jika terkonfigurasi
    conn = get_gsheets_connection()
    if conn is not None:
        try:
            df_gsheet = conn.read(worksheet="Data_Responden", ttl="0m")
            if df_gsheet is not None and not df_gsheet.empty:
                for col in DIMENSION_COLUMNS.values():
                    if col in df_gsheet.columns:
                        df_gsheet[col] = pd.to_numeric(df_gsheet[col], errors="coerce").fillna(0)
                if "Skor_Rata_Rata_Total" in df_gsheet.columns:
                    df_gsheet["Skor_Rata_Rata_Total"] = pd.to_numeric(df_gsheet["Skor_Rata_Rata_Total"], errors="coerce").fillna(0)
                
                df_gsheet = compute_subdimensions_for_df(df_gsheet)
                for col in SUBDIMENSION_COLUMNS.values():
                    if col in df_gsheet.columns:
                        df_gsheet[col] = pd.to_numeric(df_gsheet[col], errors="coerce").fillna(0)

                df_gsheet = compute_validity_for_df(df_gsheet)
                return df_gsheet, "Google Sheets"
        except Exception as e:
            st.sidebar.warning(f"Gagal membaca Google Sheets ({e}), beralih ke penyimpanan lokal.")

    # 2. Coba dari file CSV lokal
    if os.path.exists(LOCAL_DATA_FILE):
        try:
            df_local = pd.read_csv(LOCAL_DATA_FILE)
            if not df_local.empty:
                for col in DIMENSION_COLUMNS.values():
                    if col in df_local.columns:
                        df_local[col] = pd.to_numeric(df_local[col], errors="coerce").fillna(0)
                if "Skor_Rata_Rata_Total" in df_local.columns:
                    df_local["Skor_Rata_Rata_Total"] = pd.to_numeric(df_local["Skor_Rata_Rata_Total"], errors="coerce").fillna(0)
                
                df_local = compute_subdimensions_for_df(df_local)
                for col in SUBDIMENSION_COLUMNS.values():
                    if col in df_local.columns:
                        df_local[col] = pd.to_numeric(df_local[col], errors="coerce").fillna(0)

                df_local = compute_validity_for_df(df_local)
                return df_local, "File Lokal (data_survei.csv)"
        except Exception:
            pass

    # 3. Jika file lokal belum ada, inisialisasi dengan sample data realistis
    sample_df = generate_sample_data(num_samples=30)
    sample_df.to_csv(LOCAL_DATA_FILE, index=False)
    return sample_df, "Sample Awal (data_survei.csv)"

def save_survey_response(biodata, answers):
    """
    Menyimpan respons responden ke file lokal dan Google Sheets jika aktif.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    id_resp = f"RSP-{random.randint(1000, 9999)}"

    # Hitung skor per kategori
    cat_scores, overall_avg = calculate_category_scores(answers)

    # Hitung skor per sub-dimensi
    sub_scores = calculate_subdimension_scores(answers)

    # Validasi respon
    is_valid, correct_trap, total_trap, failed_traps = validate_survey_response(answers)

    # Susun dict rekaman data lengkap
    record = {
        "ID_Responden": id_resp,
        "Waktu_Pengisian": timestamp,
        "Bidang": biodata.get("bidang", ""),
        "Nama_Inisial": biodata.get("nama", "Anonim"),
        "Jenis_Kelamin": biodata.get("gender", ""),
        "Rentang_Usia": biodata.get("usia", ""),
        "Masa_Kerja": biodata.get("masa_kerja", ""),
        "Jabatan": biodata.get("jabatan", ""),
        "Riwayat_Penyakit": biodata.get("riwayat_penyakit", "Tidak"),
        "Nama_Penyakit": biodata.get("nama_penyakit", "-"),
        "Berat_Badan": biodata.get("berat_badan", 0),
        "Tinggi_Badan": biodata.get("tinggi_badan", 0),
        "Status_Pernikahan": biodata.get("status_perkawinan", "-"),
        "Status_Validitas": "Valid" if is_valid else "Tidak Valid",
        "Skor_Validitas": f"{correct_trap}/{total_trap}" if total_trap > 0 else "Valid"
    }

    # Skor dimensi
    for cat, col_name in DIMENSION_COLUMNS.items():
        record[col_name] = cat_scores.get(cat, 0.0)
    record["Skor_Rata_Rata_Total"] = overall_avg

    # Skor sub-dimensi
    for sub_name, col_name in SUBDIMENSION_COLUMNS.items():
        record[col_name] = sub_scores.get(sub_name, 0.0)

    # Jawaban individual per butir pertanyaan
    for cat, qs in SURVEY_QUESTIONS.items():
        for q in qs:
            qid = q["id"]
            val = answers.get(qid, "")
            if isinstance(val, list):
                val = ", ".join(str(x) for x in val)
            record[qid] = val

    df_new_row = pd.DataFrame([record])

    # 1. Simpan ke CSV lokal
    try:
        if os.path.exists(LOCAL_DATA_FILE):
            df_existing = pd.read_csv(LOCAL_DATA_FILE)
            df_updated = pd.concat([df_existing, df_new_row], ignore_index=True)
        else:
            df_updated = df_new_row
        df_updated.to_csv(LOCAL_DATA_FILE, index=False)
        local_saved = True
    except Exception as e:
        local_saved = False
        print(f"Error saving to local CSV: {e}")

    # 2. Simpan ke Google Sheets jika terkonfigurasi
    gsheet_saved = False
    conn = get_gsheets_connection()
    if conn is not None:
        try:
            try:
                existing_gsheet = conn.read(worksheet="Data_Responden", ttl="0m")
                if existing_gsheet is not None and not existing_gsheet.empty:
                    updated_gsheet = pd.concat([existing_gsheet, df_new_row], ignore_index=True)
                else:
                    updated_gsheet = df_new_row
            except Exception:
                updated_gsheet = df_new_row

            conn.update(worksheet="Data_Responden", data=updated_gsheet)
            gsheet_saved = True
        except Exception as e:
            print(f"Error saving to Google Sheets: {e}")

    return {
        "success": local_saved or gsheet_saved,
        "local_saved": local_saved,
        "gsheet_saved": gsheet_saved,
        "is_valid": is_valid,
        "skor_validitas": f"{correct_trap}/{total_trap}" if total_trap > 0 else "Valid",
        "failed_traps": failed_traps,
        "cat_scores": cat_scores,
        "sub_scores": sub_scores,
        "overall_score": overall_avg,
        "id_responden": id_resp
    }

def convert_df_to_excel(df):
    """Mengonversi DataFrame ke file binary Excel bytes untuk tombol download"""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Survei_ErgoPsiko')
    processed_data = output.getvalue()
    return processed_data

def load_survey_config():
    """
    Memuat konfigurasi dinamis survei (pertanyaan, judul dimensi, sub-dimensi)
    dari Google Sheets (worksheet Konfigurasi_Survei) jika tersedia,
    atau dari file lokal survey_config.json, lalu menerapkannya ke scoring_map.
    """
    # 1. Coba baca dari Google Sheets jika terkonfigurasi
    conn = get_gsheets_connection()
    if conn is not None:
        try:
            df_cfg = conn.read(worksheet=GSHEET_CONFIG_WORKSHEET, ttl="0m")
            if df_cfg is not None and not df_cfg.empty and "config_json" in df_cfg.columns:
                raw_json = str(df_cfg["config_json"].iloc[0]).strip()
                if raw_json:
                    cfg = json.loads(raw_json)
                    apply_survey_config(cfg)
                    return cfg, "Google Sheets (Konfigurasi_Survei)"
        except Exception:
            pass

    # 2. Coba baca dari file JSON lokal
    if os.path.exists(SURVEY_CONFIG_FILE):
        try:
            with open(SURVEY_CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            if isinstance(cfg, dict):
                apply_survey_config(cfg)
                return cfg, f"File Lokal ({SURVEY_CONFIG_FILE})"
        except Exception:
            pass

    # 3. Fallback ke konfigurasi bawaan
    default_cfg = get_default_survey_config()
    apply_survey_config(default_cfg)
    return default_cfg, "Default Bawaan (scoring_map.py)"

def save_survey_config(config):
    """
    Menyimpan konfigurasi survei hasil edit admin ke file lokal survey_config.json
    dan Google Sheets (worksheet Konfigurasi_Survei) jika aktif, lalu menerapkannya langsung.
    """
    apply_survey_config(config)

    local_saved = False
    try:
        with open(SURVEY_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        local_saved = True
    except Exception as e:
        print(f"Error saving survey config to local JSON: {e}")

    gsheet_saved = False
    conn = get_gsheets_connection()
    if conn is not None:
        try:
            payload = pd.DataFrame([{
                "updated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "config_json": json.dumps(config, ensure_ascii=False)
            }])
            conn.update(worksheet=GSHEET_CONFIG_WORKSHEET, data=payload)
            gsheet_saved = True
        except Exception as e:
            print(f"Error saving survey config to Google Sheets: {e}")

    return {
        "success": local_saved or gsheet_saved,
        "local_saved": local_saved,
        "gsheet_saved": gsheet_saved
    }

def reset_survey_config():
    """Mengembalikan konfigurasi survei ke default bawaan scoring_map.py."""
    default_cfg = get_default_survey_config()
    apply_survey_config(default_cfg)

    if os.path.exists(SURVEY_CONFIG_FILE):
        try:
            os.remove(SURVEY_CONFIG_FILE)
        except Exception:
            pass

    gsheet_saved = False
    conn = get_gsheets_connection()
    if conn is not None:
        try:
            payload = pd.DataFrame([{
                "updated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "config_json": json.dumps(default_cfg, ensure_ascii=False)
            }])
            conn.update(worksheet=GSHEET_CONFIG_WORKSHEET, data=payload)
            gsheet_saved = True
        except Exception as e:
            print(f"Error resetting survey config in Google Sheets: {e}")

    return {"success": True, "gsheet_saved": gsheet_saved}


# =====================================================================
# MANAJEMEN DATA KUESIONER 2: DASS-42
# =====================================================================
def generate_sample_dass42_data(num_samples=30):
    """Membuat data sampel DASS-42 realistis untuk pengujian awal dashboard DASS-42."""
    records = []
    genders = ["Laki-laki", "Perempuan"]
    age_groups = ["< 25 tahun", "25 - 34 tahun", "35 - 44 tahun", "45 - 54 tahun", "≥ 55 tahun"]
    tenures = ["< 1 tahun", "1 - 3 tahun", "4 - 10 tahun", "> 10 tahun"]
    positions = JABATAN_OPTIONS
    names = [
        "Responden A", "Responden B", "Responden C", "Responden D", "Responden E",
        "Responden F", "Responden G", "Responden H", "Responden I", "Responden J",
        "Responden K", "Responden L", "Responden M", "Responden N", "Responden O",
        "Responden P", "Responden Q", "Responden R", "Responden S", "Responden T",
        "Responden U", "Responden V", "Responden W", "Responden X", "Responden Y",
        "Responden Z", "Responden AA", "Responden AB", "Responden AC", "Responden AD"
    ]
    base_time = datetime.datetime.now() - datetime.timedelta(days=15)

    for i in range(num_samples):
        bidang = BIDANG_OPTIONS[i % len(BIDANG_OPTIONS)]
        created_time = base_time + datetime.timedelta(days=i * 0.5, hours=random.randint(1, 8))

        # Variasikan bobot peluang jawaban agar distribusi tingkat keparahan realistis
        profile_weights = [
            [0.55, 0.30, 0.10, 0.05],
            [0.30, 0.40, 0.20, 0.10],
            [0.15, 0.30, 0.35, 0.20],
        ][i % 3]

        dummy_answers = {}
        for q in DASS42_QUESTIONS:
            dummy_answers[q["id"]] = random.choices(DASS42_OPTIONS, weights=profile_weights, k=1)[0]

        sub_scores, total_score, sevs = calculate_dass42_scores(dummy_answers)

        record = {
            "ID_Responden": f"DASS-{i+1:04d}",
            "Waktu_Pengisian": created_time.strftime("%Y-%m-%d %H:%M:%S"),
            "Bidang": bidang,
            "Nama_Inisial": names[i % len(names)],
            "Jenis_Kelamin": random.choice(genders),
            "Rentang_Usia": random.choice(age_groups),
            "Masa_Kerja": random.choice(tenures),
            "Jabatan": random.choice(positions),
            "Skor_DASS42_Depresi": sub_scores["Depresi"],
            "Skor_DASS42_Kecemasan": sub_scores["Kecemasan"],
            "Skor_DASS42_Stress": sub_scores["Stress"],
            "Total_Skor_DASS42": total_score,
            "Tingkat_Depresi": sevs["Depresi"],
            "Tingkat_Kecemasan": sevs["Kecemasan"],
            "Tingkat_Stress": sevs["Stress"],
        }
        for qid, ans in dummy_answers.items():
            record[qid] = ans
        records.append(record)

    return pd.DataFrame(records)

def load_dass42_data():
    """
    Membaca data survei DASS-42 dari Google Sheets (Data_DASS42) jika tersedia,
    atau dari file lokal data_dass42.csv.
    """
    conn = get_gsheets_connection()
    if conn is not None:
        try:
            df_gsheet = conn.read(worksheet=GSHEET_DASS42_WORKSHEET, ttl="0m")
            if df_gsheet is not None and not df_gsheet.empty:
                df_gsheet = compute_dass42_for_df(df_gsheet)
                return df_gsheet, f"Google Sheets ({GSHEET_DASS42_WORKSHEET})"
        except Exception:
            pass

    if os.path.exists(LOCAL_DASS42_FILE):
        try:
            df_local = pd.read_csv(LOCAL_DASS42_FILE)
            if not df_local.empty:
                df_local = compute_dass42_for_df(df_local)
                return df_local, f"File Lokal ({LOCAL_DASS42_FILE})"
        except Exception:
            pass

    sample_df = generate_sample_dass42_data(num_samples=30)
    sample_df.to_csv(LOCAL_DASS42_FILE, index=False)
    return sample_df, f"Sample Awal ({LOCAL_DASS42_FILE})"

def save_dass42_response(biodata, answers_dass42):
    """Menyimpan respons responden DASS-42 ke file lokal data_dass42.csv dan Google Sheets jika aktif."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    id_resp = f"DASS-{random.randint(1000, 9999)}"

    sub_scores, total_score, sevs = calculate_dass42_scores(answers_dass42)

    record = {
        "ID_Responden": id_resp,
        "Waktu_Pengisian": timestamp,
        "Bidang": biodata.get("bidang", ""),
        "Nama_Inisial": biodata.get("nama", "Anonim"),
        "Jenis_Kelamin": biodata.get("gender", ""),
        "Rentang_Usia": biodata.get("usia", ""),
        "Masa_Kerja": biodata.get("masa_kerja", ""),
        "Jabatan": biodata.get("jabatan", ""),
        "Riwayat_Penyakit": biodata.get("riwayat_penyakit", "Tidak"),
        "Nama_Penyakit": biodata.get("nama_penyakit", "-"),
        "Berat_Badan": biodata.get("berat_badan", 0),
        "Tinggi_Badan": biodata.get("tinggi_badan", 0),
        "Status_Pernikahan": biodata.get("status_perkawinan", "-"),
        "Skor_DASS42_Depresi": sub_scores["Depresi"],
        "Skor_DASS42_Kecemasan": sub_scores["Kecemasan"],
        "Skor_DASS42_Stress": sub_scores["Stress"],
        "Total_Skor_DASS42": total_score,
        "Tingkat_Depresi": sevs["Depresi"],
        "Tingkat_Kecemasan": sevs["Kecemasan"],
        "Tingkat_Stress": sevs["Stress"],
    }
    for q in DASS42_QUESTIONS:
        qid = q["id"]
        record[qid] = answers_dass42.get(qid, "")

    df_new_row = pd.DataFrame([record])

    local_saved = False
    try:
        if os.path.exists(LOCAL_DASS42_FILE):
            df_existing = pd.read_csv(LOCAL_DASS42_FILE)
            df_updated = pd.concat([df_existing, df_new_row], ignore_index=True)
        else:
            df_updated = df_new_row
        df_updated.to_csv(LOCAL_DASS42_FILE, index=False)
        local_saved = True
    except Exception as e:
        print(f"Error saving DASS-42 to local CSV: {e}")

    gsheet_saved = False
    conn = get_gsheets_connection()
    if conn is not None:
        try:
            try:
                existing_gsheet = conn.read(worksheet=GSHEET_DASS42_WORKSHEET, ttl="0m")
                if existing_gsheet is not None and not existing_gsheet.empty:
                    updated_gsheet = pd.concat([existing_gsheet, df_new_row], ignore_index=True)
                else:
                    updated_gsheet = df_new_row
            except Exception:
                updated_gsheet = df_new_row

            conn.update(worksheet=GSHEET_DASS42_WORKSHEET, data=updated_gsheet)
            gsheet_saved = True
        except Exception as e:
            print(f"Error saving DASS-42 to Google Sheets: {e}")

    return {
        "success": local_saved or gsheet_saved,
        "local_saved": local_saved,
        "gsheet_saved": gsheet_saved,
        "id_responden": id_resp,
        "sub_scores": sub_scores,
        "total_score": total_score,
        "severities": sevs,
    }


# =====================================================================
# MANAJEMEN DATA KUESIONER 3: MBTI (SIMPAN KE CSV & GOOGLE SHEETS)
# =====================================================================
def save_mbti_response(biodata, answers_mbti):
    """
    Menyimpan respons responden MBTI beserta tipe 4 huruf, skor tiap kutub,
    dan catatan ringkasan (note) ke file lokal data_mbti.csv dan Google Sheets (Data_MBTI).
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    id_resp = f"MBTI-{random.randint(1000, 9999)}"

    mbti_type, counts, summary_note = calculate_mbti_scores(answers_mbti)

    record = {
        "ID_Responden": id_resp,
        "Waktu_Pengisian": timestamp,
        "Bidang": biodata.get("bidang", ""),
        "Nama_Inisial": biodata.get("nama", "Anonim"),
        "Jenis_Kelamin": biodata.get("gender", ""),
        "Rentang_Usia": biodata.get("usia", ""),
        "Masa_Kerja": biodata.get("masa_kerja", ""),
        "Jabatan": biodata.get("jabatan", ""),
        "Riwayat_Penyakit": biodata.get("riwayat_penyakit", "Tidak"),
        "Nama_Penyakit": biodata.get("nama_penyakit", "-"),
        "Berat_Badan": biodata.get("berat_badan", 0),
        "Tinggi_Badan": biodata.get("tinggi_badan", 0),
        "Status_Pernikahan": biodata.get("status_perkawinan", "-"),
        "Tipe_MBTI": mbti_type,
        "Skor_E": counts["E"],
        "Skor_I": counts["I"],
        "Skor_S": counts["S"],
        "Skor_N": counts["N"],
        "Skor_T": counts["T"],
        "Skor_F": counts["F"],
        "Skor_J": counts["J"],
        "Skor_P": counts["P"],
        "Ringkasan_Note_MBTI": summary_note,
    }

    for sec in MBTI_SECTIONS:
        for item in sec["items"]:
            qid = item["id"]
            record[qid] = answers_mbti.get(qid, "")

    df_new_row = pd.DataFrame([record])

    local_saved = False
    try:
        if os.path.exists(LOCAL_MBTI_FILE):
            df_existing = pd.read_csv(LOCAL_MBTI_FILE)
            df_updated = pd.concat([df_existing, df_new_row], ignore_index=True)
        else:
            df_updated = df_new_row
        df_updated.to_csv(LOCAL_MBTI_FILE, index=False)
        local_saved = True
    except Exception as e:
        print(f"Error saving MBTI to local CSV: {e}")

    gsheet_saved = False
    conn = get_gsheets_connection()
    if conn is not None:
        try:
            try:
                existing_gsheet = conn.read(worksheet=GSHEET_MBTI_WORKSHEET, ttl="0m")
                if existing_gsheet is not None and not existing_gsheet.empty:
                    updated_gsheet = pd.concat([existing_gsheet, df_new_row], ignore_index=True)
                else:
                    updated_gsheet = df_new_row
            except Exception:
                updated_gsheet = df_new_row

            conn.update(worksheet=GSHEET_MBTI_WORKSHEET, data=updated_gsheet)
            gsheet_saved = True
        except Exception as e:
            print(f"Error saving MBTI to Google Sheets: {e}")

    return {
        "success": local_saved or gsheet_saved,
        "local_saved": local_saved,
        "gsheet_saved": gsheet_saved,
        "id_responden": id_resp,
        "mbti_type": mbti_type,
        "counts": counts,
        "summary_note": summary_note,
    }
