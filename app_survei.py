import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

from scoring_map import (
    BIDANG_OPTIONS,
    JABATAN_OPTIONS,
    SURVEY_QUESTIONS,
    CATEGORY_METADATA,
    DIMENSION_COLUMNS,
    SUBDIMENSIONS_BY_CATEGORY,
    SUBDIMENSION_COLUMNS,
    get_question_options,
    calculate_score,
    calculate_category_scores,
    calculate_subdimension_scores,
    SUBDIMENSION_POLARITY,
    get_score_level,
    get_subdimension_status,
    SUBDIMENSION_LABELS,
    SCORING_MAP,
    PILIHAN_5M,
    VALID_RESPONSE_CODES,
    get_current_survey_config,
    get_subdimension_display_name,
    DASS42_OPTIONS,
    DASS42_QUESTIONS,
    DASS42_SUBSCALE_COLUMNS,
    DASS42_SEVERITY_ORDER,
    get_dass42_severity,
    MBTI_SECTIONS,
    MBTI_DIMENSION_NOTES
)

from scoring_map import MBTI_SECTIONS

from data_manager import (
    load_data,
    save_survey_response,
    is_gsheets_configured,
    convert_df_to_excel,
    LOCAL_DATA_FILE,
    LOCAL_DASS42_FILE,
    SURVEY_CONFIG_FILE,
    load_survey_config,
    save_survey_config,
    reset_survey_config,
    load_dass42_data,
    save_dass42_response,
    save_mbti_response
)

# Muat konfigurasi survei dinamis (pertanyaan, judul dimensi, dan sub-dimensi)
_, config_source_info = load_survey_config()

# =====================================================================
# 1. KONFIGURASI HALAMAN & TEMA CSS
# =====================================================================
st.set_page_config(
    page_title="Survei Psikologi Kerja",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS untuk tampilan modern, elegan, dan profesional
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Hides the "Created by..." profile container and avatar */
    div[class*="_profileContainer_"],
    div[class*="_profilePreview_"],
    div[class*="viewerBadge_container"],
    a[href*="github.com/timoty-joel"],
    footer,
    #MainMenu {
        display: none !important;
        visibility: hidden !important;
    }
    
    /* Header Card */
    .hero-banner {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 50%, #0d9488 100%);
        color: white;
        padding: 28px 32px;
        border-radius: 16px;
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.3);
    }
    .hero-banner h1 {
        color: #ffffff;
        font-size: 26px;
        font-weight: 700;
        margin: 0 0 8px 0;
    }
    .hero-banner p {
        color: #cbd5e1;
        font-size: 14px;
        margin: 0;
    }

    /* Metric Card Modern */
    .metric-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.08);
    }
    .metric-title {
        font-size: 12px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: #64748b;
        margin-bottom: 6px;
    }
    .metric-value {
        font-size: 26px;
        font-weight: 700;
        color: #0f172a;
    }
    .metric-subtitle {
        font-size: 12px;
        color: #94a3b8;
        margin-top: 4px;
    }

    /* Hook Cards & Executive Summary */
    div[data-testid="stVerticalBlockBorderWrapper"] > div {
        border-radius: 14px !important;
        background: #ffffff !important;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04) !important;
        transition: all 0.25s ease !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover > div {
        border-color: #3b82f6 !important;
        box-shadow: 0 10px 22px rgba(59, 130, 246, 0.1) !important;
        transform: translateY(-2px) !important;
    }

    .hook-container {
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        background: #ffffff;
        border: 1.5px solid #e2e8f0;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
        margin-bottom: 8px;
        min-height: 215px;
        transition: all 0.25s ease;
    }
    .hook-container:hover {
        border-color: #3b82f6;
        box-shadow: 0 10px 22px rgba(59, 130, 246, 0.1);
        transform: translateY(-2px);
    }
    .hook-tag {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 10.5px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 8px;
    }
    .hook-tag-blue { background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; }
    .hook-tag-green { background: #ecfdf5; color: #047857; border: 1px solid #a7f3d0; }
    .hook-tag-red { background: #fef2f2; color: #b91c1c; border: 1px solid #fecaca; }
    .hook-tag-yellow { background: #fffbeb; color: #b45309; border: 1px solid #fde68a; }
    .hook-tag-purple { background: #f5f3ff; color: #6d28d9; border: 1px solid #ddd6fe; }

    .hook-val {
        font-size: 25px;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.15;
        margin-bottom: 4px;
    }
    .hook-title {
        font-size: 14px;
        font-weight: 700;
        color: #1e3a8a;
        margin-bottom: 4px;
        line-height: 1.3;
    }
    .hook-text {
        font-size: 12px;
        color: #64748b;
        line-height: 1.45;
        margin-bottom: 4px;
    }

    /* Question Card - Default / Belum Dijawab */
    .question-card {
        background: #ffffff;
        border: 1.5px solid #e2e8f0;
        border-left: 5px solid #cbd5e1;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 14px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
        transition: all 0.25s ease-in-out;
    }
    
    /* Question Card - Sudah Dijawab (Highlight Biru Terang) */
    .question-card.answered {
        background: #f0f7ff;
        background: linear-gradient(135deg, #f0f7ff 0%, #e0f2fe 100%);
        border: 1.5px solid #93c5fd;
        border-left: 5px solid #2563eb;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.09);
    }

    .question-text {
        font-size: 14.5px;
        font-weight: 600;
        color: #1e293b;
        margin-bottom: 6px;
        line-height: 1.5;
    }

    .question-id-badge {
        display: inline-block;
        background: #e0f2fe;
        color: #0369a1;
        font-size: 11px;
        font-weight: 700;
        padding: 2px 8px;
        border-radius: 6px;
    }

    .question-card.answered .question-id-badge {
        background: #2563eb;
        color: #ffffff;
    }

    .status-badge-unanswered {
        display: inline-block;
        background: #f8fafc;
        color: #94a3b8;
        font-size: 11px;
        font-weight: 600;
        padding: 2px 10px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    .status-badge-answered {
        display: inline-block;
        background: #dbeafe;
        color: #1d4ed8;
        font-size: 11px;
        font-weight: 700;
        padding: 2px 10px;
        border-radius: 12px;
        border: 1px solid #bfdbfe;
    }

    /* Step Badge */
    .step-pill {
        display: inline-block;
        background: #f1f5f9;
        border: 1px solid #cbd5e1;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
        color: #334155;
        margin-right: 6px;
        margin-bottom: 8px;
    }
    .step-pill.active {
        background: #2563eb;
        color: #ffffff;
        border-color: #2563eb;
    }

    /* Status Badges */
    .badge-success {
        background-color: #dcfce7;
        color: #15803d;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
    }
    .badge-warning {
        background-color: #fef3c7;
        color: #b45309;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# 2. KONFIGURASI KODE AKSES ADMIN & SESSION STATE
DEFAULT_ADMIN_CODE = "ADMIN2026"
try:
    ADMIN_ACCESS_CODE = str(st.secrets.get("ADMIN_CODE", DEFAULT_ADMIN_CODE)).strip()
except Exception:
    ADMIN_ACCESS_CODE = DEFAULT_ADMIN_CODE

if "is_admin" not in st.session_state:
    st.session_state["is_admin"] = False

if "active_menu" not in st.session_state:
    st.session_state["active_menu"] = "📝 Form Survei"

# Dukungan akses langsung via query parameter (?code=... atau ?admin=...)
try:
    qp = st.query_params
    url_code = qp.get("code") or qp.get("admin")
    if url_code and str(url_code).strip() == ADMIN_ACCESS_CODE:
        st.session_state["is_admin"] = True
except Exception:
    pass

if "selected_questionnaire" not in st.session_state:
    st.session_state["selected_questionnaire"] = None

if "consent_given" not in st.session_state:
    st.session_state["consent_given"] = False

if "step" not in st.session_state:
    st.session_state["step"] = 0

if "biodata" not in st.session_state:
    st.session_state["biodata"] = {
        "bidang": "",
        "nama": "",
        "gender": "",
        "usia": "",
        "masa_kerja": "",
        "jabatan": "",
        "riwayat_penyakit": "",
        "nama_penyakit": "-",
        "berat_badan": None,
        "tinggi_badan": None,
        "status_perkawinan": ""
    }

if "answers" not in st.session_state:
    st.session_state["answers"] = {}

if "answers_dass42" not in st.session_state:
    st.session_state["answers_dass42"] = {}

if "answers_mbti" not in st.session_state:
    st.session_state["answers_mbti"] = {}

if "submission_result" not in st.session_state:
    st.session_state["submission_result"] = None

# 3. SIDEBAR NAVIGATION & KONTROL AKSES
with st.sidebar:
    st.markdown("### 🧠 Psikologi Kerja")
    st.markdown("<p style='font-size:12px; color:#64748b; margin-top:-10px;'>Sistem Pemetaan Faktor Psikososial dan Skrining Kesehatan Mental</p>", unsafe_allow_html=True)
    st.divider()

    if st.session_state["is_admin"]:
        # --- TAMPILAN KHUSUS ADMIN ---
        st.markdown("<span class='badge-success' style='display:inline-block; margin-bottom:12px;'>👨‍💼 Mode Administrator</span>", unsafe_allow_html=True)
        
        admin_options = ["📊 Dashboard Hasil Survei", "📝 Form Survei", "🛠️ Kelola Pertanyaan", "⚙️ Konfigurasi Spreadsheet"]
        current_idx = admin_options.index(st.session_state["active_menu"]) if st.session_state["active_menu"] in admin_options else 0
        
        menu = st.radio(
            "Pilih Halaman:",
            options=admin_options,
            index=current_idx
        )
        st.session_state["active_menu"] = menu

        st.divider()
        
        # Status Penyimpanan (Hanya terlihat oleh Admin)
        gsheet_active = is_gsheets_configured()
        if gsheet_active:
            st.markdown("**Status Penyimpanan:**")
            st.markdown("<span class='badge-success'>🟢 Google Sheets Aktif</span>", unsafe_allow_html=True)
        else:
            st.markdown("**Status Penyimpanan:**")
            st.markdown("<span class='badge-warning'>🟡 File Lokal (data_survei.csv)</span>", unsafe_allow_html=True)
            st.caption("Google Sheets belum diatur di secrets.toml. Data tersimpan di file lokal.")

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        if st.button("🚪 Logout Admin", use_container_width=True):
            st.session_state["is_admin"] = False
            st.session_state["active_menu"] = "📝 Form Survei"
            st.rerun()

    else:
        # --- TAMPILAN UNTUK RESPONDEN BIASA ---
        menu = "📝 Form Survei"
        st.session_state["active_menu"] = "📝 Form Survei"

        st.markdown("""
        **📋 Informasi Pengisian:**
        - Jawab setiap butir pernyataan secara jujur sesuai pengalaman kerja Anda.
        - Identitas diri bersifat **rahasia / anonim**.
        - Estimasi waktu: **10 - 20 menit**.
        """)
        
        st.markdown("<div style='height: 100px;'></div>", unsafe_allow_html=True)
        st.divider()
        
        # Area Login Akses Admin
        with st.expander("🔐 Akses Admin (Dashboard)"):
            st.caption("Halaman dashboard dan konfigurasi dilindungi kode akses administrator.")
            sidebar_code = st.text_input("Kode Akses Admin:", type="password", key="sidebar_admin_code_input")
            if st.button("Buka Dashboard", use_container_width=True, type="primary"):
                if sidebar_code.strip() == ADMIN_ACCESS_CODE:
                    st.session_state["is_admin"] = True
                    st.session_state["active_menu"] = "📊 Dashboard Hasil Survei"
                    st.success("Kode benar! Membuka dashboard...")
                    st.rerun()
                else:
                    st.error("❌ Kode akses salah.")

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    st.caption("Versi 1.2.0 | Standar Evaluasi K3 & Psikososial Kerja")

# =====================================================================
# KONSTANTA & HELPER VISUALISASI DASHBOARD
# =====================================================================
BIDANG_COLOR_MAP = {
    "Keselamatan Kerja": "#ef4444",
    "Kesehatan Kerja": "#10b981",
    "Ergonomi & Psikologi": "#3b82f6",
    "Psikologi": "#3b82f6",
    "Hiegene Industri dan Bahan Berbahaya": "#f59e0b",
    "Tata Usaha": "#8b5cf6"
}

def collect_subdimension_items_from_df(df_scope, selected_categories):
    """Mengumpulkan daftar skor dan kategori risiko sub-dimensi dari dataframe."""
    chart_items = []
    tbl_rows = []
    idx = 0
    for cat_key in selected_categories:
        subs = SUBDIMENSIONS_BY_CATEGORY.get(cat_key, [])
        cat_short = CATEGORY_METADATA.get(cat_key, {}).get("short", cat_key)
        for s_name in subs:
            idx += 1
            col_s = SUBDIMENSION_COLUMNS.get(s_name)
            if col_s and col_s in df_scope.columns:
                s_series = pd.to_numeric(df_scope[col_s], errors="coerce").dropna()
                avg_val = round(s_series.mean(), 1) if not s_series.empty else 0.0
            else:
                avg_val = 0.0

            label_info = SUBDIMENSION_LABELS.get(s_name, {"en": s_name, "id": s_name})
            full_label = f"{label_info['en']} ({label_info['id']})"
            display_label = f"[{cat_short}] {full_label}" if len(selected_categories) > 1 else full_label
            level = get_score_level(avg_val)
            polarity = SUBDIMENSION_POLARITY.get(s_name, "Favorable")
            _, status_text, color = get_subdimension_status(s_name, avg_val)

            chart_items.append({
                "name": display_label,
                "raw_name": s_name,
                "score": avg_val,
                "level": level,
                "polarity": polarity,
                "status": status_text,
                "color": color
            })
            row_dict = {
                "No": idx,
                "Sub-Bidang": full_label,
                "Sifat": polarity,
                "Skor": avg_val,
                "Kategori": level,
                "Status Risiko": status_text
            }
            if len(selected_categories) > 1:
                row_dict = {"No": idx, "Dimensi": cat_short, **{k: v for k, v in row_dict.items() if k != "No"}}
            tbl_rows.append(row_dict)
    return chart_items, tbl_rows

def build_subdimension_hbar_chart(items, title_text, xaxis_title="Skor Rata-Rata Sub-Bidang (0 - 100)"):
    """
    Membangun barchart horizontal Plotly untuk sub-dimensi.
    - Favorable: Hijau dengan lowered opacity (rgba(34, 197, 94, 0.45))
    - Unfavorable: Merah dengan lowered opacity (rgba(239, 68, 68, 0.45))
    - Batas bar: Bold berwarna abu-abu gelap (#334155, width 2)
    - Garis batas kategori: Bold solid abu-abu gelap (#334155, width 2.5) pada 33.33 & 66.67
    """
    y_labels = [item["name"] for item in items]
    scores = [item["score"] for item in items]
    
    bar_colors = [
        "rgba(34, 197, 94, 0.45)" if item.get("polarity", "Favorable") == "Favorable" else "rgba(239, 68, 68, 0.45)"
        for item in items
    ]
    texts = [f" <b>{item['score']:.1f}</b> ({item['level']})" for item in items]
    customdata = [[item["level"], item["polarity"], item["status"]] for item in items]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=y_labels,
        x=scores,
        orientation="h",
        marker=dict(
            color=bar_colors,
            line=dict(color="#334155", width=2)
        ),
        text=texts,
        textposition="outside",
        cliponaxis=False,
        customdata=customdata,
        hovertemplate="<b>%{y}</b><br>Skor Rata-Rata: <b>%{x:.1f}</b> / 100<br>Sifat: <b>%{customdata[1]}</b><br>Kategori: <b>%{customdata[0]}</b><br>Status Risiko: %{customdata[2]}<extra></extra>"
    ))

    fig.add_vline(
        x=33.33, line_dash="solid", line_color="#334155", line_width=2.5,
        annotation_text="<b>Batas Rendah (33.33)</b>", annotation_position="top right",
        annotation_font=dict(size=10.5, color="#1e293b")
    )
    fig.add_vline(
        x=66.67, line_dash="solid", line_color="#334155", line_width=2.5,
        annotation_text="<b>Batas Tinggi (66.67)</b>", annotation_position="top right",
        annotation_font=dict(size=10.5, color="#1e293b")
    )

    row_height = 42 if len(y_labels) > 15 else 58
    fig.update_layout(
        title=dict(
            text=f"{title_text}<br><span style='font-size:12px;color:#475569;font-weight:normal;'>🟢 <b>Favorable</b> (Aspek Positif - Hijau) | 🔴 <b>Unfavorable</b> (Beban/Stres - Merah) | ➖ <b>Batas Kategori (33.33 & 66.67)</b>: Abu-Abu Gelap</span>",
            font=dict(size=14, color="#0f172a")
        ),
        xaxis=dict(
            range=[0, 115],
            title=xaxis_title,
            tickvals=[0, 20, 33.33, 50, 66.67, 80, 100],
            gridcolor="#f1f5f9"
        ),
        yaxis=dict(
            title="",
            autorange="reversed",
            tickfont=dict(size=12, color="#1e293b")
        ),
        height=max(360, len(y_labels) * row_height),
        margin=dict(l=20, r=40, t=75, b=40),
        plot_bgcolor="white",
        paper_bgcolor="white"
    )
    return fig

# =====================================================================
# MODAL POP-UP DIALOGS UNTUK HALAMAN HOOK (@st.dialog) + CROSS-FILTERING
# =====================================================================
categories_list = list(SURVEY_QUESTIONS.keys())

def _extract_selected_x(chart_event):
    """Mengekstrak nilai sumbu X (misal nama Bidang / Dimensi / Gender) dari bar yang diklik pada Plotly chart."""
    if not chart_event:
        return None
    try:
        sel = chart_event.get("selection", {}) if isinstance(chart_event, dict) else getattr(chart_event, "selection", {})
        points = sel.get("points", []) if isinstance(sel, dict) else getattr(sel, "points", [])
        if points:
            first_pt = points[0]
            return first_pt.get("x") if isinstance(first_pt, dict) else getattr(first_pt, "x", None)
    except Exception:
        pass
    return None

@st.dialog("📊 Analitik Detail: Dimensi Utama", width="large")
def dialog_top_dimension(dim_key, dim_score, df_scope):
    dim_meta = CATEGORY_METADATA.get(dim_key, {"label": dim_key, "icon": "📁", "desc": "", "short": dim_key})
    st.markdown(f"### {dim_meta.get('icon', '📁')} {dim_meta.get('label', dim_key)}")
    st.caption(dim_meta.get("desc", ""))

    st.markdown("#### 🏢 Skor Rata-Rata Dimensi Ini Antar Bidang Kerja")
    st.caption("💡 **Cross-Filter Interaktif:** Klik salah satu bar bidang di bawah untuk memfilter metrik dan rincian sub-dimensi khusus untuk bidang tersebut (klik area kosong untuk reset).")
    col_name = DIMENSION_COLUMNS.get(dim_key)
    selected_bidang = None
    if col_name and col_name in df_scope.columns and "Bidang" in df_scope.columns:
        bidang_dim = df_scope.groupby("Bidang")[col_name].mean().reset_index()
        bidang_dim.columns = ["Bidang", "Skor"]
        bidang_dim["Skor"] = bidang_dim["Skor"].round(1)
        fig_b = px.bar(
            bidang_dim,
            x="Bidang",
            y="Skor",
            color="Bidang",
            color_discrete_map=BIDANG_COLOR_MAP,
            text="Skor"
        )
        fig_b.update_traces(textposition="outside", texttemplate="<b>%{y:.1f}</b>")
        fig_b.update_layout(yaxis=dict(range=[0, 115], title="Skor (0 - 100)", gridcolor="#f1f5f9"), height=300, showlegend=False, margin=dict(l=10, r=10, t=30, b=20))
        evt_b = st.plotly_chart(
            fig_b,
            use_container_width=True,
            on_select="rerun",
            selection_mode="points",
            key=f"dlg_top_dim_bar_{dim_key}"
        )
        selected_bidang = _extract_selected_x(evt_b)

    if selected_bidang and "Bidang" in df_scope.columns:
        df_active = df_scope[df_scope["Bidang"] == selected_bidang]
        scope_tag = f"Bidang {selected_bidang}"
        active_score = round(float(df_active[col_name].mean()), 1) if col_name in df_active.columns and not df_active.empty else 0.0
        st.info(f"🔎 **Filter Aktif:** Menampilkan analitik khusus **{scope_tag}** ({len(df_active)} responden). Klik area kosong pada grafik di atas untuk kembali ke semua bidang.")
    else:
        df_active = df_scope
        scope_tag = "Semua Bidang"
        active_score = dim_score

    col_d1, col_d2, col_d3 = st.columns(3)
    with col_d1:
        st.metric(f"Skor Rata-Rata ({scope_tag})", f"{active_score:.1f} / 100")
    with col_d2:
        level = get_score_level(active_score)
        st.metric("Kategori Level", level)
    with col_d3:
        st.metric("Basis Responden", f"{len(df_active)} Orang")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    st.markdown(f"#### 🔬 Rincian Seluruh Sub-Dimensi di Dalam Dimensi Ini ({scope_tag})")
    subs = SUBDIMENSIONS_BY_CATEGORY.get(dim_key, [])
    if subs and not df_active.empty:
        sub_items, sub_tbl = collect_subdimension_items_from_df(df_active, [dim_key])
        fig_subs = build_subdimension_hbar_chart(
            sub_items,
            title_text=f"Sub-Dimensi: {dim_meta.get('label', dim_key)} — {scope_tag}"
        )
        st.plotly_chart(fig_subs, use_container_width=True)
        st.dataframe(pd.DataFrame(sub_tbl), use_container_width=True, hide_index=True)

    st.markdown("""
    💡 **Rekomendasi Evaluasi K3**:
    - Perhatikan sub-dimensi mana yang paling dominan menggerakkan skor dimensi ini.
    - Lakukan penyesuaian berkala pada bidang dengan skor ekstrem agar distribusi beban dan dukungan tetap seimbang.
    """)

@st.dialog("🟢 Analitik Kekuatan Utama: Sub-Dimensi Favorable", width="large")
def dialog_top_favorable(sub_name, sub_score, df_scope):
    lbl = SUBDIMENSION_LABELS.get(sub_name, {"en": sub_name, "id": sub_name})
    st.markdown(f"### 🟢 {lbl['en']} ({lbl['id']})")
    st.caption("Sub-dimensi dengan sifat **Favorable (Aspek Positif / Pelindung)** di lingkungan kerja.")

    st.markdown("#### 🏢 Skor Sub-Dimensi Ini per Bidang Kerja")
    st.caption("💡 **Cross-Filter Interaktif:** Klik salah satu bar bidang untuk memfilter metrik dan daftar Top 5 Aspek Favorable di bawahnya.")
    col_s = SUBDIMENSION_COLUMNS.get(sub_name)
    selected_bidang = None
    if col_s and col_s in df_scope.columns and "Bidang" in df_scope.columns:
        b_df = df_scope.groupby("Bidang")[col_s].mean().reset_index()
        b_df.columns = ["Bidang", "Skor"]
        b_df["Skor"] = b_df["Skor"].round(1)
        fig_b = px.bar(
            b_df, x="Bidang", y="Skor", color="Bidang", color_discrete_map=BIDANG_COLOR_MAP, text="Skor"
        )
        fig_b.update_traces(textposition="outside", texttemplate="<b>%{y:.1f}</b>")
        fig_b.update_layout(yaxis=dict(range=[0, 115], title="Skor (0 - 100)", gridcolor="#f1f5f9"), height=290, showlegend=False, margin=dict(l=10, r=10, t=30, b=20))
        evt_f = st.plotly_chart(
            fig_b,
            use_container_width=True,
            on_select="rerun",
            selection_mode="points",
            key=f"dlg_top_fav_bar_{sub_name}"
        )
        selected_bidang = _extract_selected_x(evt_f)

    if selected_bidang and "Bidang" in df_scope.columns:
        df_active = df_scope[df_scope["Bidang"] == selected_bidang]
        scope_tag = f"Bidang {selected_bidang}"
        active_score = round(float(df_active[col_s].mean()), 1) if col_s in df_active.columns and not df_active.empty else 0.0
        st.info(f"🔎 **Filter Aktif:** Menampilkan analitik khusus **{scope_tag}** ({len(df_active)} responden). Klik area kosong pada grafik untuk reset.")
    else:
        df_active = df_scope
        scope_tag = "Semua Bidang"
        active_score = sub_score

    _, status_txt, _ = get_subdimension_status(sub_name, active_score)
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        st.metric(f"Skor ({scope_tag})", f"{active_score:.1f} / 100")
    with col_f2:
        st.metric("Status Evaluasi", status_txt)
    with col_f3:
        st.metric("Responden", f"{len(df_active)} Orang")

    # 5 Sub-dimensi Favorable tertinggi pada scope aktif
    st.markdown(f"#### 🏆 Top 5 Aspek Favorable (Kekuatan) — {scope_tag}")
    all_fav = {}
    for s, c in SUBDIMENSION_COLUMNS.items():
        if SUBDIMENSION_POLARITY.get(s) == "Favorable" and c in df_active.columns and not df_active.empty:
            all_fav[s] = df_active[c].mean()
    top5_fav = sorted(all_fav.items(), key=lambda x: x[1], reverse=True)[:5]
    top5_rows = []
    for rank, (s, sc) in enumerate(top5_fav, 1):
        slbl = SUBDIMENSION_LABELS.get(s, {"en": s, "id": s})
        top5_rows.append({"Peringkat": f"#{rank}", "Sub-Dimensi": f"{slbl['en']} ({slbl['id']})", "Skor": round(sc, 1), "Kategori": get_score_level(sc)})
    st.dataframe(pd.DataFrame(top5_rows), use_container_width=True, hide_index=True)

    st.markdown("""
    💡 **Rekomendasi Manajemen**:
    - Aspek ini menjadi modal sosial dan psikologis terbesar karyawan yang menjaga resiliensi kerja.
    - Pertahankan praktik positif, sistem apresiasi, dan komunikasi yang sudah berjalan baik pada aspek ini.
    """)

@st.dialog("🔴 Analitik Titik Kritis: Beban Kerja / Stressor", width="large")
def dialog_top_unfavorable(sub_name, sub_score, df_scope):
    lbl = SUBDIMENSION_LABELS.get(sub_name, {"en": sub_name, "id": sub_name})
    st.markdown(f"### 🔴 {lbl['en']} ({lbl['id']})")
    st.caption("Sub-dimensi dengan sifat **Unfavorable (Beban Kerja / Pemicu Stres)** yang perlu dimitigasi.")

    st.markdown("#### 🏢 Bidang Kerja Yang Terbebani oleh Aspek Ini")
    st.caption("💡 **Cross-Filter Interaktif:** Klik salah satu bar bidang untuk memfilter metrik dan Top 5 Stressor khusus pada bidang tersebut.")
    col_s = SUBDIMENSION_COLUMNS.get(sub_name)
    selected_bidang = None
    if col_s and col_s in df_scope.columns and "Bidang" in df_scope.columns:
        b_df = df_scope.groupby("Bidang")[col_s].mean().reset_index()
        b_df.columns = ["Bidang", "Skor"]
        b_df = b_df.sort_values(by="Skor", ascending=False)
        b_df["Skor"] = b_df["Skor"].round(1)
        fig_b = px.bar(
            b_df, x="Bidang", y="Skor", color="Bidang", color_discrete_map=BIDANG_COLOR_MAP, text="Skor"
        )
        fig_b.update_traces(textposition="outside", texttemplate="<b>%{y:.1f}</b>")
        fig_b.update_layout(yaxis=dict(range=[0, 115], title="Skor Beban (0 - 100)", gridcolor="#f1f5f9"), height=290, showlegend=False, margin=dict(l=10, r=10, t=30, b=20))
        evt_u = st.plotly_chart(
            fig_b,
            use_container_width=True,
            on_select="rerun",
            selection_mode="points",
            key=f"dlg_top_unfav_bar_{sub_name}"
        )
        selected_bidang = _extract_selected_x(evt_u)

    if selected_bidang and "Bidang" in df_scope.columns:
        df_active = df_scope[df_scope["Bidang"] == selected_bidang]
        scope_tag = f"Bidang {selected_bidang}"
        active_score = round(float(df_active[col_s].mean()), 1) if col_s in df_active.columns and not df_active.empty else 0.0
        st.info(f"🔎 **Filter Aktif:** Menampilkan analitik khusus **{scope_tag}** ({len(df_active)} responden). Klik area kosong pada grafik untuk reset.")
    else:
        df_active = df_scope
        scope_tag = "Semua Bidang"
        active_score = sub_score

    _, status_txt, _ = get_subdimension_status(sub_name, active_score)
    col_u1, col_u2, col_u3 = st.columns(3)
    with col_u1:
        st.metric(f"Skor Beban ({scope_tag})", f"{active_score:.1f} / 100")
    with col_u2:
        st.metric("Status / Prioritas", status_txt)
    with col_u3:
        st.metric("Responden", f"{len(df_active)} Orang")

    # 5 Sub-dimensi Unfavorable tertinggi pada scope aktif
    st.markdown(f"#### ⚠️ Top 5 Aspek Beban Kerja (Stressor) — {scope_tag}")
    all_unfav = {}
    for s, c in SUBDIMENSION_COLUMNS.items():
        if SUBDIMENSION_POLARITY.get(s) == "Unfavorable" and c in df_active.columns and not df_active.empty:
            all_unfav[s] = df_active[c].mean()
    top5_unfav = sorted(all_unfav.items(), key=lambda x: x[1], reverse=True)[:5]
    top5_unfav_rows = []
    for rank, (s, sc) in enumerate(top5_unfav, 1):
        slbl = SUBDIMENSION_LABELS.get(s, {"en": s, "id": s})
        top5_unfav_rows.append({"Peringkat": f"#{rank}", "Sub-Dimensi Beban": f"{slbl['en']} ({slbl['id']})", "Skor Beban": round(sc, 1), "Kategori": get_score_level(sc)})
    st.dataframe(pd.DataFrame(top5_unfav_rows), use_container_width=True, hide_index=True)

    st.markdown("""
    ⚠️ **Rekomendasi Ergonomi & Pencegahan Stres K3**:
    - Tinjau ulang beban tugas dan ritme kerja pada unit/bidang dengan skor tertinggi.
    - Sediakan saluran konseling rahasia dan forum dialog berkala antara staf dan pengawas untuk mengurai hambatan kerja.
    """)

@st.dialog("🟡 Analitik Defisit Dukungan: Aspek Favorable Terendah", width="large")
def dialog_lowest_favorable(sub_name, sub_score, df_scope):
    lbl = SUBDIMENSION_LABELS.get(sub_name, {"en": sub_name, "id": sub_name})
    st.markdown(f"### 🟡 {lbl['en']} ({lbl['id']})")
    st.caption("Sub-dimensi aspek positif (**Favorable**) dengan skor terendah yang paling mendesak ditingkatkan.")

    st.markdown("#### 🏢 Skor per Bidang Kerja")
    st.caption("💡 **Cross-Filter Interaktif:** Klik salah satu bar bidang untuk melihat 5 aspek Favorable terendah di bidang tersebut.")
    col_s = SUBDIMENSION_COLUMNS.get(sub_name)
    selected_bidang = None
    if col_s and col_s in df_scope.columns and "Bidang" in df_scope.columns:
        b_df = df_scope.groupby("Bidang")[col_s].mean().reset_index()
        b_df.columns = ["Bidang", "Skor"]
        b_df["Skor"] = b_df["Skor"].round(1)
        fig_b = px.bar(
            b_df, x="Bidang", y="Skor", color="Bidang", color_discrete_map=BIDANG_COLOR_MAP, text="Skor"
        )
        fig_b.update_traces(textposition="outside", texttemplate="<b>%{y:.1f}</b>")
        fig_b.update_layout(yaxis=dict(range=[0, 115], title="Skor (0 - 100)", gridcolor="#f1f5f9"), height=290, showlegend=False, margin=dict(l=10, r=10, t=30, b=20))
        evt_l = st.plotly_chart(
            fig_b,
            use_container_width=True,
            on_select="rerun",
            selection_mode="points",
            key=f"dlg_low_fav_bar_{sub_name}"
        )
        selected_bidang = _extract_selected_x(evt_l)

    if selected_bidang and "Bidang" in df_scope.columns:
        df_active = df_scope[df_scope["Bidang"] == selected_bidang]
        scope_tag = f"Bidang {selected_bidang}"
        active_score = round(float(df_active[col_s].mean()), 1) if col_s in df_active.columns and not df_active.empty else 0.0
        st.info(f"🔎 **Filter Aktif:** Menampilkan analitik khusus **{scope_tag}** ({len(df_active)} responden). Klik area kosong pada grafik untuk reset.")
    else:
        df_active = df_scope
        scope_tag = "Semua Bidang"
        active_score = sub_score

    _, status_txt, _ = get_subdimension_status(sub_name, active_score)
    col_l1, col_l2, col_l3 = st.columns(3)
    with col_l1:
        st.metric(f"Skor Saat Ini ({scope_tag})", f"{active_score:.1f} / 100")
    with col_l2:
        st.metric("Status Evaluasi", status_txt)
    with col_l3:
        st.metric("Responden", f"{len(df_active)} Orang")

    # 5 Sub-dimensi Favorable terendah pada scope aktif
    st.markdown(f"#### 📉 5 Aspek Favorable Terendah — {scope_tag}")
    all_fav_low = {}
    for s, c in SUBDIMENSION_COLUMNS.items():
        if SUBDIMENSION_POLARITY.get(s) == "Favorable" and c in df_active.columns and not df_active.empty:
            all_fav_low[s] = df_active[c].mean()
    bot5_fav = sorted(all_fav_low.items(), key=lambda x: x[1])[:5]
    bot5_rows = []
    for rank, (s, sc) in enumerate(bot5_fav, 1):
        slbl = SUBDIMENSION_LABELS.get(s, {"en": s, "id": s})
        bot5_rows.append({"Prioritas": f"#{rank}", "Sub-Dimensi": f"{slbl['en']} ({slbl['id']})", "Skor": round(sc, 1), "Kategori": get_score_level(sc)})
    st.dataframe(pd.DataFrame(bot5_rows), use_container_width=True, hide_index=True)

    st.markdown("""
    🛠️ **Rekomendasi Tindak Lanjut**:
    - Skor rendah pada aspek favorable menandakan karyawan merasa kurang memperoleh dukungan, kejelasan peran, atau pengakuan.
    - Programkan pelatihan kepemimpinan empati untuk supervisor dan tinjau kembali kejelasan deskripsi pekerjaan.
    """)

@st.dialog("🏢 Analitik Dimensi Bidang Kerja", width="large")
def dialog_bidang_top_dimension(bidang_name, dim_key, dim_score, df_scope):
    b_color = BIDANG_COLOR_MAP.get(bidang_name, "#3b82f6")
    df_b = df_scope[df_scope["Bidang"] == bidang_name] if "Bidang" in df_scope.columns else pd.DataFrame()
    n_b = len(df_b)
    
    st.markdown(f"### 🏢 Bidang: <span style='color:{b_color};'>{bidang_name}</span>", unsafe_allow_html=True)
    st.caption(f"Analisis profil 8 dimensi faktor psikososial pada unit kerja **{bidang_name}** ({n_b} responden terfilter).")

    st.markdown(f"#### 📊 Profil 8 Dimensi Psikososial di Bidang {bidang_name}")
    st.caption("💡 **Cross-Filter Interaktif:** Klik salah satu bar dimensi di bawah untuk menampilkan rincian sub-dimensi dari dimensi yang diklik.")
    
    short_to_key = {CATEGORY_METADATA.get(k, {}).get("short", k): k for k in categories_list}
    dim_rows = []
    for k in categories_list:
        c_col = DIMENSION_COLUMNS.get(k)
        s_val = round(df_b[c_col].mean(), 1) if c_col and c_col in df_b.columns and not df_b.empty else 0.0
        dim_rows.append({
            "Dimensi": CATEGORY_METADATA.get(k, {}).get("short", k),
            "Skor": s_val,
            "Highlight": "Tertinggi" if k == dim_key else "Lainnya"
        })
    df_dims = pd.DataFrame(dim_rows)
    
    fig_b_dims = px.bar(
        df_dims,
        x="Dimensi",
        y="Skor",
        text="Skor",
        color="Highlight",
        color_discrete_map={"Tertinggi": b_color, "Lainnya": "#cbd5e1"}
    )
    fig_b_dims.update_traces(textposition="outside", texttemplate="<b>%{y:.1f}</b>")
    fig_b_dims.update_layout(
        yaxis=dict(range=[0, 115], title="Skor (0 - 100)", gridcolor="#f1f5f9"),
        xaxis=dict(title="", tickangle=-20),
        height=320,
        showlegend=False,
        margin=dict(l=10, r=10, t=30, b=30)
    )
    evt_bd = st.plotly_chart(
        fig_b_dims,
        use_container_width=True,
        on_select="rerun",
        selection_mode="points",
        key=f"dlg_bidang_dims_bar_{bidang_name}"
    )
    clicked_short = _extract_selected_x(evt_bd)
    active_dim_key = short_to_key.get(clicked_short, dim_key)
    active_dim_meta = CATEGORY_METADATA.get(active_dim_key, {"label": active_dim_key, "icon": "📁", "desc": "", "short": active_dim_key})
    active_dim_col = DIMENSION_COLUMNS.get(active_dim_key)
    active_dim_score = round(float(df_b[active_dim_col].mean()), 1) if active_dim_col and active_dim_col in df_b.columns and not df_b.empty else dim_score

    if clicked_short and clicked_short in short_to_key:
        st.info(f"🔎 **Filter Aktif:** Menampilkan rincian dimensi **{active_dim_meta.get('label', active_dim_key)}** di Bidang {bidang_name}. Klik area kosong untuk kembali ke dimensi tertinggi.")

    col_d1, col_d2, col_d3 = st.columns(3)
    with col_d1:
        st.metric("Dimensi Ditampilkan", f"{active_dim_meta.get('icon', '📁')} {active_dim_meta.get('short', active_dim_key)}")
    with col_d2:
        level = get_score_level(active_dim_score)
        st.metric("Skor Rata-Rata Bidang", f"{active_dim_score:.1f} / 100", delta=level)
    with col_d3:
        all_avg = df_scope[active_dim_col].mean() if active_dim_col and active_dim_col in df_scope.columns else 0.0
        diff = active_dim_score - all_avg
        st.metric("Rata-Rata Organisasi", f"{all_avg:.1f} / 100", delta=f"{diff:+.1f} poin vs all")
    
    # Sub-dimensi di dalam dimensi aktif
    subs = SUBDIMENSIONS_BY_CATEGORY.get(active_dim_key, [])
    if subs:
        st.markdown(f"#### 🔬 Rincian Sub-Dimensi di Dalam {active_dim_meta.get('label', active_dim_key)}")
        sub_items, sub_tbl = collect_subdimension_items_from_df(df_b, [active_dim_key])
        fig_subs = build_subdimension_hbar_chart(
            sub_items,
            title_text=f"Sub-Dimensi {active_dim_meta.get('short', active_dim_key)} — {bidang_name}",
            xaxis_title="Skor Rata-Rata Sub-Dimensi (0 - 100)"
        )
        st.plotly_chart(fig_subs, use_container_width=True)
        st.dataframe(pd.DataFrame(sub_tbl), use_container_width=True, hide_index=True)

    st.markdown("""
    💡 **Rekomendasi Analitis**:
    - Periksa apakah tingginya dimensi ini didorong oleh aspek **Favorable** (kekuatan kerja positif) atau aspek **Unfavorable** (beban kerja berlebih).
    - Gunakan perbandingan antar bidang untuk mentransfer praktik kerja yang baik (*best practices*) ke unit kerja lain.
    """)

# =====================================================================
# FUNGSI RENDER HALAMAN HOOK (RINGKASAN EKSEKUTIF)
# =====================================================================
def render_hook_dashboard(df_filtered, df):
    """
    Menampilkan Halaman Hook (Ringkasan Eksekutif) dalam bentuk kartu-kartu metrik kunci.
    Ketika tombol pada kartu diklik, akan memunculkan pop-up dialog analitik mendalam (@st.dialog).
    """

    # --- CALL TO ACTION UNTUK MEMBUKA HALAMAN DETAIL ---
    with st.container(border=True):
        col_cta1, col_cta2 = st.columns([3, 1])
        with col_cta1:
            st.markdown("#### 📊 Ingin Menganalisis Seluruh Grafik & Data Mendalam?")
            st.write("Buka **Halaman Detail** untuk melihat diagram batang profil 8 dimensi, distribusi per bidang, barchart horizontal sub-bidang, serta tabel data responden.")
        with col_cta2:
            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
            if st.button("Buka Halaman Detail ➡️", type="primary", use_container_width=True, key="btn_switch_to_detail"):
                st.session_state["dash_view_mode"] = "detail"
                st.rerun()

    # Dimensi Faktor Psikososial Tertinggi
    dim_avgs = {dim: df_filtered[col].mean() for dim, col in DIMENSION_COLUMNS.items() if col in df_filtered.columns}
    top_dim = max(dim_avgs, key=dim_avgs.get) if dim_avgs else categories_list[0]
    top_dim_score = round(dim_avgs.get(top_dim, 0.0), 1)
    top_dim_meta = CATEGORY_METADATA.get(top_dim, {"label": top_dim, "icon": "📁", "short": top_dim})
    top_dim_level = get_score_level(top_dim_score)

    # Dimensi Faktor Psikososial Terendah
    low_dim = min(dim_avgs, key=dim_avgs.get) if dim_avgs else categories_list[0]
    low_dim_score = round(dim_avgs.get(low_dim, 0.0), 1)
    low_dim_meta = CATEGORY_METADATA.get(low_dim, {"label": low_dim, "icon": "📁", "short": low_dim})
    low_dim_level = get_score_level(low_dim_score)

    # Sub-Dimensi Favorable Tertinggi & Terendah
    sub_avgs = {sub: df_filtered[col].mean() for sub, col in SUBDIMENSION_COLUMNS.items() if col in df_filtered.columns}
    fav_subs = {sub: val for sub, val in sub_avgs.items() if SUBDIMENSION_POLARITY.get(sub) == 'Favorable' and pd.notna(val)}
    top_fav = max(fav_subs, key=fav_subs.get) if fav_subs else list(SUBDIMENSION_COLUMNS.keys())[0]
    top_fav_score = round(fav_subs.get(top_fav, 0.0), 1)
    top_fav_lbl = SUBDIMENSION_LABELS.get(top_fav, {"en": top_fav, "id": top_fav})

    lowest_fav = min(fav_subs, key=fav_subs.get) if fav_subs else list(SUBDIMENSION_COLUMNS.keys())[0]
    lowest_fav_score = round(fav_subs.get(lowest_fav, 0.0), 1)
    lowest_fav_lbl = SUBDIMENSION_LABELS.get(lowest_fav, {"en": lowest_fav, "id": lowest_fav})

    # Sub-Dimensi Unfavorable Tertinggi (Beban / Risiko)
    unfav_subs = {sub: val for sub, val in sub_avgs.items() if SUBDIMENSION_POLARITY.get(sub) == 'Unfavorable' and pd.notna(val)}
    top_unfav = max(unfav_subs, key=unfav_subs.get) if unfav_subs else list(SUBDIMENSION_COLUMNS.keys())[0]
    top_unfav_score = round(unfav_subs.get(top_unfav, 0.0), 1)
    top_unfav_lbl = SUBDIMENSION_LABELS.get(top_unfav, {"en": top_unfav, "id": top_unfav})

    # Sub-dimensi tertinggi per kategori
    highest_sub_per_category = []
    for cat_name in categories_list:
        sub_list = SUBDIMENSIONS_BY_CATEGORY.get(cat_name, [])
        cat_meta = CATEGORY_METADATA.get(cat_name, {"label": cat_name, "icon": "📁", "short": cat_name})
        
        best_sub_name = None
        best_sub_score = -1.0
        for s_name in sub_list:
            col_s = SUBDIMENSION_COLUMNS.get(s_name)
            if col_s and col_s in df_filtered.columns:
                val = df_filtered[col_s].mean()
                if pd.notna(val) and val > best_sub_score:
                    best_sub_score = val
                    best_sub_name = s_name

        if best_sub_name is not None:
            sub_lbl = SUBDIMENSION_LABELS.get(best_sub_name, {"en": best_sub_name, "id": best_sub_name})
            polarity = SUBDIMENSION_POLARITY.get(best_sub_name, "Favorable")
            highest_sub_per_category.append({
                "category_key": cat_name,
                "category_short": cat_meta.get("short", cat_name),
                "category_icon": cat_meta.get("icon", "📁"),
                "sub_name": best_sub_name,
                "sub_en": sub_lbl["en"],
                "sub_id": sub_lbl["id"],
                "score": round(best_sub_score, 1),
                "polarity": polarity,
                "level": get_score_level(best_sub_score)
            })

    # Dimensi Tertinggi per Bidang Kerja
    top_dim_per_bidang = []
    if "Bidang" in df_filtered.columns:
        avail_b = [b for b in BIDANG_OPTIONS if b in df_filtered["Bidang"].unique()]
        extra_b = [b for b in df_filtered["Bidang"].dropna().unique() if b not in avail_b]
        all_bidang_hook = avail_b + extra_b

        for b_name in all_bidang_hook:
            df_b = df_filtered[df_filtered["Bidang"] == b_name]
            if not df_b.empty:
                b_best_dim = None
                b_best_score = -1.0
                for cat_k in categories_list:
                    col_k = DIMENSION_COLUMNS.get(cat_k)
                    if col_k and col_k in df_b.columns:
                        val = df_b[col_k].mean()
                        if pd.notna(val) and val > b_best_score:
                            b_best_score = val
                            b_best_dim = cat_k

                if b_best_dim is not None:
                    b_cat_meta = CATEGORY_METADATA.get(b_best_dim, {"label": b_best_dim, "icon": "📁", "short": b_best_dim})
                    b_color = BIDANG_COLOR_MAP.get(b_name, "#3b82f6")
                    top_dim_per_bidang.append({
                        "bidang": b_name,
                        "dim_key": b_best_dim,
                        "dim_short": b_cat_meta.get("short", b_best_dim),
                        "dim_label": b_cat_meta.get("label", b_best_dim),
                        "dim_icon": b_cat_meta.get("icon", "📁"),
                        "score": round(b_best_score, 1),
                        "level": get_score_level(b_best_score),
                        "count": len(df_b),
                        "color": b_color
                    })

    # --- BAGIAN 1: KARTU HIGHLIGHT PSIKOSOSIAL KERJA ---
    st.markdown("#### 🏆 Highlight Faktor Psikososial Kerja Secara Keseluruhan")
    col_h1, col_h2, col_h3, col_h4, col_h5 = st.columns(5)

    # 1. Dimensi Tertinggi
    with col_h1:
        with st.container(border=True):
            st.markdown(f"""
            <div style="min-height: 140px; margin-bottom: 8px;">
                <span class="hook-tag hook-tag-blue">📊 Skor Dimensi Tertinggi</span>
                <div class="hook-val">{top_dim_score:.1f} <span style="font-size:13px;color:#64748b;">/100</span></div>
                <div class="hook-title">{top_dim_meta.get('icon', '📁')} {top_dim_meta.get('short', top_dim)}</div>
                <div class="hook-text">Rata-rata skor dimensi tertinggi. Kategori: <b>{top_dim_level}</b>.</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🔍 Analitik", key="btn_hk_top_dim", use_container_width=True):
                dialog_top_dimension(top_dim, top_dim_score, df_filtered)

    # 2. Dimensi Terendah
    with col_h2:
        with st.container(border=True):
            st.markdown(f"""
            <div style="min-height: 140px; margin-bottom: 8px;">
                <span class="hook-tag hook-tag-purple">📉 Skor Dimensi Terendah</span>
                <div class="hook-val">{low_dim_score:.1f} <span style="font-size:13px;color:#64748b;">/100</span></div>
                <div class="hook-title">{low_dim_meta.get('icon', '📁')} {low_dim_meta.get('short', low_dim)}</div>
                <div class="hook-text">Rata-rata skor dimensi terendah. Kategori: <b>{low_dim_level}</b>.</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🔍 Analitik", key="btn_hk_low_dim", use_container_width=True):
                dialog_top_dimension(low_dim, low_dim_score, df_filtered)

    # 3. Kekuatan Utama (Top Favorable)
    with col_h3:
        with st.container(border=True):
            st.markdown(f"""
            <div style="min-height: 140px; margin-bottom: 8px;">
                <span class="hook-tag hook-tag-green">🟢 Skor Kekuatan Utama</span>
                <div class="hook-val">{top_fav_score:.1f} <span style="font-size:13px;color:#64748b;">/100</span></div>
                <div class="hook-title">{top_fav_lbl['en']}</div>
                <div class="hook-text">({top_fav_lbl['id']}). Aspek positif paling kuat di organisasi.</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🔍 Analitik", key="btn_hk_top_fav", use_container_width=True):
                dialog_top_favorable(top_fav, top_fav_score, df_filtered)

    # 4. Titik Kritis Beban (Top Unfavorable)
    with col_h4:
        with st.container(border=True):
            st.markdown(f"""
            <div style="min-height: 140px; margin-bottom: 8px;">
                <span class="hook-tag hook-tag-red">🔴 Skor Titik Kritis Beban</span>
                <div class="hook-val">{top_unfav_score:.1f} <span style="font-size:13px;color:#64748b;">/100</span></div>
                <div class="hook-title">{top_unfav_lbl['en']}</div>
                <div class="hook-text">({top_unfav_lbl['id']}). Pemicu beban kerja/stres tertinggi.</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("⚠️ Analitik", key="btn_hk_top_unfav", use_container_width=True):
                dialog_top_unfavorable(top_unfav, top_unfav_score, df_filtered)

    # 5. Defisit Dukungan (Lowest Favorable)
    with col_h5:
        with st.container(border=True):
            st.markdown(f"""
            <div style="min-height: 140px; margin-bottom: 8px;">
                <span class="hook-tag hook-tag-yellow">🟡 Defisit Dukungan</span>
                <div class="hook-val">{lowest_fav_score:.1f} <span style="font-size:13px;color:#64748b;">/100</span></div>
                <div class="hook-title">{lowest_fav_lbl['en']}</div>
                <div class="hook-text">({lowest_fav_lbl['id']}). Aspek positif terendah butuh penguatan.</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🔍 Analitik", key="btn_hk_low_fav", use_container_width=True):
                dialog_lowest_favorable(lowest_fav, lowest_fav_score, df_filtered)
    
    # --- BAGIAN 2: SEMUA SKOR SUB-DIMENSI DALAM BENTUK CARD (DIKELOMPOKKAN PER DIMENSI) ---
    st.markdown("#### 🗂️ Semua Skor Sub-Dimensi Berdasarkan Dimensi Utama")
    st.caption(f"Menampilkan seluruh {len(SUBDIMENSION_COLUMNS)} sub-dimensi dalam bentuk kartu skor yang dikelompokkan per dimensi utama.")

    for cat_idx, cat_key in enumerate(categories_list):
        cat_meta = CATEGORY_METADATA.get(cat_key, {"label": cat_key, "icon": "📁", "short": cat_key})
        dim_col = DIMENSION_COLUMNS.get(cat_key)
        dim_avg_val = round(df_filtered[dim_col].mean(), 1) if dim_col and dim_col in df_filtered.columns else 0.0
        subs_in_cat = SUBDIMENSIONS_BY_CATEGORY.get(cat_key, [])

        with st.expander(
            f"{cat_meta.get('icon', '📁')} **{cat_meta.get('label', cat_key)}** — Rata-Rata Dimensi: **{dim_avg_val:.1f}/100** ({len(subs_in_cat)} Sub-Dimensi)",
            expanded=True
        ):
            if subs_in_cat:
                num_cols = min(4, len(subs_in_cat))
                for row_start in range(0, len(subs_in_cat), num_cols):
                    row_subs = subs_in_cat[row_start:row_start + num_cols]
                    row_cols = st.columns(num_cols)
                    for sub_offset, s_name in enumerate(row_subs):
                        col_s = SUBDIMENSION_COLUMNS.get(s_name)
                        if col_s and col_s in df_filtered.columns:
                            s_series = pd.to_numeric(df_filtered[col_s], errors="coerce").dropna()
                            s_score = round(s_series.mean(), 1) if not s_series.empty else 0.0
                        else:
                            s_score = 0.0

                        sub_lbl = SUBDIMENSION_LABELS.get(s_name, {"en": s_name, "id": s_name})
                        polarity = SUBDIMENSION_POLARITY.get(s_name, "Favorable")
                        level, status_text, status_color = get_subdimension_status(s_name, s_score)
                        tag_class = "hook-tag-green" if polarity == "Favorable" else "hook-tag-red"
                        tag_label = "🟢 Favorable" if polarity == "Favorable" else "🔴 Unfavorable"

                        with row_cols[sub_offset]:
                            with st.container(border=True):
                                st.markdown(f"""
                                <div style="min-height: 132px; margin-bottom: 6px;">
                                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                                        <span class="hook-tag {tag_class}" style="font-size: 9.5px; padding: 2px 7px; margin-bottom: 0;">{tag_label}</span>
                                        <span style="font-size: 11px; font-weight: 700; color: {status_color};">{level}</span>
                                    </div>
                                    <div class="hook-val" style="font-size: 22px; margin-bottom: 4px;">{s_score:.1f} <span style="font-size:12px;color:#64748b;">/100</span></div>
                                    <div style="font-size: 13px; font-weight: 700; color: #0f172a; line-height: 1.25;">
                                        {sub_lbl['en']}
                                    </div>
                                    <div style="font-size: 11.5px; color: #64748b; margin-top: 2px;">
                                        ({sub_lbl['id']})
                                    </div>
                                    <div style="font-size: 11px; color: #475569; margin-top: 6px;">
                                        {status_text}
                                    </div>
                                </div>
                                """, unsafe_allow_html=True)

                                btn_key = f"btn_hk_allsub_{cat_idx}_{row_start + sub_offset}"
                                if polarity == "Favorable":
                                    if st.button("🔍 Analitik", key=btn_key, use_container_width=True):
                                        dialog_top_favorable(s_name, s_score, df_filtered)
                                else:
                                    if st.button("⚠️ Analitik", key=btn_key, use_container_width=True):
                                        dialog_top_unfavorable(s_name, s_score, df_filtered)

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    # --- BAGIAN 3: KARTU HIGHLIGHT DIMENSI TERTINGGI PER BIDANG KERJA ---
    st.markdown("#### 🏢 Dimensi Tertinggi Per Bidang Kerja")
    st.caption("Dimensi faktor psikososial yang mencatat rata-rata skor tertinggi pada masing-masing unit/bidang kerja.")

    if top_dim_per_bidang:
        num_bidang = len(top_dim_per_bidang)
        b_cols = st.columns(num_bidang) if num_bidang <= 5 else st.columns(5)
        for b_idx, b_item in enumerate(top_dim_per_bidang):
            target_c = b_cols[b_idx % len(b_cols)]
            with target_c:
                with st.container(border=True):
                    b_color = b_item["color"]
                    st.markdown(f"""
                    <div style="min-height: 140px; margin-bottom: 8px;">
                        <span class="hook-tag" style="background: {b_color}18; color: {b_color}; border: 1.2px solid {b_color}55;">
                            🏢 {b_item['bidang']}
                        </span>
                        <div class="hook-val">{b_item['score']:.1f} <span style="font-size:13px;color:#64748b;">/100</span></div>
                        <div class="hook-title">{b_item['dim_icon']} {b_item['dim_short']}</div>
                        <div class="hook-text">Dimensi tertinggi di bidang ini.<br>Kategori: <b>{b_item['level']}</b> ({b_item['count']} Resp.)</div>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button("🔍 Analitik Bidang", key=f"btn_hk_bidang_{b_idx}", use_container_width=True):
                        dialog_bidang_top_dimension(b_item["bidang"], b_item["dim_key"], b_item["score"], df_filtered)
    else:
        st.info("Belum ada data bidang kerja pada filter ini.")

    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

# =====================================================================
# DIALOG & FUNGSI RENDER DASHBOARD KHUSUS KUESIONER 2: DASS-42
# =====================================================================
@st.dialog("🚻 Analisis Detail DASS-42 Berdasarkan Jenis Kelamin", width="large")
def dialog_dass42_gender_detail(subscale_name, df_scope):
    icon_map = {"Depresi": "🌧️", "Kecemasan": "⚡", "Stress": "🔥"}
    sev_color_map = {
        "Normal": "#10b981",
        "Ringan": "#3b82f6",
        "Sedang": "#f59e0b",
        "Parah": "#ea580c",
        "Sangat parah": "#dc2626"
    }
    score_col = DASS42_SUBSCALE_COLUMNS.get(subscale_name)
    sev_col = f"Tingkat_{subscale_name}"

    st.markdown(f"### {icon_map.get(subscale_name, '🌿')} Detail Subskala {subscale_name} per Jenis Kelamin")
    st.caption(f"Analisis perbandingan skor dan distribusi tingkat keparahan **{subscale_name}** antara responden Laki-laki dan Perempuan (rentang 0–42).")

    if "Jenis_Kelamin" not in df_scope.columns or not score_col or score_col not in df_scope.columns:
        st.info("Data jenis kelamin atau skor subskala tidak tersedia.")
        return

    genders = [g for g in ["Laki-laki", "Perempuan"] if g in df_scope["Jenis_Kelamin"].dropna().unique()]
    extra_g = [g for g in df_scope["Jenis_Kelamin"].dropna().unique() if g not in genders]
    all_g = genders + extra_g

    if not all_g:
        st.info("Belum ada data jenis kelamin pada filter ini.")
        return

    # Metrik komparasi per gender
    m_cols = st.columns(len(all_g))
    summary_rows = []
    for idx_g, g in enumerate(all_g):
        gdf = df_scope[df_scope["Jenis_Kelamin"] == g]
        sc_series = pd.to_numeric(gdf[score_col], errors="coerce").dropna()
        avg_g = round(sc_series.mean(), 1) if not sc_series.empty else 0.0
        min_g = int(sc_series.min()) if not sc_series.empty else 0
        max_g = int(sc_series.max()) if not sc_series.empty else 0
        sev_g = get_dass42_severity(subscale_name, avg_g)
        n_g = len(gdf)
        n_gejala = int((gdf[sev_col] != "Normal").sum()) if sev_col in gdf.columns else 0
        pct_gejala = round((n_gejala / n_g) * 100, 1) if n_g > 0 else 0.0

        with m_cols[idx_g]:
            st.metric(f"{g} ({n_g} org)", f"{avg_g:.1f} / 42", delta=f"{sev_g} • {pct_gejala}% Bergejala", delta_color="off")

        summary_rows.append({
            "Jenis Kelamin": g,
            "Jumlah Responden": n_g,
            "Rata-Rata Skor": avg_g,
            "Skor Minimum": min_g,
            "Skor Maksimum": max_g,
            "Kategori Rata-Rata": sev_g,
            "Bergejala (≥ Ringan)": f"{n_gejala} org ({pct_gejala}%)"
        })

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    # Bar chart skor rata-rata subskala ini per gender
    st.caption("💡 **Cross-Filter Interaktif:** Klik salah satu bar jenis kelamin di bawah untuk memfilter distribusi keparahan dan rincian bidang khusus untuk jenis kelamin tersebut (klik area kosong untuk reset).")
    df_sum_g = pd.DataFrame(summary_rows)
    fig_bar_g = px.bar(
        df_sum_g,
        x="Jenis Kelamin",
        y="Rata-Rata Skor",
        color="Jenis Kelamin",
        color_discrete_map={"Laki-laki": "#3b82f6", "Perempuan": "#ec4899"},
        text="Rata-Rata Skor",
        title=f"Perbandingan Rata-Rata Skor {subscale_name} (0–42)"
    )
    fig_bar_g.update_traces(textposition="outside", texttemplate="<b>%{y:.1f}</b>")
    fig_bar_g.update_layout(
        yaxis=dict(range=[0, 46], title="Skor Rata-Rata (0–42)", gridcolor="#f1f5f9"),
        xaxis=dict(title=""),
        height=290,
        showlegend=False,
        margin=dict(l=10, r=10, t=35, b=15),
        plot_bgcolor="white",
        paper_bgcolor="white"
    )
    evt_dg = st.plotly_chart(
        fig_bar_g,
        use_container_width=True,
        on_select="rerun",
        selection_mode="points",
        key=f"dlg_dass_gender_bar_{subscale_name}"
    )
    selected_gender = _extract_selected_x(evt_dg)
    active_genders = [selected_gender] if (selected_gender and selected_gender in all_g) else all_g
    df_g_active = df_scope[df_scope["Jenis_Kelamin"].isin(active_genders)]

    if selected_gender and selected_gender in all_g:
        st.info(f"🔎 **Filter Aktif:** Menampilkan distribusi keparahan dan rincian bidang khusus **{selected_gender}** ({len(df_g_active)} responden). Klik area kosong pada grafik untuk reset.")

    # Distribusi tingkat keparahan per gender (terfilter)
    if sev_col in df_g_active.columns:
        st.markdown(f"#### 🎯 Distribusi Tingkat Keparahan {subscale_name} ({', '.join(active_genders)})")
        pie_cols = st.columns(len(active_genders))
        for idx_g, g in enumerate(active_genders):
            with pie_cols[idx_g]:
                gdf = df_g_active[df_g_active["Jenis_Kelamin"] == g]
                s_counts = pd.Categorical(gdf[sev_col], categories=DASS42_SEVERITY_ORDER, ordered=True).value_counts().reset_index()
                s_counts.columns = ["Tingkat", "Jumlah"]
                s_counts = s_counts[s_counts["Jumlah"] > 0]
                if not s_counts.empty:
                    fig_pg = px.pie(
                        s_counts,
                        names="Tingkat",
                        values="Jumlah",
                        hole=0.45,
                        title=f"{g} ({len(gdf)} org)",
                        color="Tingkat",
                        color_discrete_map=sev_color_map,
                        category_orders={"Tingkat": DASS42_SEVERITY_ORDER}
                    )
                    fig_pg.update_traces(textposition="inside", texttemplate="<b>%{label}</b><br>%{value} (%{percent})")
                    fig_pg.update_layout(height=270, showlegend=True, margin=dict(l=5, r=5, t=35, b=5), legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center"))
                    st.plotly_chart(fig_pg, use_container_width=True)

    # Rincian skor per bidang untuk gender aktif
    if "Bidang" in df_g_active.columns and not df_g_active.empty:
        st.markdown(f"#### 🏢 Skor {subscale_name} per Bidang ({', '.join(active_genders)})")
        b_df_g = df_g_active.groupby("Bidang")[score_col].apply(lambda s: pd.to_numeric(s, errors="coerce").mean()).reset_index()
        b_df_g.columns = ["Bidang", "Skor"]
        b_df_g["Skor"] = b_df_g["Skor"].round(1)
        fig_bg = px.bar(
            b_df_g, x="Bidang", y="Skor", color="Bidang", color_discrete_map=BIDANG_COLOR_MAP, text="Skor"
        )
        fig_bg.update_traces(textposition="outside", texttemplate="<b>%{y:.1f}</b>")
        fig_bg.update_layout(yaxis=dict(range=[0, 46], title="Skor (0–42)", gridcolor="#f1f5f9"), xaxis=dict(title=""), height=270, showlegend=False, margin=dict(l=10, r=10, t=20, b=15), plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig_bg, use_container_width=True)

    st.markdown("#### 📋 Tabel Ringkasan Statistik")
    df_sum_show = df_sum_g[df_sum_g["Jenis Kelamin"].isin(active_genders)]
    st.dataframe(df_sum_show, use_container_width=True, hide_index=True)


def render_dass42_dashboard():
    """Menampilkan Dashboard Analisis & Rekapitulasi khusus Kuesioner DASS-42."""
    df_d, src_d = load_dass42_data()

    st.markdown("""
    <div class="hero-banner" style="background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #0d9488 100%);">
        <h1>🌿 Dashboard Analisis Kesehatan Mental (DASS-42)</h1>
        <p>Pemetaan tingkat Depresi, Kecemasan, dan Stress berdasarkan penjumlahan skor 42 item (rentang 0–42 per subskala).</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"**Sumber Data DASS-42:** `{src_d}` | Total: **{len(df_d)} Responden**")

    if df_d.empty:
        st.info("Belum ada data responden DASS-42 yang masuk.")
        return

    # FILTER BAR DASS-42
    with st.container(border=True):
        col_df1, col_df2, col_df3, col_df4, col_df5 = st.columns([1.2, 1.2, 1, 1, 1])
        with col_df1:
            all_b_d = list(df_d["Bidang"].dropna().unique()) if "Bidang" in df_d.columns else BIDANG_OPTIONS
            sel_b_d = st.multiselect("Filter Asal Bidang:", options=all_b_d, default=all_b_d, key="dass_f_bidang")
        with col_df2:
            all_j_d = list(df_d["Jabatan"].dropna().unique()) if "Jabatan" in df_d.columns else JABATAN_OPTIONS
            sel_j_d = st.multiselect("Filter Posisi / Jabatan:", options=all_j_d, default=all_j_d, key="dass_f_jab")
        with col_df3:
            all_u_d = list(df_d["Rentang_Usia"].dropna().unique()) if "Rentang_Usia" in df_d.columns else []
            sel_u_d = st.multiselect("Filter Rentang Usia:", options=all_u_d, default=all_u_d, key="dass_f_usia")
        with col_df4:
            all_m_d = list(df_d["Masa_Kerja"].dropna().unique()) if "Masa_Kerja" in df_d.columns else []
            sel_m_d = st.multiselect("Filter Masa Kerja:", options=all_m_d, default=all_m_d, key="dass_f_mk")
        with col_df5:
            all_g_d = list(df_d["Jenis_Kelamin"].dropna().unique()) if "Jenis_Kelamin" in df_d.columns else []
            sel_g_d = st.multiselect("Filter Jenis Kelamin:", options=all_g_d, default=all_g_d, key="dass_f_gender")

    df_f = df_d.copy()
    if sel_b_d and "Bidang" in df_f.columns:
        df_f = df_f[df_f["Bidang"].isin(sel_b_d)]
    if sel_j_d and "Jabatan" in df_f.columns:
        df_f = df_f[df_f["Jabatan"].isin(sel_j_d)]
    if sel_u_d and "Rentang_Usia" in df_f.columns:
        df_f = df_f[df_f["Rentang_Usia"].isin(sel_u_d)]
    if sel_m_d and "Masa_Kerja" in df_f.columns:
        df_f = df_f[df_f["Masa_Kerja"].isin(sel_m_d)]
    if sel_g_d and "Jenis_Kelamin" in df_f.columns:
        df_f = df_f[df_f["Jenis_Kelamin"].isin(sel_g_d)]

    if df_f.empty:
        st.warning("⚠️ Tidak ada data DASS-42 yang sesuai dengan kombinasi filter yang dipilih.")
        return

    # METRIC CARDS UTAMA
    avg_dep = round(pd.to_numeric(df_f["Skor_DASS42_Depresi"], errors="coerce").mean(), 1) if "Skor_DASS42_Depresi" in df_f.columns else 0.0
    avg_anx = round(pd.to_numeric(df_f["Skor_DASS42_Kecemasan"], errors="coerce").mean(), 1) if "Skor_DASS42_Kecemasan" in df_f.columns else 0.0
    avg_str = round(pd.to_numeric(df_f["Skor_DASS42_Stress"], errors="coerce").mean(), 1) if "Skor_DASS42_Stress" in df_f.columns else 0.0

    sev_dep = get_dass42_severity("Depresi", avg_dep)
    sev_anx = get_dass42_severity("Kecemasan", avg_anx)
    sev_str = get_dass42_severity("Stress", avg_str)

    c_m1, c_m2, c_m3, c_m4 = st.columns(4)
    with c_m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">👥 Total Responden DASS-42</div>
            <div class="metric-value">{len(df_f)}</div>
            <div class="metric-subtitle">Responden terfilter</div>
        </div>
        """, unsafe_allow_html=True)
    with c_m2:
        st.markdown(f"""
        <div class="metric-card" style="border-left: 4px solid #3b82f6;">
            <div class="metric-title">🌧️ Rata-Rata Depresi</div>
            <div class="metric-value">{avg_dep} <span style="font-size:15px;color:#64748b;">/42</span></div>
            <div class="metric-subtitle">Kategori Rata-Rata: <b>{sev_dep}</b></div>
        </div>
        """, unsafe_allow_html=True)
    with c_m3:
        st.markdown(f"""
        <div class="metric-card" style="border-left: 4px solid #f59e0b;">
            <div class="metric-title">⚡ Rata-Rata Kecemasan</div>
            <div class="metric-value">{avg_anx} <span style="font-size:15px;color:#64748b;">/42</span></div>
            <div class="metric-subtitle">Kategori Rata-Rata: <b>{sev_anx}</b></div>
        </div>
        """, unsafe_allow_html=True)
    with c_m4:
        st.markdown(f"""
        <div class="metric-card" style="border-left: 4px solid #ef4444;">
            <div class="metric-title">🔥 Rata-Rata Stress</div>
            <div class="metric-value">{avg_str} <span style="font-size:15px;color:#64748b;">/42</span></div>
            <div class="metric-subtitle">Kategori Rata-Rata: <b>{sev_str}</b></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # TABEL REFERENSI SKORING DASS-42
    with st.expander("📋 Panduan & Tabel Tingkat Keparahan DASS-42 (Skor 0–42 per Subskala)", expanded=False):
        ref_df = pd.DataFrame([
            {"Tingkat": "Normal", "Depresi": "0 – 9", "Kecemasan": "0 – 7", "Stress": "0 – 14"},
            {"Tingkat": "Ringan", "Depresi": "10 – 13", "Kecemasan": "8 – 9", "Stress": "15 – 18"},
            {"Tingkat": "Sedang", "Depresi": "14 – 20", "Kecemasan": "10 – 14", "Stress": "19 – 25"},
            {"Tingkat": "Parah", "Depresi": "21 – 27", "Kecemasan": "15 – 19", "Stress": "26 – 33"},
            {"Tingkat": "Sangat parah", "Depresi": "≥ 28", "Kecemasan": "≥ 20", "Stress": "≥ 34"},
        ])
        st.dataframe(ref_df, use_container_width=True, hide_index=True)

    # GRAFIK 1: DISTRIBUSI TINGKAT KEPARAHAN 3 SUBSKALA (DONUT)
    sev_color_map = {
        "Normal": "#10b981",
        "Ringan": "#3b82f6",
        "Sedang": "#f59e0b",
        "Parah": "#ea580c",
        "Sangat parah": "#dc2626"
    }
    with st.container(border=True):
        st.markdown("#### 🎯 Distribusi Tingkat Keparahan per Subskala DASS-42")
        st.caption("Proporsi responden pada setiap kategori keparahan (Normal, Ringan, Sedang, Parah, Sangat parah).")
        col_p1, col_p2, col_p3 = st.columns(3)
        for col_p, (sub_lbl, icon_sub) in zip([col_p1, col_p2, col_p3], [("Depresi", "🌧️"), ("Kecemasan", "⚡"), ("Stress", "🔥")]):
            with col_p:
                sev_col = f"Tingkat_{sub_lbl}"
                if sev_col in df_f.columns:
                    counts = pd.Categorical(df_f[sev_col], categories=DASS42_SEVERITY_ORDER, ordered=True).value_counts().reset_index()
                    counts.columns = ["Tingkat", "Jumlah"]
                    counts = counts[counts["Jumlah"] > 0]
                    if not counts.empty:
                        fig_p = px.pie(
                            counts,
                            names="Tingkat",
                            values="Jumlah",
                            hole=0.45,
                            title=f"{icon_sub} {sub_lbl}",
                            color="Tingkat",
                            color_discrete_map=sev_color_map,
                            category_orders={"Tingkat": DASS42_SEVERITY_ORDER}
                        )
                        fig_p.update_traces(
                            textposition="inside",
                            texttemplate="<b>%{label}</b><br>%{value} org (%{percent})"
                        )
                        fig_p.update_layout(
                            height=320,
                            margin=dict(l=10, r=10, t=40, b=10),
                            showlegend=True,
                            legend=dict(orientation="h", yanchor="top", y=-0.05, xanchor="center", x=0.5)
                        )
                        st.plotly_chart(fig_p, use_container_width=True)
                    else:
                        st.info(f"Belum ada data {sub_lbl}.")

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # CARD 1: DEPRESI, KECEMASAN, & STRESS PALING TINGGI BERDASARKAN JENIS KELAMIN
    st.markdown("#### 🚻 Tingkat Tertinggi Depresi, Kecemasan, & Stress Berdasarkan Jenis Kelamin")
    st.caption("Menampilkan kelompok jenis kelamin dengan rata-rata skor tertinggi pada masing-masing subskala DASS-42. Klik **Analisis Detail** untuk melihat rincian lengkapnya.")

    sub_style_meta = [
        ("Depresi", "🌧️", "hook-tag-blue", "#3b82f6"),
        ("Kecemasan", "⚡", "hook-tag-yellow", "#f59e0b"),
        ("Stress", "🔥", "hook-tag-red", "#ef4444"),
    ]
    col_gcard = st.columns(3)
    for idx_gc, (sub_lbl, sub_icon, tag_cls, accent_hex) in enumerate(sub_style_meta):
        score_col = DASS42_SUBSCALE_COLUMNS[sub_lbl]
        with col_gcard[idx_gc]:
            with st.container(border=True):
                if "Jenis_Kelamin" in df_f.columns and score_col in df_f.columns:
                    g_means = df_f.groupby("Jenis_Kelamin")[score_col].apply(lambda s: pd.to_numeric(s, errors="coerce").mean()).dropna()
                    if not g_means.empty:
                        hi_g = g_means.idxmax()
                        hi_v = round(float(g_means.max()), 1)
                        hi_sev = get_dass42_severity(sub_lbl, hi_v)
                        hi_n = int((df_f["Jenis_Kelamin"] == hi_g).sum())

                        # Pembanding gender lain
                        other_parts = [f"{og}: <b>{round(float(ov), 1)}</b>" for og, ov in g_means.items() if og != hi_g]
                        comp_text = f"Dibanding {' | '.join(other_parts)}" if other_parts else f"Total {hi_n} responden"

                        st.markdown(f"""
                        <div style="min-height: 148px; margin-bottom: 8px;">
                            <span class="hook-tag {tag_cls}">{sub_icon} {sub_lbl} Tertinggi</span>
                            <div class="hook-val" style="font-size: 22px; color: #0f172a;">{hi_g}</div>
                            <div class="hook-title" style="color: {accent_hex}; font-size: 16px;">{hi_v:.1f} <span style="font-size:12px;color:#64748b;">/42 ({hi_sev})</span></div>
                            <div class="hook-text">{comp_text} ({hi_n} responden {hi_g}).</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="min-height: 148px; margin-bottom: 8px;">
                            <span class="hook-tag {tag_cls}">{sub_icon} {sub_lbl} Tertinggi</span>
                            <div class="hook-val" style="font-size: 20px;">-</div>
                            <div class="hook-text">Belum ada data jenis kelamin.</div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="min-height: 148px; margin-bottom: 8px;">
                        <span class="hook-tag {tag_cls}">{sub_icon} {sub_lbl} Tertinggi</span>
                        <div class="hook-val" style="font-size: 20px;">-</div>
                        <div class="hook-text">Kolom jenis kelamin tidak tersedia.</div>
                    </div>
                    """, unsafe_allow_html=True)

                if st.button("🔍 Analisis Detail", key=f"btn_dass_gender_detail_{sub_lbl}", use_container_width=True):
                    dialog_dass42_gender_detail(sub_lbl, df_f)

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # CARD 2: SKOR MASING-MASING ELEMEN (DEPRESI, KECEMASAN, STRESS) PER BIDANG KERJA
    st.markdown("#### 🏢 Nilai Masing-Masing Elemen DASS-42 per Bidang Kerja")
    st.caption("Ringkasan rata-rata skor Depresi, Kecemasan, dan Stress (skala 0–42) dari setiap bidang kerja dalam bentuk kartu.")

    avail_bidang_d = [b for b in BIDANG_OPTIONS if "Bidang" in df_f.columns and b in df_f["Bidang"].dropna().unique()]
    extra_bidang_d = [b for b in df_f["Bidang"].dropna().unique() if b not in avail_bidang_d] if "Bidang" in df_f.columns else []
    ordered_bidang_d = avail_bidang_d + extra_bidang_d

    col_ecard = st.columns(3)
    for idx_ec, (sub_lbl, sub_icon, tag_cls, accent_hex) in enumerate(sub_style_meta):
        score_col = DASS42_SUBSCALE_COLUMNS[sub_lbl]
        with col_ecard[idx_ec]:
            with st.container(border=True):
                st.markdown(f"""
                <div style="margin-bottom: 10px; padding-bottom: 8px; border-bottom: 1.5px solid #f1f5f9;">
                    <span class="hook-tag {tag_cls}" style="margin-bottom: 4px;">{sub_icon} Elemen {sub_lbl}</span>
                    <div style="font-size: 15px; font-weight: 700; color: #0f172a;">Skor {sub_lbl} per Bidang (0–42)</div>
                </div>
                """, unsafe_allow_html=True)

                if ordered_bidang_d and score_col in df_f.columns:
                    rows_html_b = ""
                    for b_name in ordered_bidang_d:
                        bdf = df_f[df_f["Bidang"] == b_name]
                        b_avg = round(float(pd.to_numeric(bdf[score_col], errors="coerce").mean()), 1) if not bdf.empty else 0.0
                        b_sev = get_dass42_severity(sub_lbl, b_avg)
                        b_sev_col = sev_color_map.get(b_sev, "#64748b")
                        b_dot_col = BIDANG_COLOR_MAP.get(b_name, accent_hex)
                        pct_bar = min(max((b_avg / 42.0) * 100.0, 0.0), 100.0)
                        rows_html_b += f"""
                        <div style="margin-bottom: 11px;">
                            <div style="display: flex; justify-content: space-between; align-items: center; font-size: 12.5px; margin-bottom: 4px;">
                                <span style="font-weight: 600; color: #1e293b;">
                                    <span style="display:inline-block; width:8px; height:8px; border-radius:50%; background:{b_dot_col}; margin-right:6px;"></span>{b_name}
                                </span>
                                <span style="font-weight: 700; color: #0f172a;">
                                    {b_avg:.1f} <span style="font-size:10.5px; font-weight:700; color:{b_sev_col}; background:{b_sev_col}18; padding:1px 6px; border-radius:10px; margin-left:3px;">{b_sev}</span>
                                </span>
                            </div>
                            <div style="width: 100%; background: #f1f5f9; border-radius: 6px; height: 7px; overflow: hidden;">
                                <div style="width: {pct_bar:.1f}%; background: {b_dot_col}; height: 100%; border-radius: 6px;"></div>
                            </div>
                        </div>
                        """
                    st.markdown(rows_html_b, unsafe_allow_html=True)
                else:
                    st.info("Belum ada data bidang untuk elemen ini.")

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # TABEL REKAPITULASI & EXPORT DASS-42
    with st.container(border=True):
        st.markdown("#### 📑 Rekapitulasi Data Responden DASS-42")
        dass_sum_cols = [
            "ID_Responden", "Waktu_Pengisian", "Bidang", "Nama_Inisial", "Jenis_Kelamin",
            "Rentang_Usia", "Masa_Kerja", "Jabatan",
            "Skor_DASS42_Depresi", "Tingkat_Depresi",
            "Skor_DASS42_Kecemasan", "Tingkat_Kecemasan",
            "Skor_DASS42_Stress", "Tingkat_Stress",
            "Total_Skor_DASS42"
        ]
        avail_d_cols = [c for c in dass_sum_cols if c in df_f.columns]
        st.dataframe(df_f[avail_d_cols], use_container_width=True, height=320)

        col_de1, col_de2 = st.columns(2)
        with col_de1:
            csv_d = df_f.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Unduh Data DASS-42 (.CSV)",
                data=csv_d,
                file_name=f"Rekap_DASS42_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv",
                use_container_width=True,
                key="btn_dl_dass_csv"
            )
        with col_de2:
            try:
                xlsx_d = convert_df_to_excel(df_f)
                st.download_button(
                    label="📥 Unduh Data DASS-42 (.Excel / .XLSX)",
                    data=xlsx_d,
                    file_name=f"Rekap_DASS42_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    key="btn_dl_dass_xlsx"
                )
            except Exception as e:
                st.error(f"Gagal generate file Excel: {e}")


# Total langkah: Step 0 (Biodata), Step 1-8 (8 Dimensi), Step 9 (Tinjau & Kirim), Step 10 (Selesai)
total_steps = len(categories_list) + 2

if menu == "📝 Form Survei":
    selected_q = st.session_state.get("selected_questionnaire")

    # Banner Header
    if selected_q == "dass42":
        st.markdown("""
        <div class="hero-banner" style="background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #0d9488 100%);">
            <h1>🌿 Formulir Skrining Kesehatan Mental</h1>
            <p>Kuesioner Depression Anxiety Stress Scales (DASS-42) untuk memperoleh gambaran awal kondisi kesehatan mental pegawai melalui pengukuran gejala depresi, kecemasan, dan stres.</p>
        </div>
        """, unsafe_allow_html=True)
    elif selected_q == "mbti":
        st.markdown("""
        <div class="hero-banner" style="background: linear-gradient(135deg, #0f172a 0%, #4c1d95 50%, #0284c7 100%);">
            <h1>🧩 Kuesioner MBTI (Myers-Briggs Type Indicator)</h1>
            <p>Pemetaan preferensi kepribadian berdasarkan 4 dimensi (E/I, S/N, T/F, J/P) untuk mengenali gaya komunikasi, pengambilan keputusan, dan pola kerja Anda.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="hero-banner">
            <h1>📋 Formulir Pengukuran Faktor Psikososial</h1>
            <p>Kuesioner untuk mengidentifikasi dan memetakan kondisi faktor psikososial di lingkungan kerja sebagai bahan evaluasi dan upaya peningkatan kualitas lingkungan kerja.</p>
        </div>
        """, unsafe_allow_html=True)

    curr_step = st.session_state["step"]

    # -------------------------------------------------------------
    # HALAMAN AWAL: PILIHAN 3 CARD KUESIONER (SEBELUM INFORMED CONSENT)
    # -------------------------------------------------------------
    if selected_q is None:
        st.markdown("### 🗂️ Pilih Kuesioner yang Akan Diisi")
        st.markdown("<p style='color:#64748b; font-size:14px; margin-top:-6px;'>Silakan pilih salah satu kuesioner di bawah ini untuk memulai pengisian.</p>", unsafe_allow_html=True)

        col_card1, col_card2, col_card3 = st.columns(3)

        with col_card1:
            with st.container(border=True):
                st.markdown(f"""
                <div style="min-height: 245px; padding: 6px 4px;">
                    <span class="hook-tag hook-tag-blue">Kuesioner 1</span>
                    <h3 style="margin: 6px 0 8px 0; color: #0f172a; font-size: 20px;">🧠 Survei Faktor Psikososial</h3>
                    <p style="color: #475569; font-size: 13px; line-height: 1.6; margin-bottom: 12px;">
                        Survei ini bertujuan untuk memperoleh gambaran mengenai kondisi psikososial di lingkungan kerja, meliputi tuntutan pekerjaan, organisasi kerja, hubungan interpersonal, kepemimpinan, dukungan sosial, serta kondisi individu dalam pekerjaan.
                    </p>
                    <div style="font-size: 12px; color: #64748b;">
                        • Skala Penilaian: <b>0 – 100</b><br>
                        • Estimasi Waktu: <b>10 – 15 menit</b>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Mulai Kuesioner Psikososial ➡️", type="primary", use_container_width=True, key="btn_pick_psikososial"):
                    st.session_state["selected_questionnaire"] = "psikososial"
                    st.session_state["consent_given"] = False
                    st.session_state["step"] = 0
                    st.rerun()

        with col_card2:
            with st.container(border=True):
                st.markdown("""
                <div style="min-height: 245px; padding: 6px 4px;">
                    <span class="hook-tag hook-tag-purple">Kuesioner 2</span>
                    <h3 style="margin: 6px 0 8px 0; color: #0f172a; font-size: 20px;">🌿 Kuesioner Kesehatan Mental</h3>
                    <p style="color: #475569; font-size: 13px; line-height: 1.6; margin-bottom: 12px;">
                        Kuesioner ini bertujuan untuk memperoleh gambaran mengenai kondisi kesehatan mental melalui pengenalan gejala emosional yang berkaitan dengan suasana perasaan, kecemasan, dan ketegangan. Hasil digunakan untuk proses screening, bukan menetapkan diagnosis.
                    </p>
                    <div style="font-size: 12px; color: #64748b;">
                        • Skala Penilaian: <b>0 – 3</b> (Skor 0–42 per subskala)<br>
                        • Estimasi Waktu: <b>5 – 10 menit</b>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Mulai Kuesioner DASS-42 ➡️", type="primary", use_container_width=True, key="btn_pick_dass42"):
                    st.session_state["selected_questionnaire"] = "dass42"
                    st.session_state["consent_given"] = False
                    st.session_state["step"] = 0
                    st.rerun()

        with col_card3:
            with st.container(border=True):
                st.markdown("""
                <div style="min-height: 245px; padding: 6px 4px;">
                    <span class="hook-tag hook-tag-green">Kuesioner 3</span>
                    <h3 style="margin: 6px 0 8px 0; color: #0f172a; font-size: 20px;">🧩 Kuesioner MBTI</h3>
                    <p style="color: #475569; font-size: 13px; line-height: 1.6; margin-bottom: 12px;">
                        <b>Myers-Briggs Type Indicator (MBTI)</b> terdiri dari <b>20 pasang pernyataan</b> (A–B, C–D, E–F, G–H) untuk mengenali kecenderungan tipe kepribadian Anda (E/I, S/N, T/F, J/P) secara langsung setelah pengisian.
                    </p>
                    <div style="font-size: 12px; color: #64748b;">
                        • Format: <b>20 Pasang Pernyataan (4 Dimensi)</b><br>
                        • Estimasi Waktu: <b>3 – 5 menit</b>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button("Mulai Kuesioner MBTI ➡️", type="primary", use_container_width=True, key="btn_pick_mbti"):
                    st.session_state["selected_questionnaire"] = "mbti"
                    st.session_state["consent_given"] = False
                    st.session_state["step"] = 0
                    st.rerun()

    # -------------------------------------------------------------
    # TAHAP 0: INFORMED CONSENT (LEMBAR PERSETUJUAN RESPONDEN)
    # -------------------------------------------------------------
    elif not st.session_state.get("consent_given", False):
        q_label_map = {
            "psikososial": "Survei Faktor Psikososial",
            "dass42": "Kuesioner Kesehatan Mental",
            "mbti": "Kuesioner MBTI"
        }
        q_label = q_label_map.get(selected_q, "Survei")
        st.markdown(f"### 📑 Lembar Persetujuan Responden (Informed Consent) — {q_label}")
        st.markdown("<p style='color:#64748b; font-size:14px; margin-top:-6px;'>Mohon membaca penjelasan dan ketentuan survei berikut sebelum memulai pengisian.</p>", unsafe_allow_html=True)

        with st.container(border=True):
            if selected_q == "psikososial":
                st.markdown("""
                    ### Lembar Persetujuan Responden (Informed Consent)
                    *Kuesioner Pengukuran Faktor Psikososial*

                    *Yth. Bapak/Ibu Pegawai,*

                    Kegiatan ini bertujuan untuk memperoleh gambaran mengenai kondisi faktor psikososial di lingkungan kerja Direktorat Pengujian, Promosi, dan Pengendalian Keselamatan dan Kesehatan Kerja. Hasil pengukuran akan digunakan sebagai bahan evaluasi dan pemetaan untuk mendukung terciptanya lingkungan kerja yang lebih sehat dan suportif.

                    Seluruh jawaban dan informasi yang diberikan akan dijaga kerahasiaannya serta hanya digunakan untuk kepentingan kegiatan ini. Hasil akan disajikan secara agregat (kelompok), bukan untuk mengidentifikasi atau menilai kondisi individu, kinerja, maupun status kepegawaian.

                    Partisipasi Bapak/Ibu bersifat sukarela. Bapak/Ibu berhak untuk tidak melanjutkan atau menghentikan pengisian kapan saja tanpa konsekuensi apa pun.

                    Dengan melanjutkan pengisian kuesioner, Bapak/Ibu menyatakan telah membaca, memahami, dan menyetujui ketentuan partisipasi dalam kegiatan ini.

                """)
            elif selected_q == "mbti":
                st.markdown("""
                    ### Lembar Persetujuan Responden (Informed Consent)
                    *Kuesioner MBTI (Myers-Briggs Type Indicator)*

                    *Yth. Bapak/Ibu Pegawai,*

                    Kuesioner ini bertujuan membantu Anda mengenali kecenderungan tipe kepribadian berdasarkan empat dimensi utama (Extraversion/Introversion, Sensing/Intuition, Thinking/Feeling, dan Judging/Perceiving). Tidak ada pilihan jawaban yang benar atau salah.

                    Data yang Anda berikan bersifat rahasia dan tidak digunakan untuk penilaian kinerja individu. Partisipasi Anda bersifat sukarela dan Anda dapat menghentikan pengisian kapan saja tanpa konsekuensi apa pun.
                """)
            else:
                st.markdown("""
                    ### Lembar Persetujuan Responden (Informed Consent)
                    *Kuesioner Pengukuran Faktor Kesehatan Mental*

                    *Yth. Bapak/Ibu Pegawai,*

                    Kegiatan ini merupakan bagian dari upaya peningkatan dan deteksi dini kesehatan psikologis dan mental di lingkungan unit kerja. Hasil screening akan digunakan secara agregat untuk melihat kondisi umum pegawai, bukan untuk menilai kinerja individu. 
                    
                    Data yang Anda berikan bersifat rahasia dan anonim. Tidak ada jawaban yang akan dikaitkan dengan identitas pribadi. Partisipasi Anda bersifat sukarela dan Anda dapat menghentikan pengisian kapan saja tanpa konsekuensi apa pun.

                """)

            st.divider()
            st.markdown("#### **Pernyataan Persetujuan:**")
            consent_check = st.checkbox(
                "Saya telah membaca dan memahami penjelasan di atas.",
                key="consent_agreement_checkbox"
            )
            consent_check2 = st.checkbox(
                "Saya bersedia berpartisipasi secara sukarela dalam pengisian kuesioner ini.",
                key="consent_agreement_checkbox_2"
            )

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        col_c0, col_c1, col_c2 = st.columns([1, 2, 1])
        with col_c0:
            if st.button("⬅️ Pilih Kuesioner", use_container_width=True):
                st.session_state["selected_questionnaire"] = None
                st.session_state["consent_given"] = False
                st.session_state["step"] = 0
                st.rerun()
        with col_c1:
            if st.button("Saya Setuju & Lanjutkan ke Data Diri ➡️", type="primary", use_container_width=True):
                if consent_check and consent_check2:
                    st.session_state["consent_given"] = True
                    st.session_state["step"] = 0
                    st.rerun()
                else:
                    st.warning("⚠️ Mohon centang kedua kotak persetujuan di atas untuk dapat melanjutkan ke pengisian data diri.")
        with col_c2:
            if st.button("Tidak Bersedia", use_container_width=True):
                st.info("Anda memilih untuk tidak melanjutkan. Terima kasih banyak atas waktu dan perhatian Anda. Anda dapat menutup tab peramban ini.")

    # -------------------------------------------------------------
    # STEP 0: PENGISIAN DATA DIRI & BIDANG (BERLAKU UNTUK KETIGA KUESIONER)
    # -------------------------------------------------------------
    elif curr_step == 0:
        step_total_lbl = "Langkah 1 dari 3" if selected_q in ("dass42", "mbti") else "Langkah 1 dari 10"
        st.markdown(f"### 👤 {step_total_lbl}: Pengisian Data Diri & Asal Bidang")
        st.info("ℹ️ **Seluruh kolom isian bertanda bintang (*) wajib diisi**. Untuk identitas nama, Anda dapat menggunakan nama lengkap, inisial, atau nama samaran jika ingin menjaga kerahasiaan.")

        with st.container(border=True):
            col1, col2 = st.columns(2)
            with col1:
                cur_bidang = st.session_state["biodata"].get("bidang", "")
                bidang_idx = BIDANG_OPTIONS.index(cur_bidang) if cur_bidang in BIDANG_OPTIONS else None
                selected_bidang = st.selectbox(
                    "Asal Bidang Kerja *",
                    options=BIDANG_OPTIONS,
                    index=bidang_idx,
                    placeholder="-- Pilih Asal Bidang Kerja * --",
                    help="Pilih salah satu dari bidang penugasan kerja Anda."
                )
                nama_input = st.text_input(
                    "Nama Lengkap / Inisial *",
                    value=st.session_state["biodata"].get("nama", ""),
                    placeholder="Contoh: Responden A / John Doe / JD (Wajib diisi)"
                )
                gender_opts = ["Laki-laki", "Perempuan"]
                cur_gender = st.session_state["biodata"].get("gender", "")
                gender_idx = gender_opts.index(cur_gender) if cur_gender in gender_opts else None
                gender_input = st.radio(
                    "Jenis Kelamin *",
                    options=gender_opts,
                    index=gender_idx,
                    horizontal=True
                )
                riwayat_opts = ["Tidak", "Ya"]
                cur_riwayat = st.session_state["biodata"].get("riwayat_penyakit", "")
                riwayat_idx = riwayat_opts.index(cur_riwayat) if cur_riwayat in riwayat_opts else None
                riwayat_input = st.radio(
                    "Apakah Anda mempunyai riwayat penyakit? *",
                    options=riwayat_opts,
                    index=riwayat_idx,
                    horizontal=True
                )
                
                # Input kondisional
                nama_penyakit = "-"
                if riwayat_input == "Ya":
                    saved_np = st.session_state["biodata"].get("nama_penyakit", "")
                    nama_penyakit = st.text_input(
                        "Jika ya, sebutkan riwayat penyakit Anda *",
                        value="" if saved_np == "-" else saved_np,
                        placeholder="Contoh: Asma, Asam Lambung, Hipertensi, dll."
                    )
                
                # Berat badan & Tinggi badan
                col_bb, col_tb = st.columns(2)
                with col_bb:
                    bb_val = int(st.session_state["biodata"]["berat_badan"]) if st.session_state["biodata"].get("berat_badan") is not None else None
                    bb_input = st.number_input(
                        "Berat Badan (kg) *",
                        min_value=30,
                        max_value=200,
                        value=bb_val,
                        placeholder="Contoh: 60",
                        step=1
                    )
                with col_tb:
                    tb_val = int(st.session_state["biodata"]["tinggi_badan"]) if st.session_state["biodata"].get("tinggi_badan") is not None else None
                    tb_input = st.number_input(
                        "Tinggi Badan (cm) *",
                        min_value=100,
                        max_value=220,
                        value=tb_val,
                        placeholder="Contoh: 165",
                        step=1
                    )

            with col2:
                usia_options = ["< 25 tahun", "25 - 34 tahun", "35 - 44 tahun", "45 - 54 tahun", "≥ 55 tahun"]
                cur_usia = st.session_state["biodata"].get("usia", "")
                usia_idx = usia_options.index(cur_usia) if cur_usia in usia_options else None
                usia_input = st.selectbox(
                    "Rentang Usia *",
                    options=usia_options,
                    index=usia_idx,
                    placeholder="-- Pilih Rentang Usia * --"
                )
                masa_kerja_options = ["< 1 tahun", "1 - 3 tahun", "4 - 10 tahun", "> 10 tahun"]
                cur_mk = st.session_state["biodata"].get("masa_kerja", "")
                mk_idx = masa_kerja_options.index(cur_mk) if cur_mk in masa_kerja_options else None
                masa_kerja_input = st.selectbox(
                    "Masa Kerja *",
                    options=masa_kerja_options,
                    index=mk_idx,
                    placeholder="-- Pilih Masa Kerja * --"
                )
                jabatan_options = JABATAN_OPTIONS
                cur_jab = st.session_state["biodata"].get("jabatan", "")
                jab_idx = jabatan_options.index(cur_jab) if cur_jab in jabatan_options else None
                jabatan_input = st.selectbox(
                    "Posisi / Jabatan *",
                    options=jabatan_options,
                    index=jab_idx,
                    placeholder="-- Pilih Posisi / Jabatan * --"
                )
                status_perkawinan_opts = ["Sudah menikah", "Belum menikah", "Cerai mati", "Cerai hidup"]
                cur_kawin = st.session_state["biodata"].get("status_perkawinan", "")
                kawin_idx = status_perkawinan_opts.index(cur_kawin) if cur_kawin in status_perkawinan_opts else None
                status_perkawinan_input = st.selectbox(
                    "Status Pernikahan *",
                    options=status_perkawinan_opts,
                    index=kawin_idx,
                    placeholder="-- Pilih Status Pernikahan * --"
                )

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        col_b1, col_b2 = st.columns([1, 2])
        with col_b1:
            if st.button("⬅️ Lembar Persetujuan", use_container_width=True):
                st.session_state["consent_given"] = False
                st.rerun()
        with col_b2:
            if st.button("Mulai Mengisi Kuesioner ➡️", type="primary", use_container_width=True):
                errors = []
                if not selected_bidang:
                    errors.append("Asal Bidang Kerja wajib dipilih.")
                if not nama_input or not nama_input.strip():
                    errors.append("Nama Lengkap / Inisial wajib diisi (bisa inisial atau samaran).")
                if not gender_input:
                    errors.append("Jenis Kelamin wajib dipilih.")
                if not riwayat_input:
                    errors.append("Pertanyaan riwayat penyakit wajib dijawab.")
                elif riwayat_input == "Ya" and (not nama_penyakit or not nama_penyakit.strip() or nama_penyakit.strip() == "-"):
                    errors.append("Karena Anda memilih memiliki riwayat penyakit, mohon sebutkan nama riwayat penyakit Anda.")
                if bb_input is None:
                    errors.append("Berat Badan (kg) wajib diisi.")
                if tb_input is None:
                    errors.append("Tinggi Badan (cm) wajib diisi.")
                if not usia_input:
                    errors.append("Rentang Usia wajib dipilih.")
                if not masa_kerja_input:
                    errors.append("Masa Kerja wajib dipilih.")
                if not jabatan_input:
                    errors.append("Posisi / Jabatan wajib dipilih.")
                if not status_perkawinan_input:
                    errors.append("Status Pernikahan wajib dipilih.")

                if errors:
                    err_lines = "\n".join([f"- {e}" for e in errors])
                    st.warning(f"⚠️ **Mohon lengkapi seluruh kolom isian berikut sebelum melanjutkan:**\n\n{err_lines}")
                else:
                    st.session_state["biodata"]["bidang"] = selected_bidang
                    st.session_state["biodata"]["nama"] = nama_input.strip()
                    st.session_state["biodata"]["gender"] = gender_input
                    st.session_state["biodata"]["usia"] = usia_input
                    st.session_state["biodata"]["masa_kerja"] = masa_kerja_input
                    st.session_state["biodata"]["jabatan"] = jabatan_input
                    st.session_state["biodata"]["riwayat_penyakit"] = riwayat_input
                    st.session_state["biodata"]["nama_penyakit"] = nama_penyakit.strip() if riwayat_input == "Ya" else "-"
                    st.session_state["biodata"]["berat_badan"] = bb_input
                    st.session_state["biodata"]["tinggi_badan"] = tb_input
                    st.session_state["biodata"]["status_perkawinan"] = status_perkawinan_input
                    st.session_state["step"] = 1
                    st.rerun()

    # -------------------------------------------------------------
    # ALUR KUESIONER 2: DASS-42 (STEP 1: 42 BUTIR, STEP 2: TINJAU, STEP 3: SELESAI)
    # -------------------------------------------------------------
    elif selected_q == "dass42" and curr_step == 1:
        st.progress(50, text="Langkah 2 dari 3: Pengisian 42 Butir Pernyataan DASS-42 (50% Selesai)")

        with st.container(border=True):
            st.markdown("#### 📌 Petunjuk Pengisian DASS-42:")
            st.markdown("""
            Instruksi : Kuesioner ini terdiri dari berbagai pernyataan yang mungkin sesuai dengan pengalaman anda dalam menghadapi situasi hidup sehari-hari. Terdapat empat pilihan jawaban yang disediakan untuk setiap pernyataan yaitu :

            * **0** : Tidak sesuai dengan saya sama sekali, atau tidak pernah.
            * **1** : Sesuai dengan saya sampai tingkat tertentu, atau kadang kadang.
            * **2** : Sesuai dengan saya sampai batas yang dapat dipertimbangkan / lumayan sering.
            * **3** : Sangat sesuai dengan saya, atau sering sekali.

            Selanjutnya, anda diminta untuk menjawab dengan cara "memilih” pada salah satu kolom yang paling sesuai dengan keadaan anda selama 1 minggu terakhir (7 hari terakhir). Tidak ada jawaban yang benar ataupun salah, karena itu isilah sesuai dengan keadaan anda yang sesungguhnya, yaitu berdasarkan jawaban pertama yang terlintas dalam pikiran anda.
            """)

        answered_dass_cnt = sum(
            1 for q in DASS42_QUESTIONS
            if st.session_state["answers_dass42"].get(q["id"]) is not None and str(st.session_state["answers_dass42"].get(q["id"])).strip() != ""
        )
        st.markdown(f"### 🌿 Pernyataan DASS-42 ({answered_dass_cnt} dari {len(DASS42_QUESTIONS)} telah dijawab)")
        st.divider()

        for q in DASS42_QUESTIONS:
            qid = q["id"]
            q_no = q["no"]
            q_text = q["text"]

            val_in_state = st.session_state.get(f"q_dass_{qid}")
            if val_in_state is not None:
                saved_val = val_in_state
                st.session_state["answers_dass42"][qid] = val_in_state
            else:
                saved_val = st.session_state["answers_dass42"].get(qid, None)

            is_answered = bool(saved_val is not None and str(saved_val).strip() != "")
            card_class = "question-card answered" if is_answered else "question-card"
            status_badge = (
                '<span class="status-badge-answered">✓ Sudah Dijawab</span>'
                if is_answered
                else '<span class="status-badge-unanswered">⏳ Belum Dijawab</span>'
            )

            with st.container():
                st.markdown(f"""
                <div class="{card_class}">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <div>
                            <span class="question-id-badge">No. {q_no}</span>
                        </div>
                        {status_badge}
                    </div>
                    <div class="question-text">{q_no}. {q_text} <span style="color:#ef4444;">*</span></div>
                </div>
                """, unsafe_allow_html=True)

                cur_idx = DASS42_OPTIONS.index(saved_val) if saved_val in DASS42_OPTIONS else None
                sel_ans = st.radio(
                    "Pilihan Jawaban: *",
                    options=DASS42_OPTIONS,
                    index=cur_idx,
                    key=f"q_dass_{qid}",
                    horizontal=True
                )
                if sel_ans is not None:
                    st.session_state["answers_dass42"][qid] = sel_ans
                else:
                    st.session_state["answers_dass42"].pop(qid, None)

            st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

        st.divider()
        col_dp, col_dn = st.columns([1, 1])
        with col_dp:
            if st.button("⬅️ Kembali ke Data Diri", use_container_width=True, key="btn_dass_back_bio"):
                st.session_state["step"] = 0
                st.rerun()
        with col_dn:
            if st.button("Tinjau & Kirim ➡️", type="primary", use_container_width=True, key="btn_dass_to_review"):
                missing_d = [
                    q["no"] for q in DASS42_QUESTIONS
                    if q["id"] not in st.session_state["answers_dass42"]
                    or st.session_state["answers_dass42"][q["id"]] is None
                    or str(st.session_state["answers_dass42"][q["id"]]).strip() == ""
                ]
                if missing_d:
                    miss_str = ", ".join(f"No. {n}" for n in missing_d[:6])
                    if len(missing_d) > 6:
                        miss_str += f" dan {len(missing_d) - 6} butir lainnya"
                    st.warning(f"⚠️ Masih ada **{len(missing_d)} butir pertanyaan** DASS-42 yang belum dijawab ({miss_str}). Seluruh 42 pertanyaan wajib diisi.")
                else:
                    st.session_state["step"] = 2
                    st.rerun()

    elif selected_q == "dass42" and curr_step == 2:
        st.markdown("### 📋 Langkah 3 dari 3: Tinjau dan Kirim Jawaban DASS-42")
        st.info("Seluruh 42 pernyataan DASS-42 telah diisi. Silakan periksa ringkasan biodata sebelum mengirim.")

        col1, col2 = st.columns([1, 1])
        with col1:
            with st.container(border=True):
                st.markdown("#### 👤 Ringkasan Biodata")
                st.write(f"**Asal Bidang:** `{st.session_state['biodata']['bidang']}`")
                st.write(f"**Nama / Inisial:** {st.session_state['biodata']['nama']}")
                st.write(f"**Jenis Kelamin:** {st.session_state['biodata']['gender']}")
                st.write(f"**Rentang Usia:** {st.session_state['biodata']['usia']}")
                st.write(f"**Masa Kerja:** {st.session_state['biodata']['masa_kerja']}")
                st.write(f"**Posisi / Jabatan:** {st.session_state['biodata']['jabatan']}")
                st.write(f"**Riwayat Penyakit:** {st.session_state['biodata']['riwayat_penyakit']}" + (f" ({st.session_state['biodata']['nama_penyakit']})" if st.session_state['biodata']['riwayat_penyakit'] == 'Ya' else ""))
                st.write(f"**BB / TB:** {st.session_state['biodata']['berat_badan']} kg / {st.session_state['biodata']['tinggi_badan']} cm")
                st.write(f"**Status Pernikahan:** {st.session_state['biodata']['status_perkawinan']}")

        with col2:
            with st.container(border=True):
                st.markdown("#### 📊 Kelengkapan Pengisian DASS-42")
                answered_d = len(st.session_state["answers_dass42"])
                st.metric("Butir Pertanyaan DASS-42", f"{answered_d} / {len(DASS42_QUESTIONS)}", "100% Lengkap")
                st.caption("Jawaban Anda siap diproses dan disimpan secara aman ke database.")

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        col_db, col_ds = st.columns([1, 2])
        with col_db:
            if st.button("⬅️ Kembali Periksa Jawaban DASS-42", use_container_width=True, key="btn_dass_back_q"):
                st.session_state["step"] = 1
                st.rerun()
        with col_ds:
            if st.button("🚀 Kirim Jawaban DASS-42 Sekarang", type="primary", use_container_width=True, key="btn_dass_submit"):
                missing_d = [
                    q["id"] for q in DASS42_QUESTIONS
                    if q["id"] not in st.session_state["answers_dass42"]
                    or st.session_state["answers_dass42"][q["id"]] is None
                    or str(st.session_state["answers_dass42"][q["id"]]).strip() == ""
                ]
                if missing_d:
                    st.error("⚠️ Terdapat butir DASS-42 yang belum terisi lengkap. Mohon periksa kembali.")
                else:
                    with st.spinner("Menyimpan jawaban DASS-42 ke database..."):
                        res = save_dass42_response(st.session_state["biodata"], st.session_state["answers_dass42"])
                        st.session_state["submission_result"] = res
                        st.session_state["step"] = 3
                        st.rerun()

    elif selected_q == "dass42" and curr_step == 3:
        res = st.session_state["submission_result"]
        st.balloons()

        st.markdown("""
        <div style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); padding: 36px 28px; border-radius: 16px; color: white; text-align: center; margin-bottom: 24px; box-shadow: 0 4px 18px rgba(16, 185, 129, 0.22);">
            <div style="font-size: 56px; margin-bottom: 10px;">🎉</div>
            <h2 style="color: white; margin: 0 0 10px 0; font-size: 26px; font-weight: 700;">Terima Kasih Atas Partisipasi Anda!</h2>
            <p style="color: #ecfdf5; font-size: 15.5px; margin: 0 auto; max-width: 680px; line-height: 1.6;">
                Jawaban kuesioner <b>DASS-42 (Depression Anxiety Stress Scales)</b> Anda telah berhasil dikirim dan tersimpan dengan aman ke dalam sistem database.
            </p>
        </div>
        """, unsafe_allow_html=True)

        id_resp = res.get("id_responden", "-") if res else "-"
        waktu_sekarang = datetime.now().strftime("%d %B %Y, %H:%M WIB")
        bidang_user = st.session_state.get("biodata", {}).get("bidang", "-")
        storage_info = "Tersinkronisasi ke Google Spreadsheet & Database Lokal" if (res and res.get("gsheet_saved")) else "Tersimpan di Database Lokal Sistem"

        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            st.markdown(f"""
            <div class="metric-card" style="border-left: 4px solid #10b981;">
                <div class="metric-title">🏷️ ID Responden</div>
                <div class="metric-value" style="font-size: 22px;">{id_resp}</div>
                <div class="metric-subtitle">Nomor bukti pengisian DASS-42</div>
            </div>
            """, unsafe_allow_html=True)
        with col_r2:
            st.markdown(f"""
            <div class="metric-card" style="border-left: 4px solid #3b82f6;">
                <div class="metric-title">🏢 Asal Bidang Kerja</div>
                <div class="metric-value" style="font-size: 18px; word-break: break-word;">{bidang_user}</div>
                <div class="metric-subtitle">Unit / Bidang Responden</div>
            </div>
            """, unsafe_allow_html=True)
        with col_r3:
            st.markdown(f"""
            <div class="metric-card" style="border-left: 4px solid #f59e0b;">
                <div class="metric-title">🕒 Waktu Pengiriman</div>
                <div class="metric-value" style="font-size: 17px;">{waktu_sekarang}</div>
                <div class="metric-subtitle">Status: Berhasil Terkirim</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown("#### ℹ️ Catatan & Informasi untuk Responden")
            st.markdown("""
            Terima kasih atas partisipasi Bapak/Ibu dalam kegiatan Survei Pemetaan Faktor Psikososial dan Kesehatan Mental Pegawai di lingkungan Direktorat Pengujian, Promosi, dan Pengendalian Keselamatan dan Kesehatan Kerja, Kementerian Ketenagakerjaan.

            Seluruh data dan jawaban yang Bapak/Ibu berikan dijaga kerahasiaannya, bersifat anonim, dan tidak digunakan untuk penilaian kinerja individu. Hasil survei ini akan diolah serta dianalisis secara agregat (kelompok) dan hanya dimanfaatkan untuk kepentingan evaluasi lingkungan kerja serta pengembangan organisasi.
            """)
            st.caption(f"Status Sistem: {storage_info}")

        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
        col_act1, col_act2 = st.columns([1, 1])
        with col_act1:
            if st.button("📝 Kembali ke Pilihan Kuesioner / Responden Baru", use_container_width=True, type="primary", key="btn_dass_new"):
                st.session_state["selected_questionnaire"] = None
                st.session_state["consent_given"] = False
                st.session_state["step"] = 0
                st.session_state["answers_dass42"] = {}
                st.session_state["submission_result"] = None
                st.rerun()
        with col_act2:
            if st.session_state.get("is_admin", False):
                if st.button("📊 Buka Dashboard Analisis (Mode Admin)", use_container_width=True, key="btn_dass_to_dash"):
                    st.session_state["active_menu"] = "📊 Dashboard Hasil Survei"
                    st.session_state["selected_dashboard_type"] = "🌿 Dashboard Kuesioner 2: DASS-42"
                    st.rerun()
            else:
                st.caption("🔒 *Hasil rekapitulasi data agregat dan analisis statistik hanya dapat diakses oleh Administrator.*")

    # -------------------------------------------------------------
    # ALUR KUESIONER 3: MBTI (STEP 1: 20 PASANG, STEP 2: TINJAU, STEP 3: REPORT HASIL)
    # -------------------------------------------------------------
    elif selected_q == "mbti" and curr_step == 1:
        st.progress(50, text="Langkah 2 dari 3: Pengisian 20 Pasang Pernyataan MBTI (50% Selesai)")

        with st.container(border=True):
            st.markdown("#### 📌 Petunjuk Pengisian MBTI:")
            st.markdown("""
            Pada lembar berikut terdapat **dua pernyataan untuk setiap baris**. Pilihlah antara **Pernyataan A atau B**, **C atau D**, **E atau F**, serta **G atau H** dari masing-masing baris yang **paling menggambarkan diri Anda**.

            Isilah pilihan jawaban yang paling sesuai dengan diri Anda. **Tidak ada pilihan jawaban benar atau salah** dari tiap pilihan jawaban yang Anda pilih.
            """)

        all_mbti_items = [item for sec in MBTI_SECTIONS for item in sec["items"]]
        answered_mbti_cnt = sum(
            1 for item in all_mbti_items
            if st.session_state["answers_mbti"].get(item["id"]) is not None and str(st.session_state["answers_mbti"].get(item["id"])).strip() != ""
        )
        st.markdown(f"### 🧩 Pernyataan MBTI ({answered_mbti_cnt} dari {len(all_mbti_items)} telah dijawab)")
        st.divider()

        for sec in MBTI_SECTIONS:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, #f5f3ff 0%, #e0f2fe 100%); border-left: 4px solid #4c1d95; padding: 12px 18px; border-radius: 8px; margin: 18px 0 12px 0;">
                <div style="font-size: 11px; font-weight: 700; color: #4c1d95; text-transform: uppercase; letter-spacing: 0.5px;">🧩 {sec['title']}</div>
                <div style="font-size: 13.5px; color: #334155; margin-top: 2px;">Pilih salah satu pernyataan (<b>{sec['left_label']}</b> atau <b>{sec['right_label']}</b>) pada setiap baris.</div>
            </div>
            """, unsafe_allow_html=True)

            for item in sec["items"]:
                qid = item["id"]
                q_no = item["no"]
                opt_left = f"{sec['left_label']}: {item['left_text']}"
                opt_right = f"{sec['right_label']}: {item['right_text']}"
                radio_opts = [opt_left, opt_right]
                code_map = {opt_left: sec["left_code"], opt_right: sec["right_code"]}
                rev_map = {sec["left_code"]: opt_left, sec["right_code"]: opt_right}

                val_in_state = st.session_state.get(f"q_mbti_{qid}")
                if val_in_state in code_map:
                    st.session_state["answers_mbti"][qid] = code_map[val_in_state]
                    saved_code = code_map[val_in_state]
                else:
                    saved_code = st.session_state["answers_mbti"].get(qid, None)

                is_answered = saved_code in (sec["left_code"], sec["right_code"])
                card_class = "question-card answered" if is_answered else "question-card"
                status_badge = (
                    '<span class="status-badge-answered">✓ Sudah Dijawab</span>'
                    if is_answered
                    else '<span class="status-badge-unanswered">⏳ Belum Dijawab</span>'
                )

                with st.container():
                    st.markdown(f"""
                    <div class="{card_class}">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                            <div>
                                <span class="question-id-badge">{sec['key']}-{q_no}</span>
                                <span style="font-size: 11.5px; color: #64748b; font-weight: 600; margin-left: 6px;">• {sec['left_label']} vs {sec['right_label']}</span>
                            </div>
                            {status_badge}
                        </div>
                        <div class="question-text">Baris {q_no}: Pilih pernyataan yang paling menggambarkan diri Anda <span style="color:#ef4444;">*</span></div>
                    </div>
                    """, unsafe_allow_html=True)

                    cur_idx = radio_opts.index(rev_map[saved_code]) if saved_code in rev_map else None
                    sel_ans = st.radio(
                        f"Pilihan Baris {q_no}: *",
                        options=radio_opts,
                        index=cur_idx,
                        key=f"q_mbti_{qid}",
                        label_visibility="collapsed"
                    )
                    if sel_ans in code_map:
                        st.session_state["answers_mbti"][qid] = code_map[sel_ans]
                    else:
                        st.session_state["answers_mbti"].pop(qid, None)

                st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

        st.divider()
        col_mp, col_mn = st.columns([1, 1])
        with col_mp:
            if st.button("⬅️ Kembali ke Data Diri", use_container_width=True, key="btn_mbti_back_bio"):
                st.session_state["step"] = 0
                st.rerun()
        with col_mn:
            if st.button("Tinjau & Kirim ➡️", type="primary", use_container_width=True, key="btn_mbti_to_review"):
                missing_m = [
                    f"{sec['key']}-{item['no']}"
                    for sec in MBTI_SECTIONS
                    for item in sec["items"]
                    if item["id"] not in st.session_state["answers_mbti"]
                    or str(st.session_state["answers_mbti"][item["id"]]).strip() == ""
                ]
                if missing_m:
                    miss_str = ", ".join(missing_m[:6])
                    if len(missing_m) > 6:
                        miss_str += f" dan {len(missing_m) - 6} baris lainnya"
                    st.warning(f"⚠️ Masih ada **{len(missing_m)} baris pernyataan** MBTI yang belum dijawab ({miss_str}). Seluruh 20 baris wajib diisi.")
                else:
                    st.session_state["step"] = 2
                    st.rerun()

    elif selected_q == "mbti" and curr_step == 2:
        st.markdown("### 📋 Langkah 3 dari 3: Tinjau dan Kirim Jawaban MBTI")
        st.info("Seluruh 20 pasang pernyataan MBTI telah diisi. Silakan periksa ringkasan biodata sebelum mengirim dan melihat hasil tipe kepribadian Anda.")

        col1, col2 = st.columns([1, 1])
        with col1:
            with st.container(border=True):
                st.markdown("#### 👤 Ringkasan Biodata")
                st.write(f"**Asal Bidang:** `{st.session_state['biodata']['bidang']}`")
                st.write(f"**Nama / Inisial:** {st.session_state['biodata']['nama']}")
                st.write(f"**Jenis Kelamin:** {st.session_state['biodata']['gender']}")
                st.write(f"**Rentang Usia:** {st.session_state['biodata']['usia']}")
                st.write(f"**Masa Kerja:** {st.session_state['biodata']['masa_kerja']}")
                st.write(f"**Posisi / Jabatan:** {st.session_state['biodata']['jabatan']}")
                st.write(f"**Riwayat Penyakit:** {st.session_state['biodata']['riwayat_penyakit']}" + (f" ({st.session_state['biodata']['nama_penyakit']})" if st.session_state['biodata']['riwayat_penyakit'] == 'Ya' else ""))
                st.write(f"**BB / TB:** {st.session_state['biodata']['berat_badan']} kg / {st.session_state['biodata']['tinggi_badan']} cm")
                st.write(f"**Status Pernikahan:** {st.session_state['biodata']['status_perkawinan']}")

        with col2:
            with st.container(border=True):
                st.markdown("#### 📊 Kelengkapan Pengisian MBTI")
                answered_m = len(st.session_state["answers_mbti"])
                st.metric("Pasang Pernyataan MBTI", f"{answered_m} / 20", "100% Lengkap")
                st.caption("Setelah dikirim, hasil tipe kepribadian MBTI Anda akan langsung ditampilkan beserta penjelasannya dan disimpan ke spreadsheet.")

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        col_mb, col_ms = st.columns([1, 2])
        with col_mb:
            if st.button("⬅️ Kembali Periksa Jawaban MBTI", use_container_width=True, key="btn_mbti_back_q"):
                st.session_state["step"] = 1
                st.rerun()
        with col_ms:
            if st.button("🚀 Kirim & Lihat Hasil MBTI", type="primary", use_container_width=True, key="btn_mbti_submit"):
                all_m_ids = [item["id"] for sec in MBTI_SECTIONS for item in sec["items"]]
                missing_m = [qid for qid in all_m_ids if qid not in st.session_state["answers_mbti"] or not str(st.session_state["answers_mbti"][qid]).strip()]
                if missing_m:
                    st.error("⚠️ Terdapat pernyataan MBTI yang belum terisi lengkap. Mohon periksa kembali.")
                else:
                    with st.spinner("Menghitung tipe MBTI dan menyimpan ke spreadsheet..."):
                        res = save_mbti_response(st.session_state["biodata"], st.session_state["answers_mbti"])
                        st.session_state["submission_result"] = res
                        st.session_state["step"] = 3
                        st.rerun()

    elif selected_q == "mbti" and curr_step == 3:
        res = st.session_state.get("submission_result") or {}
        st.balloons()

        mbti_type = res.get("mbti_type", "----")
        counts = res.get("counts", {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0})
        id_resp = res.get("id_responden", "-")
        waktu_sekarang = datetime.now().strftime("%d %B %Y, %H:%M WIB")
        bidang_user = st.session_state.get("biodata", {}).get("bidang", "-")
        nama_user = st.session_state.get("biodata", {}).get("nama", "-")
        storage_info = "Tersinkronisasi ke Google Spreadsheet (Data_MBTI) & Database Lokal" if res.get("gsheet_saved") else "Tersimpan di Database Lokal Sistem (data_mbti.csv)"

        # Banner Report Hasil MBTI
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #4c1d95 0%, #2563eb 55%, #0d9488 100%); padding: 36px 28px; border-radius: 16px; color: white; text-align: center; margin-bottom: 24px; box-shadow: 0 8px 24px rgba(76, 29, 149, 0.25);">
            <div style="font-size: 14px; text-transform: uppercase; letter-spacing: 2px; color: #ddd6fe; font-weight: 700; margin-bottom: 8px;">🧩 Report Hasil Kuesioner MBTI</div>
            <div style="font-size: 56px; font-weight: 800; letter-spacing: 10px; color: #ffffff; margin: 6px 0;">{mbti_type}</div>
            <p style="color: #e0f2fe; font-size: 15px; margin: 8px auto 0 auto; max-width: 660px;">
                Terima kasih <b>{nama_user}</b>! Jawaban kuesioner MBTI Anda telah berhasil direkam dan disimpan ke sistem.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Ringkasan 4 Dimensi (Skor per Kutub)
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        dim_cards = [
            (col_m1, "E", "I", "Sumber Energi", "#3b82f6"),
            (col_m2, "S", "N", "Menerima Informasi", "#10b981"),
            (col_m3, "T", "F", "Mengambil Keputusan", "#f59e0b"),
            (col_m4, "J", "P", "Mengatur Kehidupan", "#8b5cf6"),
        ]
        for col_c, l_c, r_c, dim_lbl, col_hex in dim_cards:
            l_val = counts.get(l_c, 0)
            r_val = counts.get(r_c, 0)
            win = l_c if l_val >= r_val else r_c
            with col_c:
                st.markdown(f"""
                <div class="metric-card" style="border-top: 4px solid {col_hex}; text-align: center;">
                    <div class="metric-title">{dim_lbl}</div>
                    <div class="metric-value" style="color: {col_hex}; font-size: 32px;">{win}</div>
                    <div class="metric-subtitle"><b>{l_c}</b>: {l_val}/5 &nbsp;|&nbsp; <b>{r_c}</b>: {r_val}/5</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # Note Penjelasan 4 Dimensi MBTI (Sesuai teks yang diminta user)
        with st.container(border=True):
            st.markdown("#### 📝 Catatan & Penjelasan Hasil Tipe MBTI Anda")
            for note_item in MBTI_DIMENSION_NOTES:
                p_left, p_right = note_item["pair"]
                win_letter = p_left if counts.get(p_left, 0) >= counts.get(p_right, 0) else p_right
                left_style = "background:#eff6ff; border-left:4px solid #2563eb; padding:8px 12px; border-radius:6px; font-weight:600; color:#0f172a;" if win_letter == p_left else "padding:4px 12px; color:#64748b;"
                right_style = "background:#eff6ff; border-left:4px solid #2563eb; padding:8px 12px; border-radius:6px; font-weight:600; color:#0f172a;" if win_letter == p_right else "padding:4px 12px; color:#64748b;"
                left_badge = " ✅ *(Kecenderungan Anda)*" if win_letter == p_left else ""
                right_badge = " ✅ *(Kecenderungan Anda)*" if win_letter == p_right else ""

                st.markdown(f"**{note_item['title']}**")
                st.markdown(f"<div style='{left_style} margin-bottom:4px;'>- <b>{p_left}</b>: {note_item[p_left]}{left_badge}</div>", unsafe_allow_html=True)
                st.markdown(f"<div style='{right_style} margin-bottom:12px;'>- <b>{p_right}</b>: {note_item[p_right]}{right_badge}</div>", unsafe_allow_html=True)

            st.divider()
            st.caption(f"🏷️ ID Responden: `{id_resp}` | 🏢 Bidang: `{bidang_user}` | 🕒 Waktu: `{waktu_sekarang}`")
            st.caption(f"Status Penyimpanan: {storage_info}")

        st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)
        if st.button("📝 Kembali ke Pilihan Kuesioner / Responden Baru", use_container_width=True, type="primary", key="btn_mbti_new"):
            st.session_state["selected_questionnaire"] = None
            st.session_state["consent_given"] = False
            st.session_state["step"] = 0
            st.session_state["answers_mbti"] = {}
            st.session_state["submission_result"] = None
            st.rerun()

    # -------------------------------------------------------------
    # STEP 1 s/d 8: PENGISIAN 8 KATEGORI SURVEI (KUESIONER 1: PSIKOSOSIAL)
    # -------------------------------------------------------------
    elif 1 <= curr_step <= len(categories_list):
        category_index = curr_step - 1
        category_key = categories_list[category_index]
        meta = CATEGORY_METADATA.get(category_key, {
            "label": category_key,
            "short": category_key,
            "icon": "📝",
            "desc": ""
        })
        questions = SURVEY_QUESTIONS[category_key]

        # Progress bar
        progress_val = int((curr_step / 9) * 100)
        st.progress(progress_val, text=f"Langkah {curr_step + 1} dari 10: {meta['label']} ({progress_val}% Selesai)")

        # Section Header
        answered_in_cat = sum(1 for q in questions if st.session_state["answers"].get(q["id"]) is not None and str(st.session_state["answers"].get(q["id"])).strip() != "")

        st.markdown(f"### {meta['icon']} Bagian {curr_step}: {meta['label']}")
        st.caption(f"{meta['desc']} (Total: {len(questions)} butir pertanyaan • **{answered_in_cat} dari {len(questions)}** telah dijawab)")
        st.divider()

        # Iterate Questions
        unanswered_ids = []
        last_sub = None
        for idx, q in enumerate(questions, 1):
            qid = q["id"]
            code = q["code"]
            q_text = q["text"]
            sub_name = q.get("sub", "")
            sub_note = q.get("sub_note", "")

            # Ambil nilai tersimpan atau nilai terkini dari state
            val_in_state = st.session_state.get(f"q_{qid}")
            if val_in_state is not None:
                if isinstance(val_in_state, list):
                    saved_val = ", ".join(val_in_state) if val_in_state else None
                else:
                    saved_val = val_in_state
                if saved_val:
                    st.session_state["answers"][qid] = saved_val
            else:
                saved_val = st.session_state["answers"].get(qid, None)

            # Header Sub-Dimensi jika berganti
            sub_display = get_subdimension_display_name(sub_name) if sub_name else ""
            if sub_name and sub_name != last_sub:
                last_sub = sub_name
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #f0fdfa 0%, #e0f2fe 100%); border-left: 4px solid #0284c7; padding: 12px 18px; border-radius: 8px; margin: 22px 0 14px 0; box-shadow: 0 1px 3px rgba(0,0,0,0.03);">
                    <div style="font-size: 11px; font-weight: 700; color: #0284c7; text-transform: uppercase; letter-spacing: 0.5px;">📌 Sub-Dimensi</div>
                    <div style="font-size: 15px; font-weight: 700; color: #0f172a; margin-top: 2px;">{sub_display}</div>
                    {f"<div style='font-size: 12.5px; color: #475569; margin-top: 3px; font-style: italic;'>{sub_note}</div>" if sub_note else ""}
                </div>
                """, unsafe_allow_html=True)

            # Special case for 5M follow-up questions in Konflik & Perilaku Ofensif
            # If the preceding question was 'Tidak sama sekali', skip/auto-fill 5M
            is_5m_skipped = False
            if code == "5M":
                prev_idx = idx - 2
                if prev_idx >= 0:
                    prev_q = questions[prev_idx]
                    prev_ans = st.session_state["answers"].get(prev_q["id"])
                    if prev_ans in ("Tidak sama sekali", "Tidak ada sama sekali"):
                        is_5m_skipped = True
                        st.session_state["answers"][qid] = "Tidak Ada"
                        saved_val = "Tidak Ada"

            is_answered = is_5m_skipped or (saved_val is not None and str(saved_val).strip() != "")
            card_class = "question-card answered" if is_answered else "question-card"
            status_badge = (
                '<span class="status-badge-answered">✓ Sudah Dijawab</span>'
                if is_answered
                else '<span class="status-badge-unanswered">⏳ Belum Dijawab</span>'
            )

            with st.container():
                st.markdown(f"""
                <div class="{card_class}">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <div>
                            <span class="question-id-badge">{qid}</span>
                            <span style="font-size: 11.5px; color: #64748b; font-weight: 600; margin-left: 6px;">• {sub_display}</span>
                        </div>
                        {status_badge}
                    </div>
                    <div class="question-text">{idx}. {q_text} <span style="color:#ef4444;">*</span></div>
                </div>
                """, unsafe_allow_html=True)

                if is_5m_skipped:
                    st.info("ℹ️ Pertanyaan ini otomatis diisi 'Tidak Ada' karena pada pertanyaan sebelumnya Anda memilih 'Tidak sama sekali'.")
                elif code == "5M":
                    options = get_question_options(code)
                    default_list = []
                    if saved_val:
                        if isinstance(saved_val, list):
                            default_list = [x for x in saved_val if x in options]
                        else:
                            parts = [p.strip() for p in str(saved_val).split(",")]
                            default_list = [p for p in parts if p in options]
                    sel_ans = st.multiselect(
                        "Pilih pihak yang bersangkutan (dapat memilih lebih dari satu): *",
                        options=options,
                        default=default_list,
                        placeholder="-- Pilih pihak yang bersangkutan * --",
                        key=f"q_{qid}"
                    )
                    if sel_ans:
                        st.session_state["answers"][qid] = ", ".join(sel_ans)
                    else:
                        st.session_state["answers"].pop(qid, None)
                elif code == "8":
                    scale_options = [str(i) for i in range(11)]
                    cur_idx = scale_options.index(str(saved_val)) if saved_val is not None and str(saved_val) in scale_options else None
                    sel_ans = st.radio(
                        "Pilihan Skala 0 (Terburuk) hingga 10 (Terbaik): *",
                        options=scale_options,
                        index=cur_idx,
                        key=f"q_{qid}",
                        horizontal=True
                    )
                    if sel_ans is not None:
                        st.session_state["answers"][qid] = str(sel_ans)
                    else:
                        st.session_state["answers"].pop(qid, None)
                else:
                    options = get_question_options(code)
                    cur_idx = None
                    if saved_val in options:
                        cur_idx = options.index(saved_val)
                    
                    sel_ans = st.radio(
                        "Pilihan Jawaban: *",
                        options=options,
                        index=cur_idx,
                        key=f"q_{qid}",
                        horizontal=True
                    )
                    if sel_ans is not None:
                        st.session_state["answers"][qid] = sel_ans
                    else:
                        st.session_state["answers"].pop(qid, None)
                        unanswered_ids.append(f"No. {idx} ({qid})")

            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

        st.divider()
        col_prev, col_next = st.columns([1, 1])
        with col_prev:
            if st.button("⬅️ Sebelumnya", use_container_width=True):
                st.session_state["step"] = curr_step - 1
                st.rerun()

        with col_next:
            next_label = "Tinjau & Kirim ➡️" if curr_step == len(categories_list) else "Selanjutnya ➡️"
            if st.button(next_label, type="primary", use_container_width=True):
                missing = [q["id"] for q in questions if q["id"] not in st.session_state["answers"] or st.session_state["answers"][q["id"]] is None or str(st.session_state["answers"][q["id"]]).strip() == ""]
                if missing:
                    idx_map = {q["id"]: i for i, q in enumerate(questions, 1)}
                    missing_num_str = ", ".join([f"No. {idx_map[m]} ({m})" for m in missing[:5]])
                    if len(missing) > 5:
                        missing_num_str += f" dan {len(missing) - 5} butir lainnya"
                    st.warning(f"⚠️ Masih ada **{len(missing)} butir pertanyaan** pada bagian ini yang belum dijawab ({missing_num_str}). Seluruh pertanyaan wajib diisi sebelum melanjutkan.")
                else:
                    st.session_state["step"] = curr_step + 1
                    st.rerun()

    # -------------------------------------------------------------
    # STEP 9: RINGKASAN & KONFIRMASI PENGIRIMAN
    # -------------------------------------------------------------
    elif curr_step == 9:
        st.markdown("### 📋 Langkah 10 dari 10: Tinjau dan Kirim Jawaban Survei")
        st.info("Seluruh pertanyaan survei telah berhasil diisi. Silakan periksa ringkasan data sebelum menekan tombol Kirim.")

        col1, col2 = st.columns([1, 1])
        with col1:
            with st.container(border=True):
                st.markdown("#### 👤 Ringkasan Biodata")
                st.write(f"**Asal Bidang:** `{st.session_state['biodata']['bidang']}`")
                st.write(f"**Nama / Inisial:** {st.session_state['biodata']['nama']}")
                st.write(f"**Jenis Kelamin:** {st.session_state['biodata']['gender']}")
                st.write(f"**Rentang Usia:** {st.session_state['biodata']['usia']}")
                st.write(f"**Masa Kerja:** {st.session_state['biodata']['masa_kerja']}")
                st.write(f"**Posisi / Jabatan:** {st.session_state['biodata']['jabatan']}")
                st.write(f"**Riwayat Penyakit:** {st.session_state['biodata']['riwayat_penyakit']}" + (f" ({st.session_state['biodata']['nama_penyakit']})" if st.session_state['biodata']['riwayat_penyakit'] == 'Ya' else ""))
                st.write(f"**BB / TB:** {st.session_state['biodata']['berat_badan']} kg / {st.session_state['biodata']['tinggi_badan']} cm")
                st.write(f"**Status Pernikahan:** {st.session_state['biodata']['status_perkawinan']}")

        with col2:
            with st.container(border=True):
                st.markdown("#### 📊 Kelengkapan Pengisian")
                total_q1 = sum(len(qs) for qs in SURVEY_QUESTIONS.values())
                answered_q1 = len(st.session_state["answers"])
                
                st.metric("Butir Pertanyaan Survei", f"{answered_q1} / {total_q1}", "100% Lengkap")
                st.caption("Seluruh jawaban kuesioner siap diproses dan dikirimkan secara aman.")

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        col_back, col_submit = st.columns([1, 2])
        with col_back:
            if st.button("⬅️ Kembali Periksa Jawaban", use_container_width=True):
                st.session_state["step"] = len(categories_list)
                st.rerun()

        with col_submit:
            if st.button("🚀 Kirim Jawaban Survei Sekarang", type="primary", use_container_width=True):
                missing_q1 = [q["id"] for qs in SURVEY_QUESTIONS.values() for q in qs if q["id"] not in st.session_state["answers"] or st.session_state["answers"][q["id"]] is None or str(st.session_state["answers"][q["id"]]).strip() == ""]
                
                if missing_q1:
                    st.error("⚠️ Terdapat butir pertanyaan yang belum terisi lengkap. Mohon periksa kembali kuesioner Anda sebelum mengirim.")
                else:
                    with st.spinner("Menyimpan jawaban ke database..."):
                        res = save_survey_response(st.session_state["biodata"], st.session_state["answers"])
                        st.session_state["submission_result"] = res
                        st.session_state["step"] = 10
                        st.rerun()

    # -------------------------------------------------------------
    # STEP 10: HALAMAN TERIMA KASIH (SELESAI PENGISIAN)
    # -------------------------------------------------------------
    elif curr_step == 10:
        res = st.session_state["submission_result"]
        st.balloons()

        # Banner Utama Terima Kasih
        st.markdown("""
        <div style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); padding: 36px 28px; border-radius: 16px; color: white; text-align: center; margin-bottom: 24px; box-shadow: 0 4px 18px rgba(16, 185, 129, 0.22);">
            <div style="font-size: 56px; margin-bottom: 10px;">🎉</div>
            <h2 style="color: white; margin: 0 0 10px 0; font-size: 26px; font-weight: 700;">Terima Kasih Atas Partisipasi Anda!</h2>
            <p style="color: #ecfdf5; font-size: 15.5px; margin: 0 auto; max-width: 680px; line-height: 1.6;">
                Jawaban kuesioner Anda pada <b>Survei Faktor Psikososial dan Stress Kerja</b> telah berhasil dikirim dan tersimpan dengan aman ke dalam sistem database.
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Informasi Tanda Terima Pengisian (Receipt Information)
        id_resp = res.get("id_responden", "-") if res else "-"
        waktu_sekarang = datetime.now().strftime("%d %B %Y, %H:%M WIB")
        bidang_user = st.session_state.get("biodata", {}).get("bidang", "-")
        storage_info = "Tersinkronisasi ke Google Spreadsheet & Database Lokal" if (res and res.get("gsheet_saved")) else "Tersimpan di Database Lokal Sistem"

        col_r1, col_r2, col_r3 = st.columns(3)
        with col_r1:
            st.markdown(f"""
            <div class="metric-card" style="border-left: 4px solid #10b981;">
                <div class="metric-title">🏷️ ID Responden</div>
                <div class="metric-value" style="font-size: 22px;">{id_resp}</div>
                <div class="metric-subtitle">Nomor bukti pengisian survei</div>
            </div>
            """, unsafe_allow_html=True)

        with col_r2:
            st.markdown(f"""
            <div class="metric-card" style="border-left: 4px solid #3b82f6;">
                <div class="metric-title">🏢 Asal Bidang Kerja</div>
                <div class="metric-value" style="font-size: 18px; word-break: break-word;">{bidang_user}</div>
                <div class="metric-subtitle">Unit / Bidang Responden</div>
            </div>
            """, unsafe_allow_html=True)

        with col_r3:
            st.markdown(f"""
            <div class="metric-card" style="border-left: 4px solid #f59e0b;">
                <div class="metric-title">🕒 Waktu Pengiriman</div>
                <div class="metric-value" style="font-size: 17px;">{waktu_sekarang}</div>
                <div class="metric-subtitle">Status: Berhasil Terkirim</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # Informasi Tambahan & Jaminan Kerahasiaan
        with st.container(border=True):
            st.markdown("#### ℹ️ Catatan & Informasi untuk Responden")
            st.markdown("""
            Terima kasih atas partisipasi Bapak/Ibu dalam kegiatan Survei Pemetaan Faktor Psikososial Pegawai di lingkungan Direktorat Pengujian, Promosi, dan Pengendalian Keselamatan dan Kesehatan Kerja, Kementerian Ketenagakerjaan. Kegiatan ini bertujuan untuk memperoleh gambaran objektif mengenai kondisi lingkungan kerja serta aspek psikososial pegawai seperti tuntutan pekerjaan, dukungan rekan kerja dan pimpinan, serta dinamika organisasi, yang selanjutnya akan digunakan sebagai dasar perumusan kebijakan dan program pengendalian faktor psikososial.

            Seluruh data dan jawaban yang Bapak/Ibu berikan dijaga kerahasiaannya, bersifat anonim, dan tidak digunakan untuk penilaian kinerja individu. Hasil survei ini akan diolah serta dianalisis secara agregat (kelompok) dan hanya dimanfaatkan untuk kepentingan evaluasi lingkungan kerja serta pengembangan organisasi.

            Partisipasi Bapak/Ibu sangat berarti dalam mendukung komitmen Direktorat Pengujian, Promosi, dan Pengendalian Keselamatan dan Kesehatan Kerja untuk menciptakan tempat kerja yang aman, sehat, nyaman, dan produktif, serta menjadi bagian dari upaya bersama membangun budaya K3 yang peduli terhadap kesejahteraan psikososial seluruh pegawai.
            """)
            st.caption(f"Status Sistem: {storage_info}")

        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

        # Tombol Aksi
        col_act1, col_act2 = st.columns([1, 1])
        with col_act1:
            if st.button("📝 Kembali ke Pilihan Kuesioner / Responden Baru", use_container_width=True, type="primary"):
                st.session_state["selected_questionnaire"] = None
                st.session_state["consent_given"] = False
                st.session_state["step"] = 0
                st.session_state["answers"] = {}
                st.session_state["submission_result"] = None
                st.rerun()

        with col_act2:
            if st.session_state.get("is_admin", False):
                if st.button("📊 Buka Dashboard Analisis (Mode Admin)", use_container_width=True):
                    st.session_state["active_menu"] = "📊 Dashboard Hasil Survei"
                    st.rerun()
            else:
                st.caption("🔒 *Hasil rekapitulasi data agregat dan analisis statistik hanya dapat diakses oleh Administrator.*")

# =====================================================================
# 5. HALAMAN 2: DASHBOARD ANALISIS & REKAPITULASI
# =====================================================================
elif menu == "📊 Dashboard Hasil Survei":
    
    # Verifikasi Hak Akses Admin
    if not st.session_state.get("is_admin", False):
        st.error("🔒 Akses Ditolak: Halaman Dashboard rekapitulasi hanya dapat diakses oleh Administrator.")
        with st.container(border=True):
            st.markdown("### 🔐 Masukkan Kode Akses Admin")
            st.write("Silakan masukkan kode akses administrator untuk membuka dashboard hasil survei dan rekapitulasi data responden.")
            direct_code = st.text_input("Kode Akses Administrator:", type="password", key="direct_login_code_dashboard")
            if st.button("Buka Dashboard Sekarang", type="primary"):
                if direct_code.strip() == ADMIN_ACCESS_CODE:
                    st.session_state["is_admin"] = True
                    st.session_state["active_menu"] = "📊 Dashboard Hasil Survei"
                    st.rerun()
                else:
                    st.error("❌ Kode akses yang Anda masukkan salah.")
        st.stop()
    
    # Pemilih Dashboard (Kuesioner 1: Psikososial vs Kuesioner 2: DASS-42)
    dash_type_opts = ["🧠 Dashboard Kuesioner 1: Psikososial", "🌿 Dashboard Kuesioner 2: DASS-42"]
    cur_dash_type = st.session_state.get("selected_dashboard_type", dash_type_opts[0])
    cur_dash_idx = dash_type_opts.index(cur_dash_type) if cur_dash_type in dash_type_opts else 0
    selected_dash_type = st.radio(
        "Pilih Dashboard Kuesioner:",
        options=dash_type_opts,
        index=cur_dash_idx,
        horizontal=True,
        key="dashboard_questionnaire_selector"
    )
    st.session_state["selected_dashboard_type"] = selected_dash_type
    st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

    if selected_dash_type == "🌿 Dashboard Kuesioner 2: DASS-42":
        render_dass42_dashboard()
        st.stop()

    # Load dataset (Kuesioner 1: Psikososial)
    df, source_info = load_data()

    # Header Dashboard
    st.markdown(f"""
    <div class="hero-banner">
        <h1>📊 Dashboard Analisis Psikologi Kerja</h1>
        <p>Visualisasi rekapitulasi skor per bidang kerja, profil dimensi psikososial, dan analisis risiko kesehatan kerja.</p>
    </div>
    """, unsafe_allow_html=True)

    # Info Sumber Data & Validitas
    valid_count = int((df["Status_Validitas"] == "Valid").sum()) if "Status_Validitas" in df.columns else len(df)
    invalid_count = int((df["Status_Validitas"] == "Tidak Valid").sum()) if "Status_Validitas" in df.columns else 0
    st.markdown(f"**Sumber Data Terkoneksi:** `{source_info}` | Total: **{len(df)} Responden** (🟢 Valid: **{valid_count}**, 🔴 Tidak Valid: **{invalid_count}**)")

    # -------------------------------------------------------------
    # FILTER BAR
    # -------------------------------------------------------------
    with st.container(border=True):
        col_f1, col_f2, col_f3, col_f4, col_f5, col_f6 = st.columns([1.1, 1.1, 1, 1, 0.9, 1.1])
        
        with col_f1:
            all_bidang = list(df["Bidang"].unique()) if "Bidang" in df.columns else BIDANG_OPTIONS
            selected_bidang_filter = st.multiselect(
                "Filter Asal Bidang:",
                options=all_bidang,
                default=all_bidang
            )
        
        with col_f2:
            available_jabatan = [j for j in JABATAN_OPTIONS if "Jabatan" in df.columns and j in df["Jabatan"].unique()]
            extra_jabatan = [j for j in df["Jabatan"].dropna().unique() if j and j not in available_jabatan] if "Jabatan" in df.columns else []
            all_jabatan = available_jabatan + extra_jabatan
            if not all_jabatan:
                all_jabatan = JABATAN_OPTIONS
            selected_jabatan_filter = st.multiselect(
                "Filter Posisi / Jabatan:",
                options=all_jabatan,
                default=all_jabatan
            )

        with col_f3:
            age_col = "Rentang_Usia" if "Rentang_Usia" in df.columns else ("Usia" if "Usia" in df.columns else None)
            all_usia = list(df[age_col].dropna().unique()) if age_col else []
            selected_usia_filter = st.multiselect(
                "Filter Rentang Usia:",
                options=all_usia,
                default=all_usia
            )

        with col_f4:
            all_masa_kerja = list(df["Masa_Kerja"].dropna().unique()) if "Masa_Kerja" in df.columns else []
            selected_masa_kerja_filter = st.multiselect(
                "Filter Masa Kerja:",
                options=all_masa_kerja,
                default=all_masa_kerja
            )

        with col_f5:
            all_gender = list(df["Jenis_Kelamin"].dropna().unique()) if "Jenis_Kelamin" in df.columns else []
            selected_gender_filter = st.multiselect(
                "Filter Jenis Kelamin:",
                options=all_gender,
                default=all_gender
            )

        with col_f6:
            validity_filter = st.selectbox(
                "Filter Validitas Data:",
                options=["Hanya Data Valid (Default)", "Semua Data", "Hanya Data Tidak Valid"],
                index=0
            )

    # Terapkan Filter
    df_filtered = df.copy()
    if "Status_Validitas" in df_filtered.columns:
        if validity_filter == "Hanya Data Valid (Default)":
            df_filtered = df_filtered[df_filtered["Status_Validitas"] == "Valid"]
        elif validity_filter == "Hanya Data Tidak Valid":
            df_filtered = df_filtered[df_filtered["Status_Validitas"] == "Tidak Valid"]
    if selected_bidang_filter:
        df_filtered = df_filtered[df_filtered["Bidang"].isin(selected_bidang_filter)]
    if selected_jabatan_filter and "Jabatan" in df_filtered.columns:
        df_filtered = df_filtered[df_filtered["Jabatan"].isin(selected_jabatan_filter)]
    if selected_usia_filter and age_col:
        df_filtered = df_filtered[df_filtered[age_col].isin(selected_usia_filter)]
    if selected_masa_kerja_filter:
        df_filtered = df_filtered[df_filtered["Masa_Kerja"].isin(selected_masa_kerja_filter)]
    if selected_gender_filter:
        df_filtered = df_filtered[df_filtered["Jenis_Kelamin"].isin(selected_gender_filter)]

    if df_filtered.empty:
        st.warning("⚠️ Tidak ada data yang sesuai dengan kombinasi filter yang dipilih.")
    else:
        # Selector Tampilan Halaman Dashboard: HOOK vs DETAIL
        current_view_idx = 1 if st.session_state.get("dash_view_mode") == "detail" else 0
        dash_view = st.radio(
            "Pilih Mode Tampilan Visualisasi:",
            options=["🪝 Halaman Hook (Ringkasan Eksekutif & Pop-Up Card)", "📊 Halaman Detail (Analisis Mendalam & Seluruh Grafik)"],
            index=current_view_idx,
            horizontal=True
        )
        st.session_state["dash_view_mode"] = "detail" if "Detail" in dash_view else "hook"
        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

        if st.session_state["dash_view_mode"] == "hook":
            render_hook_dashboard(df_filtered, df)
        else:
            # METRIC CARDS
            total_resp = len(df_filtered)
            avg_overall = round(df_filtered["Skor_Rata_Rata_Total"].mean(), 1) if "Skor_Rata_Rata_Total" in df_filtered.columns else 0.0
            avg_health = round(df_filtered["Skor_Kesehatan_Wellbeing"].mean(), 1) if "Skor_Kesehatan_Wellbeing" in df_filtered.columns else 0.0
            avg_demands = round(df_filtered["Skor_Tuntutan_Kerja"].mean(), 1) if "Skor_Tuntutan_Kerja" in df_filtered.columns else 0.0

            col_m1, col_m2, col_m3 = st.columns(3)
            with col_m1:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">👥 Total Responden</div>
                    <div class="metric-value">{total_resp}</div>
                    <div class="metric-subtitle">Responden terfilter</div>
                </div>
                """, unsafe_allow_html=True)

            with col_m2:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">⏳ Tuntutan Pekerjaan</div>
                    <div class="metric-value">{avg_demands} <span style="font-size:16px;color:#64748b;">/100</span></div>
                    <div class="metric-subtitle">Rata-rata skor tuntutan kerja</div>
                </div>
                """, unsafe_allow_html=True)

            with col_m3:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-title">❤️ Kesehatan & Well-being</div>
                    <div class="metric-value">{avg_health} <span style="font-size:16px;color:#64748b;">/100</span></div>
                    <div class="metric-subtitle">Indeks kesejahteraan fisik/mental</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

            # -------------------------------------------------------------
            # GRAFIK 1: DIAGRAM BATANG PROFIL 8 DIMENSI
            # -------------------------------------------------------------
            col_g1, col_g2 = st.columns([3, 2])

            with col_g1:
                with st.container(border=True):
                    st.markdown("#### 📊 Profil Rata-Rata 8 Dimensi Psikososial")
                    st.caption(f"Diagram batang skor rata-rata pada 8 dimensi psikososial (skala 0 - 100) ({len(df_filtered)} Responden).")

                    dim_names = [CATEGORY_METADATA[k]["short"] for k in categories_list]
                    dim_cols = [DIMENSION_COLUMNS[k] for k in categories_list]
                    
                    filtered_avgs = [round(df_filtered[col].mean(), 1) if col in df_filtered.columns else 0.0 for col in dim_cols]

                    fig_profile_bar = go.Figure()

                    fig_profile_bar.add_trace(go.Bar(
                        x=dim_names,
                        y=filtered_avgs,
                        name='Rata-Rata Skor',
                        marker=dict(
                            color='#0d9488',
                            line=dict(color='#0f766e', width=1.5)
                        ),
                        text=[f"<b>{v:.1f}</b>" for v in filtered_avgs],
                        textposition='outside',
                        textfont=dict(size=11, color='#0f172a'),
                        cliponaxis=False,
                        hovertemplate="<b>%{x}</b><br>Skor Rata-Rata: <b>%{y:.1f}</b> / 100<extra></extra>"
                    ))

                    fig_profile_bar.update_layout(
                        yaxis=dict(range=[0, 115], title="Skor Rata-Rata (0 - 100)", gridcolor="#f1f5f9"),
                        xaxis=dict(title="", tickangle=-25, tickfont=dict(size=11)),
                        showlegend=False,
                        height=380,
                        margin=dict(l=20, r=20, t=30, b=50),
                        plot_bgcolor="white",
                        paper_bgcolor="white"
                    )

                    st.plotly_chart(fig_profile_bar, use_container_width=True)

            with col_g2:
                with st.container(border=True):
                    st.markdown("#### 🍩 Distribusi Responden per Bidang")
                    st.caption("Proporsi dan jumlah responden terfilter berdasarkan bidang kerja.")

                    if "Bidang" in df_filtered.columns and not df_filtered.empty:
                        bidang_counts = df_filtered["Bidang"].value_counts().reset_index()
                        bidang_counts.columns = ["Bidang", "Jumlah"]
                        total_pengisi = len(df_filtered)

                        fig_donut = px.pie(
                            bidang_counts,
                            names="Bidang",
                            values="Jumlah",
                            hole=0.45,
                            color="Bidang",
                            color_discrete_map=BIDANG_COLOR_MAP
                        )
                        fig_donut.update_traces(
                            textposition='inside',
                            texttemplate="<b>%{label}</b><br>%{value} orang<br>(%{percent})",
                            hovertemplate="<b>%{label}</b><br>Jumlah Pengisi: <b>%{value} orang</b><br>Proporsi: <b>%{percent}</b><extra></extra>"
                        )
                        fig_donut.update_layout(
                            height=380,
                            margin=dict(l=10, r=10, t=30, b=20),
                            showlegend=False,
                            annotations=[dict(text=f"Total Pengisi<br><b>{total_pengisi}</b>", x=0.5, y=0.5, font_size=13, showarrow=False, font=dict(color="#0f172a"))]
                        )
                        st.plotly_chart(fig_donut, use_container_width=True)
                    else:
                        st.info("Belum ada data distribusi bidang.")

            # -------------------------------------------------------------
            # GRAFIK 2: PERBANDINGAN SKOR DIMENSI ANTAR BIDANG + RINCIAN SUB-DIMENSI
            # -------------------------------------------------------------
            with st.container(border=True):
                st.markdown("#### 📊 Rata-Rata Dimensi Antar Bidang Kerja")
                st.caption("Bandingkan skor rata-rata dimensi antar bidang kerja, filter per bidang/dimensi, serta masuk ke bidang tertentu untuk melihat rincian per sub-dimensi.")

                available_bidang_in_df = [b for b in BIDANG_OPTIONS if "Bidang" in df_filtered.columns and b in df_filtered["Bidang"].unique()]
                extra_bidang = [b for b in df_filtered["Bidang"].dropna().unique() if b not in available_bidang_in_df] if "Bidang" in df_filtered.columns else []
                bidang_opts_comp = available_bidang_in_df + extra_bidang

                col_cmp_f1, col_cmp_f2 = st.columns([1.2, 1.8])
                with col_cmp_f1:
                    bidang_mode_opts = ["Semua Bidang", "Pilih Beberapa Bidang..."] + bidang_opts_comp
                    selected_bidang_mode = st.selectbox(
                        "🏢 Filter Per Bidang:",
                        options=bidang_mode_opts,
                        key="dash_comp_bidang_mode"
                    )
                with col_cmp_f2:
                    selected_dims_comp = st.multiselect(
                        "📁 Filter Dimensi Faktor Psikososial:",
                        options=categories_list,
                        default=categories_list,
                        format_func=lambda x: CATEGORY_METADATA.get(x, {}).get("short", x),
                        key="dash_comp_dim_multiselect"
                    )

                if selected_bidang_mode == "Semua Bidang":
                    active_bidang_list = bidang_opts_comp
                elif selected_bidang_mode == "Pilih Beberapa Bidang...":
                    active_bidang_list = st.multiselect(
                        "Pilih Bidang Kerja yang Dibandingkan:",
                        options=bidang_opts_comp,
                        default=bidang_opts_comp[:2] if len(bidang_opts_comp) >= 2 else bidang_opts_comp,
                        key="dash_comp_bidang_multi"
                    )
                else:
                    active_bidang_list = [selected_bidang_mode]

                active_dims_list = selected_dims_comp if selected_dims_comp else categories_list

                if not active_bidang_list:
                    st.info("Pilih minimal satu bidang kerja pada filter di atas untuk menampilkan visualisasi.")
                else:
                    comparison_rows = []
                    for b in active_bidang_list:
                        b_df = df_filtered[df_filtered["Bidang"] == b] if "Bidang" in df_filtered.columns else pd.DataFrame()
                        if not b_df.empty:
                            for k in active_dims_list:
                                col = DIMENSION_COLUMNS[k]
                                short_name = CATEGORY_METADATA[k]["short"]
                                val = round(b_df[col].mean(), 1) if col in b_df.columns else 0.0
                                comparison_rows.append({
                                    "Bidang": b,
                                    "Dimensi": short_name,
                                    "Skor": val
                                })

                    if not comparison_rows:
                        st.warning("Tidak ada data responden untuk kombinasi bidang dan filter yang dipilih.")
                    else:
                        df_comp = pd.DataFrame(comparison_rows)

                        # Visualisasi Tambahan: Baris Kartu Dimensi Tertinggi dari Setiap Bidang
                        if len(active_bidang_list) > 1:
                            st.markdown("##### 🏆 Dimensi Tertinggi dari Masing-Masing Bidang:")
                            col_top_b = st.columns(min(len(active_bidang_list), 5))
                            for b_i, b_name in enumerate(active_bidang_list):
                                b_df_sub = df_filtered[df_filtered["Bidang"] == b_name] if "Bidang" in df_filtered.columns else pd.DataFrame()
                                if not b_df_sub.empty:
                                    top_k, top_v = None, -1.0
                                    for k in categories_list:
                                        col_k = DIMENSION_COLUMNS.get(k)
                                        if col_k and col_k in b_df_sub.columns:
                                            m_val = b_df_sub[col_k].mean()
                                            if pd.notna(m_val) and m_val > top_v:
                                                top_v = m_val
                                                top_k = k
                                    if top_k:
                                        b_target_c = col_top_b[b_i % len(col_top_b)]
                                        b_color = BIDANG_COLOR_MAP.get(b_name, "#3b82f6")
                                        short_k = CATEGORY_METADATA.get(top_k, {}).get("short", top_k)
                                        icon_k = CATEGORY_METADATA.get(top_k, {}).get("icon", "📁")
                                        with b_target_c:
                                            with st.container(border=True):
                                                st.markdown(f"""
                                                <div style="font-size: 11px; font-weight: 700; color: {b_color}; margin-bottom: 2px;">🏢 {b_name}</div>
                                                <div style="font-size: 18px; font-weight: 800; color: #0f172a; line-height: 1.2;">{top_v:.1f} <span style="font-size:12px;color:#64748b;">/100</span></div>
                                                <div style="font-size: 12px; font-weight: 600; color: #1e3a8a; margin-top: 3px;">{icon_k} {short_k}</div>
                                                <div style="font-size: 11px; color: #64748b;">Kategori: <b>{get_score_level(top_v)}</b></div>
                                                """, unsafe_allow_html=True)
                            st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

                        if len(active_bidang_list) == 1:
                            single_bidang = active_bidang_list[0]
                            b_count = len(df_filtered[df_filtered["Bidang"] == single_bidang]) if "Bidang" in df_filtered.columns else 0
                            fig_bar = px.bar(
                                df_comp,
                                x="Dimensi",
                                y="Skor",
                                color="Bidang",
                                color_discrete_map=BIDANG_COLOR_MAP,
                                text="Skor",
                                title=f"Profil Skor Dimensi Faktor Psikososial — Bidang {single_bidang} ({b_count} Responden)"
                            )
                            fig_bar.update_layout(showlegend=False)
                        else:
                            fig_bar = px.bar(
                                df_comp,
                                x="Dimensi",
                                y="Skor",
                                color="Bidang",
                                barmode="group",
                                color_discrete_map=BIDANG_COLOR_MAP,
                                text="Skor",
                                title="Rata-Rata Dimensi Antar Bidang Kerja Terpilih"
                            )
                            fig_bar.update_layout(
                                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                            )

                        fig_bar.update_traces(textposition="outside", cliponaxis=False, textfont=dict(size=10.5))
                        fig_bar.update_layout(
                            yaxis=dict(range=[0, 112], title="Skor Rata-Rata (0 - 100)", gridcolor="#f1f5f9"),
                            xaxis=dict(title="", tickangle=-15),
                            height=440,
                            margin=dict(l=20, r=20, t=65, b=50),
                            plot_bgcolor="white",
                            paper_bgcolor="white"
                        )
                        st.plotly_chart(fig_bar, use_container_width=True)

                        # RINCIAN PER SUB-DIMENSI
                        st.divider()
                        if len(active_bidang_list) == 1:
                            single_bidang = active_bidang_list[0]
                            df_single_b = df_filtered[df_filtered["Bidang"] == single_bidang]
                            st.markdown(f"##### 🔬 Rincian Per Sub-Dimensi Faktor Psikososial — Bidang {single_bidang}")
                            st.caption("Detail skor per sub-dimensi Faktor Psikososial di dalam bidang yang dipilih beserta status risiko Favorable/Unfavorable.")

                            subdim_cat_opts = ["SEMUA"] + categories_list
                            selected_cat_inside = st.selectbox(
                                "📁 Pilih Dimensi untuk Melihat Sub-Dimensi:",
                                options=subdim_cat_opts,
                                index=1,
                                format_func=lambda x: f"📋 Semua Dimensi ({len(SUBDIMENSION_COLUMNS)} Sub-Dimensi)" if x == "SEMUA" else f"{CATEGORY_METADATA.get(x, {}).get('icon', '📁')} {CATEGORY_METADATA.get(x, {}).get('label', x)}",
                                key="dash_comp_inside_subdim_cat"
                            )

                            cats_to_show = categories_list if selected_cat_inside == "SEMUA" else [selected_cat_inside]
                            sub_items, sub_tbl = collect_subdimension_items_from_df(df_single_b, cats_to_show)
                            cat_title = f"Semua Dimensi ({len(SUBDIMENSION_COLUMNS)} Sub-Dimensi)" if selected_cat_inside == "SEMUA" else CATEGORY_METADATA.get(selected_cat_inside, {}).get("label", selected_cat_inside)

                            fig_inside_sub = build_subdimension_hbar_chart(
                                sub_items,
                                title_text=f"Sub-Dimensi Faktor Psikososial: {cat_title} — {single_bidang}",
                                xaxis_title="Skor Rata-Rata Sub-Dimensi (0 - 100)"
                            )
                            st.plotly_chart(fig_inside_sub, use_container_width=True)
                            with st.expander(f"📋 Tabel Rincian Skor ({len(sub_tbl)} Sub-Dimensi)", expanded=(selected_cat_inside != "SEMUA")):
                                st.dataframe(pd.DataFrame(sub_tbl), use_container_width=True, hide_index=True)
                        else:
                            with st.expander("🔍 Bandingkan Per Sub-Dimensi Antar Bidang Terpilih", expanded=False):
                                st.caption("Pilih satu dimensi faktor psikososial untuk membandingkan skor setiap sub-dimensi antar bidang terpilih.")
                                comp_sub_cat = st.selectbox(
                                    "📁 Pilih Dimensi Faktor Psikososial:",
                                    options=categories_list,
                                    format_func=lambda x: f"{CATEGORY_METADATA.get(x, {}).get('icon', '📁')} {CATEGORY_METADATA.get(x, {}).get('label', x)}",
                                    key="dash_comp_multi_subdim_cat"
                                )
                                subs_for_cat = SUBDIMENSIONS_BY_CATEGORY.get(comp_sub_cat, [])
                                sub_comp_rows = []
                                for b in active_bidang_list:
                                    b_df = df_filtered[df_filtered["Bidang"] == b] if "Bidang" in df_filtered.columns else pd.DataFrame()
                                    if not b_df.empty:
                                        for s_name in subs_for_cat:
                                            col_s = SUBDIMENSION_COLUMNS.get(s_name)
                                            val = round(pd.to_numeric(b_df[col_s], errors="coerce").dropna().mean(), 1) if col_s and col_s in b_df.columns else 0.0
                                            lbl = SUBDIMENSION_LABELS.get(s_name, {"en": s_name, "id": s_name})
                                            sub_comp_rows.append({
                                                "Bidang": b,
                                                "Sub-Dimensi": f"{lbl['en']} ({lbl['id']})",
                                                "Skor": val
                                            })
                                if sub_comp_rows:
                                    df_sub_comp = pd.DataFrame(sub_comp_rows)
                                    fig_sub_comp = px.bar(
                                        df_sub_comp,
                                        y="Sub-Dimensi",
                                        x="Skor",
                                        color="Bidang",
                                        barmode="group",
                                        orientation="h",
                                        color_discrete_map=BIDANG_COLOR_MAP,
                                        text="Skor",
                                        title=f"Sub-Dimensi: {CATEGORY_METADATA.get(comp_sub_cat, {}).get('label', comp_sub_cat)}"
                                    )
                                    fig_sub_comp.update_traces(textposition="outside", cliponaxis=False, textfont=dict(size=10))
                                    fig_sub_comp.update_layout(
                                        xaxis=dict(range=[0, 115], title="Skor Rata-Rata (0 - 100)", gridcolor="#f1f5f9"),
                                        yaxis=dict(title="", autorange="reversed"),
                                        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                                        height=max(420, len(subs_for_cat) * 85),
                                        margin=dict(l=20, r=40, t=70, b=40),
                                        plot_bgcolor="white",
                                        paper_bgcolor="white"
                                    )
                                    st.plotly_chart(fig_sub_comp, use_container_width=True)

            st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

            # -------------------------------------------------------------
            # GRAFIK: ANALISIS MENDALAM SKOR SUB-DIMENSI
            # -------------------------------------------------------------
            with st.container(border=True):
                st.markdown("#### 🔬 Visualisasi Horizontal Barchart per Sub-Bidang")
                st.caption("Pilih asal bidang kerja dan dimensi utama untuk menganalisis skor profil sub-dimensi dalam bentuk grafik batang horizontal.")

                st.info("""
                📌 **Ketentuan Penilaian Sub-Bidang**:
                * **Rumus Skor Sub-Bidang**: $\\text{Skor} = \\frac{\\sum \\text{Skor Butir}}{\\text{Jumlah Butir}}$
                * **Rentang Kategori**: **Rendah** (0 - 33,33) | **Sedang** (33,34 - 66,66) | **Tinggi** (66,67 - 100)
                * **Sifat Favorable**: Skor Tinggi = 🟢 **Baik / Risiko Rendah**, Skor Rendah = 🔴 **Kurang / Risiko Tinggi**
                * **Sifat Unfavorable**: Skor Rendah = 🟢 **Baik / Risiko Rendah**, Skor Tinggi = 🔴 **Bahaya / Risiko Tinggi**
                """)

                col_d1, col_d2 = st.columns(2)
                with col_d1:
                    bidang_selector_options = ["Semua Bidang (Rata-rata Keseluruhan)"] + BIDANG_OPTIONS
                    selected_bidang_dash = st.selectbox(
                        "🏢 Pilih Asal Bidang Kerja:",
                        options=bidang_selector_options,
                        key="dash_selected_bidang_filter"
                    )

                with col_d2:
                    selected_sub_category = st.selectbox(
                        "📁 Pilih Dimensi Utama (Kategori):",
                        options=categories_list,
                        format_func=lambda x: f"{CATEGORY_METADATA.get(x, {}).get('icon', '📁')} {CATEGORY_METADATA.get(x, {}).get('label', x)}",
                        key="dash_selected_sub_cat"
                    )

                # Filter data sesuai bidang yang dipilih
                if selected_bidang_dash == "Semua Bidang (Rata-rata Keseluruhan)":
                    df_scope = df_filtered
                    scope_label = "Seluruh Bidang (Rata-rata Keseluruhan)"
                else:
                    df_scope = df_filtered[df_filtered["Bidang"] == selected_bidang_dash] if "Bidang" in df_filtered.columns else pd.DataFrame()
                    scope_label = f"Bidang {selected_bidang_dash}"

                subs_in_cat = SUBDIMENSIONS_BY_CATEGORY.get(selected_sub_category, [])
                c_meta = CATEGORY_METADATA.get(selected_sub_category, {"label": selected_sub_category, "icon": "📁"})

                if df_scope.empty:
                    st.warning(f"Belum ada data responden untuk {scope_label}.")
                elif subs_in_cat:
                    chart_items, tbl_rows = collect_subdimension_items_from_df(df_scope, [selected_sub_category])
                    fig_sub_hbar = build_subdimension_hbar_chart(
                        chart_items,
                        title_text=f"📊 Barchart Horizontal: {c_meta.get('label', selected_sub_category)} — {scope_label}",
                        xaxis_title="Skor Rata-Rata Sub-Bidang (0 - 100)"
                    )
                    st.plotly_chart(fig_sub_hbar, use_container_width=True)

                    # Tabel Rincian Data Native Streamlit
                    st.markdown(f"**Tabel Rincian Skor ({len(subs_in_cat)} Sub-Bidang):**")
                    st.dataframe(pd.DataFrame(tbl_rows), use_container_width=True, hide_index=True)

            st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

            # -------------------------------------------------------------
            # TABEL DATA LENGKAP & EXPORT KE EXCEL / CSV
            # -------------------------------------------------------------
            with st.container(border=True):
                st.markdown("#### 📑 Rekapitulasi Data Responden")
            
                summary_cols = (
                    ["ID_Responden", "Status_Validitas", "Skor_Validitas", "Waktu_Pengisian", "Bidang", "Nama_Inisial", "Jenis_Kelamin", "Rentang_Usia", "Masa_Kerja", "Jabatan"]
                    + list(DIMENSION_COLUMNS.values())
                    + ["Skor_Rata_Rata_Total"]
                    + list(SUBDIMENSION_COLUMNS.values())
                )
                available_summary_cols = [c for c in summary_cols if c in df_filtered.columns]

                st.dataframe(df_filtered[available_summary_cols], use_container_width=True, height=320)

                col_exp1, col_exp2 = st.columns([1, 1])
                with col_exp1:
                    csv_bytes = df_filtered.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Unduh Data Lengkap (.CSV)",
                        data=csv_bytes,
                        file_name=f"Rekap_Survei_ErgoPsiko_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

                with col_exp2:
                    try:
                        excel_bytes = convert_df_to_excel(df_filtered)
                        st.download_button(
                            label="📥 Unduh Data Lengkap (.Excel / .XLSX)",
                            data=excel_bytes,
                            file_name=f"Rekap_Survei_ErgoPsiko_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                    except Exception as e:
                        st.error(f"Gagal generate file Excel: {e}")

# =====================================================================
# 6. HALAMAN 3: KELOLA PERTANYAAN, DIMENSI, & SUB-DIMENSI (KHUSUS ADMIN)
# =====================================================================
elif menu == "🛠️ Kelola Pertanyaan":

    # Verifikasi Hak Akses Admin
    if not st.session_state.get("is_admin", False):
        st.error("🔒 Akses Ditolak: Halaman Kelola Pertanyaan hanya dapat diakses oleh Administrator.")
        st.stop()

    st.markdown("""
    <div class="hero-banner">
        <h1>🛠️ Kelola Pertanyaan, Dimensi & Sub-Dimensi</h1>
        <p>Edit teks pernyataan survei, judul & deskripsi dimensi, serta nama dan sifat sub-dimensi secara langsung tanpa mengubah kode program.</p>
    </div>
    """, unsafe_allow_html=True)

    st.info(
        f"📡 **Sumber Konfigurasi Aktif:** `{config_source_info}` — "
        f"Perubahan disimpan ke `{SURVEY_CONFIG_FILE}`"
        + (" dan disinkronkan ke worksheet `Konfigurasi_Survei` di Google Sheets." if is_gsheets_configured() else ".")
    )

    tab_q, tab_dim, tab_sub, tab_opts, tab_reset = st.tabs([
        "📝 Edit Pertanyaan",
        "📁 Edit Judul Dimensi",
        "📌 Edit Sub-Dimensi",
        "🎛️ Edit Opsi Jawaban",
        "🔄 Reset Default"
    ])

    # -------------------------------------------------------------
    # TAB 1: EDIT PERTANYAAN PER DIMENSI
    # -------------------------------------------------------------
    with tab_q:
        st.markdown("#### 📝 Daftar & Editor Pertanyaan Survei")
        st.caption("Pilih dimensi yang ingin diedit. Anda dapat mengubah teks pertanyaan, kode respons, sub-dimensi, menambah baris baru, atau menghapus baris.")

        selected_edit_cat = st.selectbox(
            "📁 Pilih Dimensi:",
            options=categories_list,
            format_func=lambda k: f"{CATEGORY_METADATA.get(k, {}).get('icon', '📁')} {CATEGORY_METADATA.get(k, {}).get('label', k)} ({len(SURVEY_QUESTIONS.get(k, []))} butir)",
            key="admin_edit_q_cat"
        )

        cat_questions = SURVEY_QUESTIONS.get(selected_edit_cat, [])
        cat_subs = SUBDIMENSIONS_BY_CATEGORY.get(selected_edit_cat, [])
        # Pastikan sub yang sudah ada pada pertanyaan ikut tersedia di dropdown
        sub_options_for_cat = list(dict.fromkeys(cat_subs + [q.get("sub", "") for q in cat_questions if q.get("sub")]))

        q_rows = []
        for q in cat_questions:
            q_rows.append({
                "Kode Pertanyaan": q.get("id", ""),
                "Pernyataan": q.get("text", ""),
                "Sub-Dimensi": q.get("sub", sub_options_for_cat[0] if sub_options_for_cat else ""),
                "Kode Respons": str(q.get("code", "1")),
                "Catatan Sub (Opsional)": q.get("sub_note", "")
            })

        df_q_edit = pd.DataFrame(q_rows)
        edited_q_df = st.data_editor(
            df_q_edit,
            use_container_width=True,
            num_rows="dynamic",
            hide_index=False,
            column_config={
                "Kode Pertanyaan": st.column_config.TextColumn("Kode Pertanyaan", width="small", required=True),
                "Pernyataan": st.column_config.TextColumn("Teks Pernyataan", width="large", required=True),
                "Sub-Dimensi": st.column_config.SelectboxColumn("Sub-Dimensi (Kunci)", options=sub_options_for_cat, width="medium", required=True),
                "Kode Respons": st.column_config.SelectboxColumn("Kode Respons", options=VALID_RESPONSE_CODES, width="small", required=True),
                "Catatan Sub (Opsional)": st.column_config.TextColumn("Catatan Sub (Opsional)", width="medium"),
            },
            key=f"admin_q_editor_{selected_edit_cat}"
        )

        if st.button("💾 Simpan Perubahan Pertanyaan Dimensi Ini", type="primary", use_container_width=True, key="btn_save_admin_q"):
            new_q_list = []
            errors_q = []
            seen_ids = set()
            for r_idx, row in edited_q_df.iterrows():
                qid = str(row.get("Kode Pertanyaan", "") or "").strip()
                qtext = str(row.get("Pernyataan", "") or "").strip()
                qsub = str(row.get("Sub-Dimensi", "") or "").strip()
                qcode = str(row.get("Kode Respons", "") or "").strip()
                qnote = str(row.get("Catatan Sub (Opsional)", "") or "").strip()

                if not qid and not qtext:
                    continue
                if not qid:
                    errors_q.append(f"Baris {r_idx + 1}: Kode Pertanyaan tidak boleh kosong.")
                elif qid in seen_ids:
                    errors_q.append(f"Baris {r_idx + 1}: Kode Pertanyaan `{qid}` duplikat.")
                seen_ids.add(qid)

                if not qtext:
                    errors_q.append(f"Baris {r_idx + 1}: Teks Pernyataan tidak boleh kosong.")
                if qcode not in VALID_RESPONSE_CODES:
                    errors_q.append(f"Baris {r_idx + 1}: Kode Respons `{qcode}` tidak valid.")

                item = {
                    "id": qid,
                    "text": qtext,
                    "code": qcode,
                    "sub": qsub or (sub_options_for_cat[0] if sub_options_for_cat else selected_edit_cat)
                }
                if qnote:
                    item["sub_note"] = qnote
                new_q_list.append(item)

            if errors_q:
                st.error("⚠️ Gagal menyimpan karena ada kesalahan:\n\n" + "\n".join(f"- {e}" for e in errors_q))
            elif not new_q_list:
                st.warning("⚠️ Minimal harus ada 1 pertanyaan dalam satu dimensi.")
            else:
                cfg = get_current_survey_config()
                cfg["survey_questions"][selected_edit_cat] = new_q_list
                save_res = save_survey_config(cfg)
                if save_res.get("success"):
                    st.success(f"✅ Berhasil menyimpan **{len(new_q_list)} pertanyaan** untuk dimensi `{CATEGORY_METADATA.get(selected_edit_cat, {}).get('label', selected_edit_cat)}`!")
                    st.rerun()
                else:
                    st.error("❌ Gagal menyimpan konfigurasi pertanyaan.")

    # -------------------------------------------------------------
    # TAB 2: EDIT JUDUL & DESKRIPSI DIMENSI
    # -------------------------------------------------------------
    with tab_dim:
        st.markdown("#### 📁 Editor Judul & Deskripsi Dimensi")
        st.caption("Ubah judul lengkap dimensi, nama singkat (untuk grafik), ikon, maupun teks petunjuk pengisian. Kunci kolom skor database tetap terjaga sehingga data lama tetap aman.")

        dim_rows = []
        for cat_key in categories_list:
            meta = CATEGORY_METADATA.get(cat_key, {"label": cat_key, "short": cat_key, "icon": "📁", "desc": ""})
            dim_rows.append({
                "Kunci Sistem": cat_key,
                "Ikon": meta.get("icon", "📁"),
                "Judul Dimensi": meta.get("label", cat_key),
                "Nama Singkat (Grafik)": meta.get("short", cat_key),
                "Deskripsi / Petunjuk": meta.get("desc", "")
            })

        df_dim_edit = pd.DataFrame(dim_rows)
        edited_dim_df = st.data_editor(
            df_dim_edit,
            use_container_width=True,
            hide_index=True,
            disabled=["Kunci Sistem"],
            column_config={
                "Kunci Sistem": st.column_config.TextColumn("Kunci Sistem (Tetap)", width="medium"),
                "Ikon": st.column_config.TextColumn("Ikon", width="small"),
                "Judul Dimensi": st.column_config.TextColumn("Judul Lengkap Dimensi", width="large", required=True),
                "Nama Singkat (Grafik)": st.column_config.TextColumn("Nama Singkat (Grafik)", width="medium", required=True),
                "Deskripsi / Petunjuk": st.column_config.TextColumn("Deskripsi / Petunjuk Pengisian", width="large"),
            },
            key="admin_dim_editor"
        )

        if st.button("💾 Simpan Perubahan Judul Dimensi", type="primary", use_container_width=True, key="btn_save_admin_dim"):
            cfg = get_current_survey_config()
            for _, row in edited_dim_df.iterrows():
                ckey = str(row["Kunci Sistem"])
                label_val = str(row.get("Judul Dimensi", "") or "").strip() or ckey
                short_val = str(row.get("Nama Singkat (Grafik)", "") or "").strip() or label_val
                icon_val = str(row.get("Ikon", "") or "").strip() or "📁"
                desc_val = str(row.get("Deskripsi / Petunjuk", "") or "").strip()
                cfg["category_metadata"][ckey] = {
                    "label": label_val,
                    "short": short_val,
                    "icon": icon_val,
                    "desc": desc_val
                }
            save_res = save_survey_config(cfg)
            if save_res.get("success"):
                st.success("✅ Judul dan deskripsi dimensi berhasil diperbarui!")
                st.rerun()
            else:
                st.error("❌ Gagal menyimpan perubahan judul dimensi.")

    # -------------------------------------------------------------
    # TAB 3: EDIT NAMA & SIFAT SUB-DIMENSI
    # -------------------------------------------------------------
    with tab_sub:
        st.markdown("#### 📌 Editor Nama & Sifat Sub-Dimensi")
        st.caption("Ubah nama tampilan sub-dimensi (Inggris/Utama & Indonesia) serta sifat polaritasnya (`Favorable` / `Unfavorable`). Perubahan akan langsung terlihat di Form Survei dan Dashboard.")

        sub_cat_filter = st.selectbox(
            "Filter Berdasarkan Dimensi:",
            options=["SEMUA"] + categories_list,
            format_func=lambda k: "📋 Semua Dimensi" if k == "SEMUA" else f"{CATEGORY_METADATA.get(k, {}).get('icon', '📁')} {CATEGORY_METADATA.get(k, {}).get('label', k)}",
            key="admin_edit_sub_cat_filter"
        )

        target_cats = categories_list if sub_cat_filter == "SEMUA" else [sub_cat_filter]
        sub_rows = []
        for ckey in target_cats:
            c_short = CATEGORY_METADATA.get(ckey, {}).get("short", ckey)
            for s_key in SUBDIMENSIONS_BY_CATEGORY.get(ckey, []):
                lbl = SUBDIMENSION_LABELS.get(s_key, {"en": s_key, "id": s_key})
                pol = SUBDIMENSION_POLARITY.get(s_key, "Favorable")
                sub_rows.append({
                    "Dimensi": c_short,
                    "Kunci Sub-Dimensi": s_key,
                    "Nama Utama / Inggris": lbl.get("en", s_key),
                    "Nama Indonesia": lbl.get("id", s_key),
                    "Sifat": pol
                })

        df_sub_edit = pd.DataFrame(sub_rows)
        edited_sub_df = st.data_editor(
            df_sub_edit,
            use_container_width=True,
            hide_index=True,
            disabled=["Dimensi", "Kunci Sub-Dimensi"],
            column_config={
                "Dimensi": st.column_config.TextColumn("Dimensi", width="small"),
                "Kunci Sub-Dimensi": st.column_config.TextColumn("Kunci Sistem (Tetap)", width="medium"),
                "Nama Utama / Inggris": st.column_config.TextColumn("Nama Utama / Inggris", width="medium", required=True),
                "Nama Indonesia": st.column_config.TextColumn("Nama Indonesia", width="medium", required=True),
                "Sifat": st.column_config.SelectboxColumn("Sifat", options=["Favorable", "Unfavorable"], width="small", required=True),
            },
            key=f"admin_sub_editor_{sub_cat_filter}"
        )

        if st.button("💾 Simpan Perubahan Sub-Dimensi", type="primary", use_container_width=True, key="btn_save_admin_sub"):
            cfg = get_current_survey_config()
            for _, row in edited_sub_df.iterrows():
                skey = str(row["Kunci Sub-Dimensi"])
                en_val = str(row.get("Nama Utama / Inggris", "") or "").strip() or skey
                id_val = str(row.get("Nama Indonesia", "") or "").strip() or en_val
                pol_val = str(row.get("Sifat", "Favorable") or "Favorable").strip()
                cfg["subdimension_labels"][skey] = {"en": en_val, "id": id_val}
                if pol_val in ("Favorable", "Unfavorable"):
                    cfg["subdimension_polarity"][skey] = pol_val
            save_res = save_survey_config(cfg)
            if save_res.get("success"):
                st.success("✅ Nama dan sifat sub-dimensi berhasil diperbarui!")
                st.rerun()
            else:
                st.error("❌ Gagal menyimpan perubahan sub-dimensi.")

    # -------------------------------------------------------------
    # TAB 4: EDIT OPSI JAWABAN & BOBOT SKOR
    # -------------------------------------------------------------
    with tab_opts:
        st.markdown("#### 🎛️ Editor Opsi Jawaban & Bobot Skor")
        st.caption("Pilih Kode Respons untuk mengubah teks pilihan jawaban, bobot skornya (0–100), menambah opsi baru, atau menghapus opsi. Perubahan berlaku untuk semua pertanyaan yang memakai kode respons tersebut.")

        selected_resp_code = st.selectbox(
            "🔢 Pilih Kode Respons:",
            options=VALID_RESPONSE_CODES,
            key="admin_edit_resp_code_sel"
        )

        # Hitung berapa pertanyaan yang menggunakan kode respons ini
        used_count = sum(
            1
            for qs in SURVEY_QUESTIONS.values()
            for q in qs
            if str(q.get("code", "")).replace("†", "").strip() == str(selected_resp_code)
        )
        st.caption(f"Kode Respons `{selected_resp_code}` saat ini digunakan oleh **{used_count} butir pertanyaan**.")

        if selected_resp_code == "5M":
            df_5m_edit = pd.DataFrame({"Opsi Jawaban (Pilihan Ganda)": list(PILIHAN_5M)})
            edited_5m_df = st.data_editor(
                df_5m_edit,
                use_container_width=True,
                num_rows="dynamic",
                hide_index=False,
                column_config={
                    "Opsi Jawaban (Pilihan Ganda)": st.column_config.TextColumn("Teks Opsi Pilihan Ganda", width="large", required=True)
                },
                key="admin_opt_editor_5M"
            )
            if st.button("💾 Simpan Opsi Jawaban Kode 5M", type="primary", use_container_width=True, key="btn_save_opt_5m"):
                new_5m = []
                for _, row in edited_5m_df.iterrows():
                    val = str(row.get("Opsi Jawaban (Pilihan Ganda)", "") or "").strip()
                    if val and val not in new_5m:
                        new_5m.append(val)
                if not new_5m:
                    st.warning("⚠️ Minimal harus ada 1 opsi jawaban untuk kode `5M`.")
                else:
                    cfg = get_current_survey_config()
                    cfg["pilihan_5m"] = new_5m
                    save_res = save_survey_config(cfg)
                    if save_res.get("success"):
                        st.success(f"✅ Berhasil menyimpan **{len(new_5m)} opsi** untuk Kode Respons `5M`!")
                        st.rerun()
                    else:
                        st.error("❌ Gagal menyimpan opsi jawaban `5M`.")
        else:
            if str(selected_resp_code).startswith("R"):
                st.info("ℹ️ Kode `R1`–`R4` digunakan untuk pertanyaan jebakan (*attention check*), sehingga bobot skornya tetap `0` dan tidak dihitung ke skor psikososial.")

            current_opt_map = SCORING_MAP.get(selected_resp_code, {})
            opt_rows = [
                {"Teks Opsi Jawaban": str(opt_text), "Skor (0-100)": float(opt_score)}
                for opt_text, opt_score in current_opt_map.items()
            ]
            df_opt_edit = pd.DataFrame(opt_rows)
            edited_opt_df = st.data_editor(
                df_opt_edit,
                use_container_width=True,
                num_rows="dynamic",
                hide_index=False,
                column_config={
                    "Teks Opsi Jawaban": st.column_config.TextColumn("Teks Opsi Jawaban", width="large", required=True),
                    "Skor (0-100)": st.column_config.NumberColumn("Skor (0-100)", min_value=0, max_value=100, step=1, width="small", required=True),
                },
                key=f"admin_opt_editor_{selected_resp_code}"
            )

            if st.button(f"💾 Simpan Opsi Jawaban Kode {selected_resp_code}", type="primary", use_container_width=True, key="btn_save_opt_code"):
                new_opt_map = {}
                errors_opt = []
                for r_idx, row in edited_opt_df.iterrows():
                    opt_txt = str(row.get("Teks Opsi Jawaban", "") or "").strip()
                    raw_sc = row.get("Skor (0-100)")
                    if not opt_txt and pd.isna(raw_sc):
                        continue
                    if not opt_txt:
                        errors_opt.append(f"Baris {r_idx + 1}: Teks Opsi Jawaban tidak boleh kosong.")
                        continue
                    if opt_txt in new_opt_map:
                        errors_opt.append(f"Baris {r_idx + 1}: Opsi `{opt_txt}` duplikat.")
                        continue
                    try:
                        sc_val = float(raw_sc)
                        sc_val = int(sc_val) if sc_val.is_integer() else round(sc_val, 2)
                    except (ValueError, TypeError):
                        errors_opt.append(f"Baris {r_idx + 1}: Skor harus berupa angka 0–100.")
                        continue
                    new_opt_map[opt_txt] = sc_val

                if errors_opt:
                    st.error("⚠️ Gagal menyimpan karena ada kesalahan:\n\n" + "\n".join(f"- {e}" for e in errors_opt))
                elif not new_opt_map:
                    st.warning("⚠️ Minimal harus ada 1 opsi jawaban.")
                else:
                    cfg = get_current_survey_config()
                    cfg["scoring_map"][selected_resp_code] = new_opt_map
                    save_res = save_survey_config(cfg)
                    if save_res.get("success"):
                        st.success(f"✅ Berhasil menyimpan **{len(new_opt_map)} opsi jawaban** untuk Kode Respons `{selected_resp_code}`!")
                        st.rerun()
                    else:
                        st.error("❌ Gagal menyimpan perubahan opsi jawaban.")

    # -------------------------------------------------------------
    # TAB 5: RESET KE DEFAULT
    # -------------------------------------------------------------
    with tab_reset:
        st.markdown("#### 🔄 Kembalikan ke Pengaturan Bawaan (Default)")
        st.warning("Tindakan ini akan menghapus seluruh penyesuaian pertanyaan, judul dimensi, sub-dimensi, dan opsi jawaban yang pernah disimpan admin, lalu mengembalikannya ke standar bawaan di `scoring_map.py`. Data jawaban responden yang sudah tersimpan **tidak akan terhapus**.")
        confirm_reset = st.checkbox("Saya yakin ingin mengembalikan seluruh pertanyaan, judul dimensi, sub-dimensi, dan opsi jawaban ke default bawaan.", key="confirm_reset_survey_cfg")
        if st.button("🔄 Reset ke Default Sekarang", type="secondary", disabled=not confirm_reset):
            reset_survey_config()
            st.success("✅ Konfigurasi survei berhasil dikembalikan ke default bawaan!")
            st.rerun()

# =====================================================================
# 7. HALAMAN 4: PENGATURAN & GOOGLE SHEETS
# =====================================================================
elif menu == "⚙️ Konfigurasi Spreadsheet":
    
    # Verifikasi Hak Akses Admin
    if not st.session_state.get("is_admin", False):
        st.error("🔒 Akses Ditolak: Halaman Konfigurasi Spreadsheet hanya dapat diakses oleh Administrator.")
        st.stop()
    st.markdown("""
    <div class="hero-banner">
        <h1>⚙️ Integrasi Google Spreadsheet & Pengaturan</h1>
        <p>Panduan langkah demi langkah menghubungkan aplikasi ini ke Google Spreadsheet menggunakan streamlit-gsheets.</p>
    </div>
    """, unsafe_allow_html=True)

    col_stat1, col_stat2 = st.columns(2)
    with col_stat1:
        with st.container(border=True):
            st.markdown("#### 📡 Status Koneksi Cloud")
            if is_gsheets_configured():
                st.success("✅ Google Sheets telah terkonfigurasi di secrets.toml!")
                st.write(f"URL Spreadsheet: `{st.secrets['connections']['gsheets']['spreadsheet']}`")
            else:
                st.warning("⚠️ Google Sheets belum terkonfigurasi. Data saat ini tersimpan di file lokal `data_survei.csv`.")

    with col_stat2:
        with st.container(border=True):
            st.markdown("#### 💾 Penyimpanan File Lokal")
            st.write(f"Lokasi File: `{LOCAL_DATA_FILE}`")
            if st.button("🔄 Segarkan Data (Reload Dataset)", use_container_width=True):
                st.cache_data.clear()
                st.success("Cache berhasil disegarkan!")
                st.rerun()

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
