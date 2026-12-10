import copy
import pandas as pd

# KONFIGURASI SKOR DAN JAWABAN
SCORING_MAP = {
    "1": {"Selalu": 100, "Sering": 75, "Kadang-kadang": 50, "Jarang": 25, "Tidak Pernah": 0},
    "1R": {"Selalu": 0, "Sering": 25, "Kadang-kadang": 50, "Jarang": 75, "Tidak Pernah": 100},
    "2": {"Dalam tingkat yang sangat besar": 100, "Dalam tingkat yang besar": 75, "Sedang": 50, "Dalam tingkat yang kecil": 25, "Dalam tingkat yang sangat kecil": 0},
    "2R": {"Dalam tingkat yang sangat besar": 0, "Dalam tingkat yang besar": 25, "Sedang": 50, "Dalam tingkat yang kecil": 75, "Dalam tingkat yang sangat kecil": 100},
    "3": {"Tidak Pernah": 0, "Jarang": 25, "Kadang-kadang": 50, "Sering": 75, "Selalu": 100},
    "4": {"Ya, setiap hari": 100, "Ya, setiap minggu": 75, "Ya, setiap bulan": 50, "Beberapa kali": 25, "Tidak sama sekali": 0},
    "6": {"Sangat puas": 100, "Puas": 75, "Cukup puas": 50, "Kurang puas": 25, "Sangat tidak puas": 0},
    "7": {"Sangat baik sekali": 100, "Sangat baik": 75, "Baik": 50, "Cukup": 25, "Kurang": 0},
    "8": {str(i): i * 10 for i in range(11)},
    "9": {"Sepanjang waktu": 100, "Sebagian besar waktu": 75, "Sebagian waktu": 50, "Sebagian kecil waktu": 25, "Sama sekali tidak": 0},
    "10": {"Sangat Sesuai": 100, "Cukup Sesuai": 67, "Sedikit Sesuai": 33, "Tidak Sesuai": 0},
    "R1": {"Selalu": 0, "Sering": 0, "Kadang-Kadang": 0, "Jarang": 0, "Tidak Pernah": 0},
    "R2": {"Dalam tingkat yang sangat besar": 0, "Dalam tingkat yang besar": 0, "Sedang": 0, "Dalam tingkat yang kecil": 0, "Dalam tingkat yang sangat kecil": 0},
    "R3": {"Sepanjang waktu": 0, "Sebagian besar waktu": 0, "Sebagian waktu": 0, "Sebagian kecil waktu": 0, "Sama sekali tidak": 0},
    "R4": {
        "1 = sesuai dengan diri saya sampai tingkat tertentu atau kadang-kadang": 0,
        "2 = sesuai dengan diri saya sampai tingkat yang cukup besar atau sering": 0,
        "3 = sangat sesuai dengan diri saya atau hampir selalu.": 0
    }
}

PILIHAN_5M = [
    "Teman kerja",
    "Atasan / Pimpinan",
    "Masyarakat/Pengguna Layanan/Pihak Luar"
]

def get_question_options(code):
    """Mengembalikan daftar opsi jawaban berdasarkan kode bobot"""
    clean_code = str(code).replace("†", "").strip()
    if clean_code in SCORING_MAP:
        return list(SCORING_MAP[clean_code].keys())
    elif clean_code == "5M":
        return PILIHAN_5M
    elif clean_code == "8":
        return [str(i) for i in range(11)]
    return []

def calculate_score(code, answer):
    """Menghitung skor numerik (0-100) dari jawaban"""
    if answer is None:
        return None
    clean_code = str(code).replace("†", "").strip()
    if clean_code in SCORING_MAP:
        if str(answer) in SCORING_MAP[clean_code]:
            return SCORING_MAP[clean_code][str(answer)]
        # Tangani kemungkinan variasi penulisan (huruf besar/kecil, tanda hubung, variasi kode 4)
        normalized = str(answer).strip().lower().replace("–", "-").replace("-", " ")
        for k, v in SCORING_MAP[clean_code].items():
            k_norm = k.lower().replace("–", "-").replace("-", " ")
            if k_norm == normalized:
                return v
        # Fallback tambahan untuk kompatibilitas jawaban kode 4 lama
        if clean_code == "4":
            legacy_4 = {
                "setiap hari": 100,
                "setiap minggu": 75,
                "setiap bulan": 50,
                "beberapa kali": 25,
                "tidak ada sama sekali": 0,
                "tidak sama sekali": 0
            }
            if normalized in legacy_4:
                return legacy_4[normalized]
    elif clean_code == "8":
        try:
            val = float(answer)
            return min(max(val * 10, 0), 100)
        except (ValueError, TypeError):
            return None
    return None

BIDANG_OPTIONS = [
    "Keselamatan Kerja",
    "Kesehatan Kerja",
    "Ergonomi & Psikologi",
    "Hiegene Industri dan Bahan Berbahaya",
    "Tata Usaha"
]

JABATAN_OPTIONS = [
    "Pengawas Ketenagakerjaan",
    "Penguji K3",
    "Pelaksana",
    "Struktural (Direktur, KaTim, WaKaTim, Kasubag TU)",
    "Lainnya"
]

# DAFTAR PERTANYAAN SURVEI (Sesuai revisi file: No 1 - 84, tanpa No 43 = 83 butir)
SURVEY_QUESTIONS = {
    "Demands at work (Tuntutan Pekerjaan)": [
        {"id": "QD 1", "text": "Apakah pekerjaan Anda sering menumpuk karena pembagian beban kerja tidak merata?", "code": "1", "sub": "Quantitative Demands / Tuntutan Kuantitatif"},
        {"id": "QD 2", "text": "Seberapa sering Anda tidak memiliki cukup waktu untuk menyelesaikan semua tugas pekerjaan?", "code": "1", "sub": "Quantitative Demands / Tuntutan Kuantitatif"},
        {"id": "QD 3", "text": "Seberapa sering pekerjaan Anda tertunda atau belum selesai sesuai rencana?", "code": "1", "sub": "Quantitative Demands / Tuntutan Kuantitatif"},
        {"id": "WP 1", "text": "Apakah Anda dituntut untuk bekerja dengan sangat cepat?", "code": "1", "sub": "Work Pace / Laju Kerja"},
        {"id": "WP 2", "text": "Apakah Anda harus bekerja dengan cepat hampir sepanjang hari?", "code": "2", "sub": "Work Pace / Laju Kerja"},
        {"id": "CD 1", "text": "Apakah saat bekerja Anda harus memperhatikan banyak hal sekaligus?", "code": "1", "sub": "Cognitive Demands / Tuntutan Kognitif"},
        {"id": "CD 2", "text": "Apakah pekerjaan Anda mengharuskan Anda mengingat banyak informasi atau hal?", "code": "1", "sub": "Cognitive Demands / Tuntutan Kognitif"},
        {"id": "CD 4", "text": "Silakan pilih sering dalam pertanyaan ini :", "code": "R1", "sub": "Cognitive Demands / Tuntutan Kognitif"},
        {"id": "CD 3", "text": "Apakah pekerjaan Anda menuntut Anda untuk menghasilkan ide-ide baru?", "code": "1", "sub": "Cognitive Demands / Tuntutan Kognitif"},
        {"id": "ED 1", "text": "Apakah pekerjaan Anda membuat Anda menghadapi situasi yang mengganggu perasaan?", "code": "1", "sub": "Emotional Demands / Tuntutan Emosional"},
        {"id": "ED X2", "text": "Apakah dalam pekerjaan Anda, Anda perlu menangani masalah pribadi orang lain?", "code": "1", "sub": "Emotional Demands / Tuntutan Emosional"},
        {"id": "ED 3", "text": "Apakah pekerjaan Anda menuntut banyak tenaga atau keterlibatan emosional?", "code": "2", "sub": "Emotional Demands / Tuntutan Emosional"},
        {"id": "HE 1", "text": "Apakah Anda harus memperlakukan semua orang dengan setara, meskipun perasaan Anda sedang tidak mendukung?", "code": "1", "sub": "Demands for Hiding Emotions / Tuntutan untuk Menyembunyikan Emosi"},
        {"id": "HE 2", "text": "Apakah Anda harus menyembunyikan perasaan saat bekerja?", "code": "2", "sub": "Demands for Hiding Emotions / Tuntutan untuk Menyembunyikan Emosi"},
        {"id": "HE 4", "text": "Apakah Anda harus menahan diri untuk tidak menyampaikan pendapat saat bekerja?", "code": "1", "sub": "Demands for Hiding Emotions / Tuntutan untuk Menyembunyikan Emosi"},
    ],
    "Work organization and job contents/ Pengorganisasian kerja dan isi pekerjaan": [
        {"id": "INX1", "text": "Apakah Anda memiliki kesempatan untuk ikut memengaruhi keputusan yang berkaitan dengan pekerjaan Anda?", "code": "1", "sub": "Influence at Work / Pengaruh di Tempat Kerja"},
        {"id": "IN4", "text": "Apakah Anda dapat memengaruhi jenis atau kegiatan pekerjaan yang Anda lakukan?", "code": "1", "sub": "Influence at Work / Pengaruh di Tempat Kerja"},
        {"id": "PD2-PD1", "text": "Apakah pekerjaan Anda memberi kesempatan untuk mempelajari hal-hal baru?", "code": "2", "sub": "Possibilities for Development / Kemungkinan Pengembangan"},
        {"id": "PD 3-PD2", "text": "Apakah Anda dapat menggunakan keterampilan atau keahlian yang Anda miliki dalam pekerjaan?", "code": "2", "sub": "Possibilities for Development / Kemungkinan Pengembangan"},
        {"id": "PD 4-PD3", "text": "Apakah pekerjaan Anda memberi kesempatan untuk meningkatkan keterampilan?", "code": "2", "sub": "Possibilities for Development / Kemungkinan Pengembangan"},
        {"id": "VA 1", "text": "Apakah tugas-tugas yang Anda kerjakan cukup beragam?", "code": "1R", "sub": "Variation of Work / Variasi Pekerjaan"},
        {"id": "VA 2", "text": "Apakah Anda harus melakukan tugas yang sama berulang kali?", "code": "1", "sub": "Variation of Work / Variasi Pekerjaan"},
        {"id": "CT1", "text": "Apakah Anda dapat menentukan sendiri kapan akan beristirahat?", "code": "1", "sub": "Control over Working time / Kendali atas waktu kerja"},
        {"id": "CT4", "text": "Jika ada urusan pribadi, apakah Anda dapat meninggalkan tempat kerja selama sekitar 30 menit tanpa harus meminta izin khusus?", "code": "1", "sub": "Control over Working time / Kendali atas waktu kerja"},
        {"id": "CT5", "text": "Apakah Anda perlu bekerja melebihi jam kerja yang ditetapkan (lembur)?", "code": "1R", "sub": "Control over Working time / Kendali atas waktu kerja"},
        {"id": "MW1", "text": "Apakah pekerjaan yang Anda lakukan terasa bermakna?", "code": "2", "sub": "Meaning of Work / Makna Kerja"},
        {"id": "MW2", "text": "Apakah Anda merasa pekerjaan yang Anda lakukan itu penting?", "code": "2", "sub": "Meaning of Work / Makna Kerja"},
    ],
    "Interpersonal Relations and Leadership/ Hubungan Antarpribadi dan Kepemimpinan": [
        {"id": "PR 1", "text": "Apakah Anda mendapat informasi lebih awal tentang keputusan penting, perubahan, atau rencana di tempat kerja?", "code": "2", "sub": "Predictability / Prediktabilitas"},
        {"id": "PR 2", "text": "Apakah Anda memperoleh informasi yang dibutuhkan untuk menyelesaikan pekerjaan dengan baik?", "code": "2", "sub": "Predictability / Prediktabilitas"},
        {"id": "RE 1", "text": "Apakah atasan atau manajemen mengakui dan menghargai hasil pekerjaan Anda?", "code": "2", "sub": "Recognition / Pengakuan"},
        {"id": "CL 1", "text": "Apakah tujuan pekerjaan Anda jelas?", "code": "2", "sub": "Role Clarity / Kejelasan Peran"},
        {"id": "CL 2", "text": "Apakah Anda mengetahui dengan jelas tugas dan tanggung jawab Anda?", "code": "2", "sub": "Role Clarity / Kejelasan Peran"},
        {"id": "CL 3", "text": "Apakah Anda memahami dengan jelas apa yang diharapkan dari Anda dalam pekerjaan?", "code": "2", "sub": "Role Clarity / Kejelasan Peran"},
        {"id": "CO 2 – CO1", "text": "Apakah Anda menerima tuntutan pekerjaan yang saling bertentangan?", "code": "2", "sub": "Role Conflicts / Konflik Peran"},
        {"id": "CO 3 – C02", "text": "Apakah Anda terkadang harus melakukan pekerjaan dengan cara yang menurut Anda kurang tepat?", "code": "2", "sub": "Role Conflicts / Konflik Peran"},
        {"id": "IT 1", "text": "Apakah Anda terkadang harus mengerjakan sesuatu yang menurut Anda tidak diperlukan?", "code": "2", "sub": "llegitimate Tasks / Tugas yang tidak sah"},
        {"id": "QL3", "text": "Apakah atasan langsung Anda mampu merencanakan pekerjaan dengan baik?", "code": "2", "sub": "Quality of Leadership / Kualitas Kepemimpinan"},
        {"id": "QL4", "text": "Apakah atasan langsung Anda mampu menyelesaikan konflik dengan baik?", "code": "2", "sub": "Quality of Leadership / Kualitas Kepemimpinan"},
        {"id": "SSX1", "text": "Seberapa sering atasan langsung Anda bersedia mendengarkan masalah pekerjaan Anda ketika Anda membutuhkan bantuan?", "code": "1", "sub": "Social Support from Supervisor / Dukungan Sosial dari Atasan"},
        {"id": "SSX2", "text": "Seberapa sering Anda mendapat bantuan atau dukungan dari atasan langsung ketika membutuhkannya?", "code": "1", "sub": "Social Support from Supervisor / Dukungan Sosial dari Atasan"},
        {"id": "SCX1", "text": "Seberapa sering Anda mendapat bantuan atau dukungan dari rekan kerja ketika membutuhkannya?", "code": "1", "sub": "Social Support from Colleagues / Dukungan Sosial dari Rekan Kerja"},
        {"id": "SCX3", "text": "Saya jawab dengan teliti, pilih jawaban Dalam tingkat yang besar:", "code": "R2", "sub": "Social Support from Colleagues / Dukungan Sosial dari Rekan Kerja"},
        {"id": "SCX2", "text": "Seberapa sering rekan kerja bersedia mendengarkan masalah pekerjaan Anda ketika Anda membutuhkannya?", "code": "1", "sub": "Social Support from Colleagues / Dukungan Sosial dari Rekan Kerja"},
        {"id": "SW1", "text": "Apakah Anda merasa nyaman dengan suasana kerja bersama rekan-rekan?", "code": "1", "sub": "Sense of Community at Work / Rasa Kebersamaan di Tempat Kerja"},
    ],
    "Work Individual Interface/ Antarmuka Kerja Individu": [
        {"id": "JI1", "text": "Apakah Anda khawatir akan kehilangan pekerjaan dan menjadi pengangguran?", "code": "2", "sub": "Job Insecurity"},
        {"id": "JI3", "text": "Apakah Anda khawatir akan sulit mendapatkan pekerjaan lain jika kehilangan pekerjaan saat ini?", "code": "2", "sub": "Job Insecurity"},
        {"id": "IW1", "text": "Apakah Anda khawatir dipindahkan ke pekerjaan lain tanpa keinginan Anda sendiri?", "code": "2", "sub": "Insecurity over Working Conditions"},
        {"id": "IW5", "text": "Apakah menurut Anda pekerjaan Anda memiliki prospek atau peluang yang baik ke depannya?", "code": "2R", "sub": "Insecurity over Working Conditions"},
        {"id": "QW2", "text": "Apakah Anda puas dengan kualitas pekerjaan yang dihasilkan di tempat kerja Anda?", "code": "2", "sub": "Quality of Work/ Kualitas Kerja"},
        {"id": "JS4", "text": "Secara keseluruhan, seberapa puas Anda dengan pekerjaan Anda?", "code": "6", "sub": "Job Satisfaction/ Kepuasan Kerja"},
        {"id": "JS1", "text": "Seberapa puas Anda dengan peluang atau prospek pekerjaan Anda ke depannya?", "code": "6", "sub": "Job Satisfaction/ Kepuasan Kerja"},
        {"id": "JS5", "text": "Seberapa puas Anda dengan gaji yang Anda terima?", "code": "6", "sub": "Job Satisfaction/ Kepuasan Kerja"},
        {"id": "WF2", "text": "Apakah pekerjaan menguras energi Anda hingga mengganggu kehidupan pribadi?", "code": "2", "sub": "Work Life Conflict/ Konflik antara Pekerjaan dan Kehidupan Pribadi"},
        {"id": "WF3", "text": "Apakah pekerjaan menyita banyak waktu hingga mengganggu kehidupan pribadi Anda?", "code": "2", "sub": "Work Life Conflict/ Konflik antara Pekerjaan dan Kehidupan Pribadi"},
        {"id": "WF5", "text": "Apakah tuntutan pekerjaan mengganggu kehidupan pribadi atau keluarga Anda?", "code": "2", "sub": "Work Life Conflict/ Konflik antara Pekerjaan dan Kehidupan Pribadi"},
        {"id": "WF6", "text": "Apakah urusan pekerjaan membuat Anda harus mengubah rencana kegiatan pribadi atau keluarga?", "code": "2", "sub": "Work Life Conflict/ Konflik antara Pekerjaan dan Kehidupan Pribadi"},
    ],
    "Social Capital/ Modal Sosial": [
        {"id": "TE3", "text": "Apakah pegawai di tempat kerja saling percaya?", "code": "2", "sub": "Horizontal Trust/ Kepercayaan Horizontal"},
        {"id": "TM1", "text": "Apakah manajemen mempercayai pegawai untuk melakukan pekerjaan dengan baik?", "code": "2", "sub": "Vertical Trust/ Kepercayaan Vertikal"},
        {"id": "TM4", "text": "Apakah pegawai dapat menyampaikan pendapat dan perasaan mereka secara terbuka?", "code": "2", "sub": "Vertical Trust/ Kepercayaan Vertikal"},
        {"id": "TM3", "text": "Silakan pilih Sebagian waktu dalam pertanyaan ini:", "code": "R3", "sub": "Vertical Trust/ Kepercayaan Vertikal"},
        {"id": "TMX2", "text": "Apakah pegawai dapat mempercayai informasi yang disampaikan oleh manajemen?", "code": "2", "sub": "Vertical Trust/ Kepercayaan Vertikal"},
        {"id": "JU1", "text": "Apakah konflik di tempat kerja diselesaikan secara adil?", "code": "2", "sub": "Organizational Justice/ Keadilan Organisasional"},
        {"id": "JU4", "text": "Apakah pembagian pekerjaan dilakukan secara adil?", "code": "2", "sub": "Organizational Justice/ Keadilan Organisasional"},
    ],
    "Conflicts and offensive behavior/Konflik dan perilaku ofensif": [
        {"id": "GS1", "text": "Dalam 12 bulan terakhir, apakah Anda menjadi sasaran gosip atau fitnah di tempat kerja?", "code": "4", "sub": "Gossip and Slander/ Gosip dan Fitnah"},
        {"id": "GS2", "text": "Jika ya, siapa yang melakukannya? (Anda dapat memilih lebih dari satu jawaban.)", "code": "5M", "sub": "Gossip and Slander/ Gosip dan Fitnah"},
        {"id": "CQ1", "text": "Dalam 12 bulan terakhir, apakah Anda terlibat pertengkaran atau konflik di tempat kerja", "code": "4", "sub": "Conflicts and Quarrels/ Gosip dan Fitnah"},
        {"id": "CQ2", "text": "Jika ya, siapa yang melakukannya? (Anda dapat memilih lebih dari satu jawaban.)", "code": "5M", "sub": "Conflicts and Quarrels/ Gosip dan Fitnah"},
        {"id": "TV1", "text": "Dalam 12 bulan terakhir, apakah Anda menerima ancaman kekerasan di tempat kerja?", "code": "4", "sub": "Threats of Violence/ Ancaman Kekerasan"},
        {"id": "TV2", "text": "Jika ya, dari siapa? (Anda boleh mencentang lebih dari satu", "code": "5M", "sub": "Threats of Violence/ Ancaman Kekerasan"},
        {"id": "BU1", "text": "Perundungan adalah perlakuan tidak menyenangkan atau merendahkan yang terjadi berulang kali dan membuat seseorang sulit membela diri. Dalam 12 bulan terakhir, apakah Anda mengalami perundungan di tempat kerja?", "code": "4", "sub": "Bullying/ Perundungan"},
        {"id": "BU2", "text": "Jika ya, siapa yang melakukannya? (Anda dapat memilih lebih dari satu jawaban.)", "code": "5M", "sub": "Bullying/ Perundungan"},
    ],
    "Health and well-being": [
        {"id": "GH1", "text": "Secara umum, bagaimana Anda menilai kondisi kesehatan Anda saat ini?", "code": "7", "sub": "Self Rated Health / Kesehatan yang Dinilai Sendiri"},
        {"id": "ST1", "text": "Seberapa sering Anda merasa sulit untuk bersantai?", "code": "9", "sub": "Stress/stress"},
        {"id": "ST2", "text": "Seberapa sering Anda merasa mudah tersinggung?", "code": "9", "sub": "Stress/stress"},
        {"id": "ST3", "text": "Seberapa sering Anda merasa tegang?", "code": "9", "sub": "Stress/stress"},
        {"id": "SO1", "text": "Seberapa sering Anda mengalami sakit perut?", "code": "9", "sub": "Somatic Stress"},
        {"id": "SO2", "text": "Seberapa sering Anda mengalami sakit kepala?", "code": "9", "sub": "Somatic Stress"},
        {"id": "SO5", "text": "Saya fokus dalam mengerjakan survey ini, pilih jawaban Tidak pernah:", "code": "R1", "sub": "Somatic Stress"},
        {"id": "SO3", "text": "Seberapa sering jantung Anda terasa berdebar-debar?", "code": "9", "sub": "Somatic Stress"},
        {"id": "SO4", "text": "Seberapa sering Anda merasakan ketegangan pada otot-otot tubuh?", "code": "9", "sub": "Somatic Stress"},
        {"id": "CS1", "text": "Seberapa sering Anda mengalami kesulitan berkonsentrasi?", "code": "9", "sub": "Cognitive Stress"},
        {"id": "CS2", "text": "Seberapa sering Anda merasa sulit berpikir dengan jernih?", "code": "9", "sub": "Cognitive Stress"},
        {"id": "CS3", "text": "Seberapa sering Anda mengalami kesulitan saat mengambil keputusan?", "code": "9", "sub": "Cognitive Stress"},
        {"id": "CS4", "text": "Seberapa sering Anda mengalami kesulitan mengingat sesuatu?", "code": "9", "sub": "Cognitive Stress"},
    ],
    "PERSONALITY": [
        {"id": "SE1", "text": "Saya biasanya dapat menyelesaikan masalah sulit jika saya berusaha dengan sungguh-sungguh.", "code": "10", "sub": "Self-Efficacy"},
        {"id": "SE2", "text": "Jika orang lain menghambat saya, saya akan mencari cara untuk mencapai tujuan saya.", "code": "10", "sub": "Self-Efficacy"},
        {"id": "SE4", "text": "Saya jawab dengan jujur, pilih jawaban cukup sesuai:", "code": "10", "sub": "Self-Efficacy"},
        {"id": "SE3", "text": "Saya mudah mengikuti rencana yang telah dibuat dan mencapai tujuan saya..", "code": "10", "sub": "Self-Efficacy"},
    ]
}

CATEGORY_METADATA = {
    "Demands at work (Tuntutan Pekerjaan)": {
        "label": "Demands at work (Tuntutan Pekerjaan)",
        "short": "Tuntutan Kerja",
        "icon": "⏳",
        "desc": "Berikut ini terdapat sejumlah pernyataan yang berkaitan dengan tuntutan yang Anda hadapi dalam pekerjaan, seperti beban kerja, kecepatan kerja, tuntutan kognitif, dan tuntutan emosional. Bacalah setiap pernyataan dengan saksama dan pilih jawaban yang paling menggambarkan pengalaman Anda dalam pekerjaan."
    },
    "Work organization and job contents/ Pengorganisasian kerja dan isi pekerjaan": {
        "label": "Work organization and job contents / Pengorganisasian kerja dan isi pekerjaan",
        "short": "Organisasi Kerja",
        "icon": "📋",
        "desc": "Berikut ini terdapat sejumlah pernyataan yang berkaitan dengan pengaturan kerja dan karakteristik pekerjaan Anda, seperti pengaruh di tempat kerja, kesempatan mengembangkan keterampilan, variasi pekerjaan, kendali waktu kerja, dan makna kerja."
    },
    "Interpersonal Relations and Leadership/ Hubungan Antarpribadi dan Kepemimpinan": {
        "label": "Interpersonal Relations and Leadership / Hubungan Antarpribadi dan Kepemimpinan",
        "short": "Hubungan & Pemimpin",
        "icon": "🤝",
        "desc": "Berikut ini terdapat sejumlah pernyataan yang berkaitan dengan hubungan Anda dengan rekan kerja dan atasan serta kepemimpinan di lingkungan kerja."
    },
    "Work Individual Interface/ Antarmuka Kerja Individu": {
        "label": "Work Individual Interface / Antarmuka Kerja Individu",
        "short": "Antarmuka Kerja Individu",
        "icon": "💼",
        "desc": "Berikut ini terdapat sejumlah pernyataan yang berkaitan dengan antarmuka kerja individu, meliputi keamanan kerja, kualitas kerja, kepuasan kerja, serta keseimbangan antara pekerjaan dan kehidupan pribadi."
    },
    "Social Capital/ Modal Sosial": {
        "label": "Social Capital / Modal Sosial",
        "short": "Modal Sosial",
        "icon": "🏛️",
        "desc": "Berikut ini terdapat sejumlah pernyataan yang berkaitan dengan kepercayaan horizontal, kepercayaan vertikal, dan keadilan organisasional di lingkungan kerja."
    },
    "Conflicts and offensive behavior/Konflik dan perilaku ofensif": {
        "label": "Conflicts and offensive behavior / Konflik dan perilaku ofensif",
        "short": "Konflik & Ofensif",
        "icon": "⚠️",
        "desc": "Berikut ini terdapat sejumlah pernyataan yang berkaitan dengan konflik dan perilaku tidak menyenangkan yang mungkin Anda alami di lingkungan kerja selama 12 bulan terakhir."
    },
    "Health and well-being": {
        "label": "Health and well-being (Kesehatan & Kesejahteraan)",
        "short": "Kesehatan & Well-being",
        "icon": "❤️",
        "desc": "Berikut ini terdapat sejumlah pernyataan yang berkaitan dengan kondisi kesehatan Anda secara umum, serta gejala stres umum, stres somatik, dan stres kognitif."
    },
    "PERSONALITY": {
        "label": "PERSONALITY (Kepribadian & Self-Efficacy)",
        "short": "Personality",
        "icon": "🎯",
        "desc": "Berikut ini terdapat sejumlah pernyataan yang berkaitan dengan efikasi diri (keyakinan diri) Anda dalam menghadapi berbagai situasi dan menyelesaikan masalah."
    }
}

DIMENSION_COLUMNS = {
    "Demands at work (Tuntutan Pekerjaan)": "Skor_Tuntutan_Kerja",
    "Work organization and job contents/ Pengorganisasian kerja dan isi pekerjaan": "Skor_Organisasi_Kerja",
    "Interpersonal Relations and Leadership/ Hubungan Antarpribadi dan Kepemimpinan": "Skor_Hubungan_Kepemimpinan",
    "Work Individual Interface/ Antarmuka Kerja Individu": "Skor_Antarmuka_Kerja",
    "Social Capital/ Modal Sosial": "Skor_Modal_Sosial",
    "Conflicts and offensive behavior/Konflik dan perilaku ofensif": "Skor_Konflik_Ofensif",
    "Health and well-being": "Skor_Kesehatan_Wellbeing",
    "PERSONALITY": "Skor_Kepribadian_Efikasi"
}

# DAFTAR SUB-DIMENSI PER KATEGORI
SUBDIMENSIONS_BY_CATEGORY = {
    "Demands at work (Tuntutan Pekerjaan)": [
        "Quantitative Demands / Tuntutan Kuantitatif",
        "Work Pace / Laju Kerja",
        "Cognitive Demands / Tuntutan Kognitif",
        "Emotional Demands / Tuntutan Emosional",
        "Demands for Hiding Emotions / Tuntutan untuk Menyembunyikan Emosi"
    ],
    "Work organization and job contents/ Pengorganisasian kerja dan isi pekerjaan": [
        "Influence at Work / Pengaruh di Tempat Kerja",
        "Possibilities for Development / Kemungkinan Pengembangan",
        "Variation of Work / Variasi Pekerjaan",
        "Control over Working time / Kendali atas waktu kerja",
        "Meaning of Work / Makna Kerja"
    ],
    "Interpersonal Relations and Leadership/ Hubungan Antarpribadi dan Kepemimpinan": [
        "Predictability / Prediktabilitas",
        "Recognition / Pengakuan",
        "Role Clarity / Kejelasan Peran",
        "Role Conflicts / Konflik Peran",
        "llegitimate Tasks / Tugas yang tidak sah",
        "Quality of Leadership / Kualitas Kepemimpinan",
        "Social Support from Supervisor / Dukungan Sosial dari Atasan",
        "Social Support from Colleagues / Dukungan Sosial dari Rekan Kerja",
        "Sense of Community at Work / Rasa Kebersamaan di Tempat Kerja"
    ],
    "Work Individual Interface/ Antarmuka Kerja Individu": [
        "Job Insecurity",
        "Insecurity over Working Conditions",
        "Quality of Work/ Kualitas Kerja",
        "Job Satisfaction/ Kepuasan Kerja",
        "Work Life Conflict/ Konflik antara Pekerjaan dan Kehidupan Pribadi"
    ],
    "Social Capital/ Modal Sosial": [
        "Horizontal Trust/ Kepercayaan Horizontal",
        "Vertical Trust/ Kepercayaan Vertikal",
        "Organizational Justice/ Keadilan Organisasional"
    ],
    "Conflicts and offensive behavior/Konflik dan perilaku ofensif": [
        "Gossip and Slander/ Gosip dan Fitnah",
        "Conflicts and Quarrels/ Konflik dan Pertengkaran",
        "Threats of Violence/ Ancaman Kekerasan",
        "Bullying/ Perundungan"
    ],
    "Health and well-being": [
        "Self Rated Health / Kesehatan yang Dinilai Sendiri",
        "Stress/stress",
        "Somatic Stress",
        "Cognitive Stress"
    ],
    "PERSONALITY": [
        "Self-Efficacy"
    ]
}

# NAMA KOLOM UNTUK SKOR SETIAP SUB-DIMENSI
SUBDIMENSION_COLUMNS = {
    "Quantitative Demands / Tuntutan Kuantitatif": "Sub_Tuntutan_Kuantitatif",
    "Work Pace / Laju Kerja": "Sub_Laju_Kerja",
    "Cognitive Demands / Tuntutan Kognitif": "Sub_Tuntutan_Kognitif",
    "Emotional Demands / Tuntutan Emosional": "Sub_Tuntutan_Emosional",
    "Demands for Hiding Emotions / Tuntutan untuk Menyembunyikan Emosi": "Sub_Tuntutan_Menyembunyikan_Emosi",
    "Influence at Work / Pengaruh di Tempat Kerja": "Sub_Pengaruh_Tempat_Kerja",
    "Possibilities for Development / Kemungkinan Pengembangan": "Sub_Kemungkinan_Pengembangan",
    "Variation of Work / Variasi Pekerjaan": "Sub_Variasi_Pekerjaan",
    "Control over Working time / Kendali atas waktu kerja": "Sub_Kendali_Waktu_Kerja",
    "Meaning of Work / Makna Kerja": "Sub_Makna_Kerja",
    "Predictability / Prediktabilitas": "Sub_Prediktabilitas",
    "Recognition / Pengakuan": "Sub_Pengakuan",
    "Role Clarity / Kejelasan Peran": "Sub_Kejelasan_Peran",
    "Role Conflicts / Konflik Peran": "Sub_Konflik_Peran",
    "llegitimate Tasks / Tugas yang tidak sah": "Sub_Tugas_Tidak_Sah",
    "Quality of Leadership / Kualitas Kepemimpinan": "Sub_Kualitas_Kepemimpinan",
    "Social Support from Supervisor / Dukungan Sosial dari Atasan": "Sub_Dukungan_Sosial_Atasan",
    "Social Support from Colleagues / Dukungan Sosial dari Rekan Kerja": "Sub_Dukungan_Sosial_Rekan_Kerja",
    "Sense of Community at Work / Rasa Kebersamaan di Tempat Kerja": "Sub_Rasa_Kebersamaan",
    "Job Insecurity": "Sub_Job_Insecurity",
    "Insecurity over Working Conditions": "Sub_Insecurity_Working_Conditions",
    "Quality of Work/ Kualitas Kerja": "Sub_Kualitas_Kerja",
    "Job Satisfaction/ Kepuasan Kerja": "Sub_Kepuasan_Kerja",
    "Work Life Conflict/ Konflik antara Pekerjaan dan Kehidupan Pribadi": "Sub_Konflik_Pekerjaan_Kehidupan_Pribadi",
    "Horizontal Trust/ Kepercayaan Horizontal": "Sub_Kepercayaan_Horizontal",
    "Vertical Trust/ Kepercayaan Vertikal": "Sub_Kepercayaan_Vertikal",
    "Organizational Justice/ Keadilan Organisasional": "Sub_Keadilan_Organisasional",
    "Gossip and Slander/ Gosip dan Fitnah": "Sub_Gosip_Fitnah",
    "Conflicts and Quarrels/ Gosip dan Fitnah": "Sub_Pertengkaran_Konflik",
    "Threats of Violence/ Ancaman Kekerasan": "Sub_Ancaman_Kekerasan",
    "Bullying/ Perundungan": "Sub_Perundungan",
    "Self Rated Health / Kesehatan yang Dinilai Sendiri": "Sub_Kesehatan_Dinilai_Diri_Sendiri",
    "Stress/stress": "Sub_Stress",
    "Somatic Stress": "Sub_Somatic_Stress",
    "Cognitive Stress": "Sub_Cognitive_Stress",
    "Self-Efficacy": "Sub_Self_Efficacy"
}

# KLASIFIKASI POLARITAS SUB-DIMENSI: FAVORABLE VS UNFAVORABLE
# Ketentuan Kategori Skor (0-100):
# 0 - 33.33     -> Rendah
# 33.34 - 66.66 -> Sedang
# 66.67 - 100   -> Tinggi
SUBDIMENSION_POLARITY = {
    # Demands at work (Tuntutan Pekerjaan)
    "Quantitative Demands / Tuntutan Kuantitatif": "Unfavorable",
    "Work Pace / Laju Kerja": "Unfavorable",
    "Cognitive Demands / Tuntutan Kognitif": "Unfavorable",
    "Emotional Demands / Tuntutan Emosional": "Unfavorable",
    "Demands for Hiding Emotions / Tuntutan untuk Menyembunyikan Emosi": "Unfavorable",

    # Work organization and job contents
    "Influence at Work / Pengaruh di Tempat Kerja": "Favorable",
    "Possibilities for Development / Kemungkinan Pengembangan": "Favorable",
    "Variation of Work / Variasi Pekerjaan": "Favorable",
    "Control over Working time / Kendali atas waktu kerja": "Favorable",
    "Meaning of Work / Makna Kerja": "Favorable",

    # Interpersonal Relations and Leadership
    "Predictability / Prediktabilitas": "Favorable",
    "Recognition / Pengakuan": "Favorable",
    "Role Clarity / Kejelasan Peran": "Favorable",
    "Role Conflicts / Konflik Peran": "Unfavorable",
    "llegitimate Tasks / Tugas yang tidak sah": "Unfavorable",
    "Quality of Leadership / Kualitas Kepemimpinan": "Favorable",
    "Social Support from Supervisor / Dukungan Sosial dari Atasan": "Favorable",
    "Social Support from Colleagues / Dukungan Sosial dari Rekan Kerja": "Favorable",
    "Sense of Community at Work / Rasa Kebersamaan di Tempat Kerja": "Favorable",

    # Work Individual Interface
    "Job Insecurity": "Unfavorable",
    "Insecurity over Working Conditions": "Unfavorable",
    "Quality of Work/ Kualitas Kerja": "Favorable",
    "Job Satisfaction/ Kepuasan Kerja": "Favorable",
    "Work Life Conflict/ Konflik antara Pekerjaan dan Kehidupan Pribadi": "Unfavorable",

    # Social Capital
    "Horizontal Trust/ Kepercayaan Horizontal": "Favorable",
    "Vertical Trust/ Kepercayaan Vertikal": "Favorable",
    "Organizational Justice/ Keadilan Organisasional": "Favorable",

    # Conflicts and offensive behavior
    "Gossip and Slander/ Gosip dan Fitnah": "Unfavorable",
    "Conflicts and Quarrels/ Gosip dan Fitnah": "Unfavorable",
    "Threats of Violence/ Ancaman Kekerasan": "Unfavorable",
    "Bullying/ Perundungan": "Unfavorable",

    # Health and well-being
    "Self Rated Health / Kesehatan yang Dinilai Sendiri": "Favorable",
    "Stress/stress": "Unfavorable",
    "Somatic Stress": "Unfavorable",
    "Cognitive Stress": "Unfavorable",

    # PERSONALITY
    "Self-Efficacy": "Favorable"
}

def get_score_level(score):
    """
    Kategori tingkat skor berdasarkan ketentuan:
    0 - 33.33     -> Rendah
    33.34 - 66.66 -> Sedang
    66.67 - 100   -> Tinggi
    """
    if score is None:
        return "-"
    try:
        val = float(score)
    except (ValueError, TypeError):
        return "-"
    if val <= 33.33:
        return "Rendah"
    elif val <= 66.66:
        return "Sedang"
    else:
        return "Tinggi"

def get_subdimension_status(sub_name, score):
    """
    Menentukan kategori (Rendah, Sedang, Tinggi), status interpretasi risiko,
    dan kode warna indikator berdasarkan polaritas Favorable / Unfavorable.
    """
    if score is None:
        return "-", "⚪ Belum Ada Data", "#94a3b8"
    
    level = get_score_level(score)
    polarity = SUBDIMENSION_POLARITY.get(sub_name, "Favorable")

    if polarity == "Favorable":
        if level == "Tinggi":
            status_text = "🟢 Baik (Risiko Rendah)"
            color = "#10b981"
        elif level == "Sedang":
            status_text = "🟡 Sedang (Risiko Sedang)"
            color = "#f59e0b"
        else:
            status_text = "🔴 Kurang (Risiko Tinggi)"
            color = "#ef4444"
    else:
        if level == "Rendah":
            status_text = "🟢 Baik (Risiko Rendah)"
            color = "#10b981"
        elif level == "Sedang":
            status_text = "🟡 Sedang (Risiko Sedang)"
            color = "#f59e0b"
        else:
            status_text = "🔴 Bahaya (Risiko Tinggi)"
            color = "#ef4444"

    return level, status_text, color

# LABEL DWIBAHASA (INGGRIS & INDONESIA) UNTUK SUB-DIMENSI
SUBDIMENSION_LABELS = {
    # Demands at work (Tuntutan Pekerjaan)
    "Quantitative Demands / Tuntutan Kuantitatif": {"en": "Quantitative Demands", "id": "Tuntutan Kuantitatif"},
    "Work Pace / Laju Kerja": {"en": "Work Pace", "id": "Laju Kerja"},
    "Cognitive Demands / Tuntutan Kognitif": {"en": "Cognitive Demands", "id": "Tuntutan Kognitif"},
    "Emotional Demands / Tuntutan Emosional": {"en": "Emotional Demands", "id": "Tuntutan Emosional"},
    "Demands for Hiding Emotions / Tuntutan untuk Menyembunyikan Emosi": {"en": "Demands for Hiding Emotions", "id": "Tuntutan untuk Menyembunyikan Emosi"},

    # Work organization and job contents
    "Influence at Work / Pengaruh di Tempat Kerja": {"en": "Influence at Work", "id": "Pengaruh di Tempat Kerja"},
    "Possibilities for Development / Kemungkinan Pengembangan": {"en": "Possibilities for Development", "id": "Kemungkinan Pengembangan"},
    "Variation of Work / Variasi Pekerjaan": {"en": "Variation of Work", "id": "Variasi Pekerjaan"},
    "Control over Working time / Kendali atas waktu kerja": {"en": "Control over Working time", "id": "Kendali atas waktu kerja"},
    "Meaning of Work / Makna Kerja": {"en": "Meaning of Work", "id": "Makna Kerja"},

    # Interpersonal Relations and Leadership
    "Predictability / Prediktabilitas": {"en": "Predictability", "id": "Prediktabilitas"},
    "Recognition / Pengakuan": {"en": "Recognition", "id": "Pengakuan"},
    "Role Clarity / Kejelasan Peran": {"en": "Role Clarity", "id": "Kejelasan Peran"},
    "Role Conflicts / Konflik Peran": {"en": "Role Conflicts", "id": "Konflik Peran"},
    "llegitimate Tasks / Tugas yang tidak sah": {"en": "Illegitimate Tasks", "id": "Tugas yang tidak sah"},
    "Quality of Leadership / Kualitas Kepemimpinan": {"en": "Quality of Leadership", "id": "Kualitas Kepemimpinan"},
    "Social Support from Supervisor / Dukungan Sosial dari Atasan": {"en": "Social Support from Supervisor", "id": "Dukungan Sosial dari Atasan"},
    "Social Support from Colleagues / Dukungan Sosial dari Rekan Kerja": {"en": "Social Support from Colleagues", "id": "Dukungan Sosial dari Rekan Kerja"},
    "Sense of Community at Work / Rasa Kebersamaan di Tempat Kerja": {"en": "Sense of Community at Work", "id": "Rasa Kebersamaan di Tempat Kerja"},

    # Work Individual Interface
    "Job Insecurity": {"en": "Job Insecurity", "id": "Ketidakamanan Kerja"},
    "Insecurity over Working Conditions": {"en": "Insecurity over Working Conditions", "id": "Ketidakamanan Kondisi Kerja"},
    "Quality of Work/ Kualitas Kerja": {"en": "Quality of Work", "id": "Kualitas Kerja"},
    "Job Satisfaction/ Kepuasan Kerja": {"en": "Job Satisfaction", "id": "Kepuasan Kerja"},
    "Work Life Conflict/ Konflik antara Pekerjaan dan Kehidupan Pribadi": {"en": "Work Life Conflict", "id": "Konflik antara Pekerjaan dan Kehidupan Pribadi"},

    # Social Capital
    "Horizontal Trust/ Kepercayaan Horizontal": {"en": "Horizontal Trust", "id": "Kepercayaan Horizontal"},
    "Vertical Trust/ Kepercayaan Vertikal": {"en": "Vertical Trust", "id": "Kepercayaan Vertikal"},
    "Organizational Justice/ Keadilan Organisasional": {"en": "Organizational Justice", "id": "Keadilan Organisasional"},

    # Conflicts and offensive behavior
    "Gossip and Slander/ Gosip dan Fitnah": {"en": "Gossip and Slander", "id": "Gosip dan Fitnah"},
    "Conflicts and Quarrels/ Gosip dan Fitnah": {"en": "Conflicts and Quarrels", "id": "Pertengkaran dan Konflik"},
    "Threats of Violence/ Ancaman Kekerasan": {"en": "Threats of Violence", "id": "Ancaman Kekerasan"},
    "Bullying/ Perundungan": {"en": "Bullying", "id": "Perundungan"},

    # Health and well-being
    "Self Rated Health / Kesehatan yang Dinilai Sendiri": {"en": "Self Rated Health", "id": "Kesehatan yang Dinilai Sendiri"},
    "Stress/stress": {"en": "Stress", "id": "Stres"},
    "Somatic Stress": {"en": "Somatic Stress", "id": "Stres Somatik"},
    "Cognitive Stress": {"en": "Cognitive Stress", "id": "Stres Kognitif"},

    # PERSONALITY
    "Self-Efficacy": {"en": "Self-Efficacy", "id": "Efikasi Diri"}
}

def get_subdimension_badge_style(level, polarity):
    """
    Mengembalikan style warna untuk pill badge kategori (Rendah, Sedang, Tinggi)
    dan batang progress bar sesuai referensi visual UI horizontal bar.
    """
    if polarity == "Favorable":
        bar_color = "rgba(34, 197, 94, 0.45)"
        if level == "Tinggi":
            return {"bg": "#ecfdf5", "text": "#059669", "border": "#a7f3d0", "bar": bar_color, "bar_border": "#334155"}
        elif level == "Sedang":
            return {"bg": "#fffbeb", "text": "#d97706", "border": "#fde68a", "bar": bar_color, "bar_border": "#334155"}
        else:
            return {"bg": "#fef2f2", "text": "#dc2626", "border": "#fecaca", "bar": bar_color, "bar_border": "#334155"}
    else:
        bar_color = "rgba(239, 68, 68, 0.45)"
        if level == "Rendah":
            return {"bg": "#ecfdf5", "text": "#059669", "border": "#a7f3d0", "bar": bar_color, "bar_border": "#334155"}
        elif level == "Sedang":
            return {"bg": "#fffbeb", "text": "#d97706", "border": "#fde68a", "bar": bar_color, "bar_border": "#334155"}
        else:
            return {"bg": "#fef2f2", "text": "#dc2626", "border": "#fecaca", "bar": bar_color, "bar_border": "#334155"}

def render_horizontal_subdimension_table(items, title, subtitle="Berikut adalah hasil penilaian pada setiap subdimensi dalam kategori ini."):
    """
    Menghasilkan HTML Card Table dengan Horizontal Barchart per sub-bidang.
    """
    rows_html = ""
    for idx, item in enumerate(items, 1):
        s_name = item["sub_name"]
        score = float(item["score"])
        score_clamped = min(max(score, 0.0), 100.0)

        label_info = SUBDIMENSION_LABELS.get(s_name, {"en": s_name, "id": s_name})
        primary_title = label_info["en"]
        secondary_desc = f"({label_info['id']})"

        level = get_score_level(score)
        polarity = SUBDIMENSION_POLARITY.get(s_name, "Favorable")
        style = get_subdimension_badge_style(level, polarity)

        rows_html += f"""
        <tr style="border-bottom: 1px solid #f1f5f9;">
            <td style="padding: 13px 10px; text-align: center; color: #64748b; font-weight: 600; font-size: 13.5px;">{idx}</td>
            <td style="padding: 13px 16px; text-align: left;">
                <div style="font-weight: 700; color: #1e3a8a; font-size: 14.5px; line-height: 1.3;">{primary_title}</div>
                <div style="font-size: 12px; color: #64748b; margin-top: 2px; font-weight: 500;">{secondary_desc}</div>
            </td>
            <td style="padding: 13px 16px; text-align: left;">
                <div style="display: flex; align-items: center; gap: 14px;">
                    <div style="min-width: 42px; font-weight: 700; color: #0f172a; font-size: 15px; text-align: right; font-variant-numeric: tabular-nums;">{score:.1f}</div>
                    <div style="flex: 1; background: #f1f5f9; border-radius: 8px; height: 16px; overflow: hidden; box-shadow: inset 0 1px 2px rgba(0,0,0,0.06); min-width: 140px;">
                        <div style="width: {score_clamped}%; background: {style['bar']}; border: 1.5px solid {style.get('bar_border', '#334155')}; height: 100%; border-radius: 8px; box-sizing: border-box; transition: width 0.4s ease;"></div>
                    </div>
                </div>
            </td>
            <td style="padding: 13px 16px; text-align: center;">
                <span style="display: inline-block; padding: 4px 18px; border-radius: 20px; font-weight: 700; font-size: 12px; background: {style['bg']}; color: {style['text']}; border: 1px solid {style['border']}; letter-spacing: 0.3px;">
                    {level}
                </span>
            </td>
        </tr>
        """

    html = f"""
    <div style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 16px; padding: 22px 26px; box-shadow: 0 4px 18px rgba(15, 23, 42, 0.05); margin-bottom: 22px;">
        <div style="display: flex; align-items: center; gap: 14px; margin-bottom: 18px; padding-bottom: 14px; border-bottom: 1.5px solid #f1f5f9;">
            <div style="background: #fee2e2; border: 1px solid #fecaca; border-radius: 12px; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center; font-size: 22px;">
                📊
            </div>
            <div>
                <h3 style="margin: 0; font-size: 18px; font-weight: 700; color: #0f172a;">{title}</h3>
                <p style="margin: 2px 0 0 0; font-size: 13px; color: #64748b;">{subtitle}</p>
            </div>
        </div>

        <div style="overflow-x: auto;">
            <table style="width: 100%; border-collapse: collapse; font-family: inherit;">
                <thead>
                    <tr style="border-bottom: 1.5px solid #e2e8f0; color: #475569; font-size: 12.5px; font-weight: 700;">
                        <th style="padding: 10px 10px; text-align: center; width: 45px;">No.</th>
                        <th style="padding: 10px 16px; text-align: left;">Subdimensi</th>
                        <th style="padding: 10px 16px; text-align: left; width: 48%;">Skor</th>
                        <th style="padding: 10px 16px; text-align: center; width: 130px;">Kategori</th>
                    </tr>
                </thead>
                <tbody>
                    {rows_html}
                </tbody>
            </table>
        </div>
    </div>
    """
    return html

# =====================================================================
# KONFIGURASI PERTANYAAN JEBAKAN (ATTENTION CHECKS) & VALIDASI RESPON
# =====================================================================
TRAP_QUESTIONS = {
    "CD 4": "Sering",
    "SCX3": "Dalam tingkat yang besar",
    "TM3": "Sebagian waktu",
    "SO5": "Tidak Pernah",
    "SE4": "Cukup Sesuai"
}

def is_trap_answer_correct(qid, answer):
    """Memeriksa apakah jawaban butir jebakan sesuai dengan instruksi yang ditentukan."""
    if answer is None:
        return False
    ans_str = str(answer).strip().lower()
    expected = TRAP_QUESTIONS.get(qid, "").strip().lower()
    if ans_str == expected:
        return True
    if qid == "SE4" and ("tingkat yang cukup besar" in ans_str or "tingkat cukup besar" in ans_str):
        return True
    return False

def validate_survey_response(answers):
    """
    Memvalidasi jawaban responden terhadap seluruh pertanyaan jebakan (Attention Checks).
    Aturan: Wajib dijawab betul semua (5/5) agar berstatus 'Valid'.
    Jika ada salah >= 1, maka berstatus 'Tidak Valid'.
    Returns: (is_valid: bool, correct_count: int, total_trap: int, failed_traps: list)
    """
    if not answers:
        return False, 0, len(TRAP_QUESTIONS), list(TRAP_QUESTIONS.keys())

    correct_count = 0
    failed_traps = []

    for qid in TRAP_QUESTIONS:
        ans = answers.get(qid)
        if is_trap_answer_correct(qid, ans):
            correct_count += 1
        else:
            failed_traps.append(qid)

    total_trap = len(TRAP_QUESTIONS)
    is_valid = (correct_count == total_trap)
    return is_valid, correct_count, total_trap, failed_traps

def compute_validity_for_df(df):
    """
    Memastikan kolom Status_Validitas dan Skor_Validitas terhitung dan tersedia di dataframe.
    Aturan: Wajib dijawab betul semua (5/5) agar berstatus 'Valid'.
    """
    if df is None or df.empty:
        return df

    has_trap_cols = any(qid in df.columns for qid in TRAP_QUESTIONS)
    status_list = []
    skor_list = []

    for _, row in df.iterrows():
        if has_trap_cols:
            ans_dict = {c: row[c] for c in TRAP_QUESTIONS if c in df.columns and pd.notna(row[c])}
            is_valid, correct, total, _ = validate_survey_response(ans_dict)
            status_list.append("Valid" if is_valid else "Tidak Valid")
            skor_list.append(f"{correct}/{total}")
        else:
            status_list.append("Valid")
            skor_list.append(f"{len(TRAP_QUESTIONS)}/{len(TRAP_QUESTIONS)}")

    df["Status_Validitas"] = status_list
    df["Skor_Validitas"] = skor_list
    return df

def calculate_category_scores(answers):
    """
    Menghitung skor rata-rata (0-100) per kategori (Dimensi) dan skor rata-rata total
    answers: dict {id_pertanyaan: jawaban_string}
    """
    category_scores = {}
    all_scores = []
    
    for category, questions in SURVEY_QUESTIONS.items():
        cat_scores = []
        for q in questions:
            qid = q["id"]
            code = q["code"]
            ans = answers.get(qid)
            # 5M adalah kualitatif pelaku; R1-R4 / TRAP_QUESTIONS adalah butir jebakan (bobot 0, tidak dihitung ke skor penilaian)
            if code == "5M" or code.startswith("R") or qid in TRAP_QUESTIONS:
                continue
            score = calculate_score(code, ans)
            if score is not None:
                cat_scores.append(score)
                all_scores.append(score)
        
        if cat_scores:
            avg_cat = sum(cat_scores) / len(cat_scores)
            category_scores[category] = round(avg_cat, 1)
        else:
            category_scores[category] = 0.0
            
    overall_avg = round(sum(all_scores) / len(all_scores), 1) if all_scores else 0.0
    return category_scores, overall_avg

def calculate_subdimension_scores(answers):
    """
    Menghitung skor rata-rata (0-100) per sub-dimensi.
    answers: dict {id_pertanyaan: jawaban_string}
    Returns: dict {sub_name: float_score}
    """
    sub_scores = {}
    for cat, questions in SURVEY_QUESTIONS.items():
        sub_map = {}
        for q in questions:
            sub = q.get("sub", cat)
            sub_map.setdefault(sub, []).append(q)
        
        for sub, qlist in sub_map.items():
            scores = []
            for q in qlist:
                qid = q["id"]
                code = q["code"]
                # 5M adalah kualitatif pelaku; R1-R4 / TRAP_QUESTIONS adalah butir jebakan (bobot 0, tidak dihitung ke skor penilaian)
                if code == "5M" or code.startswith("R") or qid in TRAP_QUESTIONS:
                    continue
                ans = answers.get(qid)
                score = calculate_score(code, ans)
                if score is not None:
                    scores.append(score)
            if scores:
                sub_scores[sub] = round(sum(scores) / len(scores), 1)
            else:
                sub_scores[sub] = 0.0
    return sub_scores

def compute_subdimensions_for_df(df):
    """
    Menghitung dan melengkapi kolom-kolom sub-dimensi jika belum ada pada dataframe.
    """
    if df is None or df.empty:
        return df
    
    missing_cols = [col for col in SUBDIMENSION_COLUMNS.values() if col not in df.columns]
    if not missing_cols:
        return df

    new_cols_data = {col: [] for col in SUBDIMENSION_COLUMNS.values()}
    
    for _, row in df.iterrows():
        ans_dict = {c: row[c] for c in df.columns if pd.notna(row[c])}
        sub_scores = calculate_subdimension_scores(ans_dict)
        for sub_name, col_name in SUBDIMENSION_COLUMNS.items():
            new_cols_data[col_name].append(sub_scores.get(sub_name, 0.0))
            
    for col_name, data in new_cols_data.items():
        if col_name not in df.columns:
            df[col_name] = data
        
    return df

# =====================================================================
# SNAPSHOT DEFAULT & PENGELOLAAN KONFIGURASI DINAMIS (ADMIN EDITOR)
# =====================================================================
VALID_RESPONSE_CODES = list(SCORING_MAP.keys()) + ["5M"]

DEFAULT_SCORING_MAP = copy.deepcopy(SCORING_MAP)
DEFAULT_PILIHAN_5M = copy.deepcopy(PILIHAN_5M)
DEFAULT_SURVEY_QUESTIONS = copy.deepcopy(SURVEY_QUESTIONS)
DEFAULT_CATEGORY_METADATA = copy.deepcopy(CATEGORY_METADATA)
DEFAULT_SUBDIMENSION_LABELS = copy.deepcopy(SUBDIMENSION_LABELS)
DEFAULT_SUBDIMENSION_POLARITY = copy.deepcopy(SUBDIMENSION_POLARITY)

def get_default_survey_config():
    """Mengembalikan salinan konfigurasi default survei (pertanyaan, dimensi, sub-dimensi, dan opsi jawaban)."""
    return {
        "scoring_map": copy.deepcopy(DEFAULT_SCORING_MAP),
        "pilihan_5m": copy.deepcopy(DEFAULT_PILIHAN_5M),
        "survey_questions": copy.deepcopy(DEFAULT_SURVEY_QUESTIONS),
        "category_metadata": copy.deepcopy(DEFAULT_CATEGORY_METADATA),
        "subdimension_labels": copy.deepcopy(DEFAULT_SUBDIMENSION_LABELS),
        "subdimension_polarity": copy.deepcopy(DEFAULT_SUBDIMENSION_POLARITY),
    }

def get_current_survey_config():
    """Mengembalikan salinan konfigurasi survei yang sedang aktif di memori."""
    return {
        "scoring_map": copy.deepcopy(SCORING_MAP),
        "pilihan_5m": copy.deepcopy(PILIHAN_5M),
        "survey_questions": copy.deepcopy(SURVEY_QUESTIONS),
        "category_metadata": copy.deepcopy(CATEGORY_METADATA),
        "subdimension_labels": copy.deepcopy(SUBDIMENSION_LABELS),
        "subdimension_polarity": copy.deepcopy(SUBDIMENSION_POLARITY),
    }

def apply_survey_config(config):
    """
    Menerapkan konfigurasi survei (hasil edit admin) secara in-place ke objek
    SCORING_MAP, PILIHAN_5M, SURVEY_QUESTIONS, CATEGORY_METADATA, SUBDIMENSION_LABELS, dan SUBDIMENSION_POLARITY.
    """
    if not isinstance(config, dict):
        return

    if isinstance(config.get("scoring_map"), dict) and config["scoring_map"]:
        merged_scoring = copy.deepcopy(DEFAULT_SCORING_MAP)
        for k, v in config["scoring_map"].items():
            if isinstance(v, dict) and v:
                merged_scoring[str(k)] = v
        SCORING_MAP.clear()
        SCORING_MAP.update(merged_scoring)
        VALID_RESPONSE_CODES[:] = list(SCORING_MAP.keys()) + ["5M"]

    if isinstance(config.get("pilihan_5m"), list) and config["pilihan_5m"]:
        cleaned_5m = [str(x).strip() for x in config["pilihan_5m"] if str(x).strip()]
        if cleaned_5m:
            PILIHAN_5M.clear()
            PILIHAN_5M.extend(cleaned_5m)

    if isinstance(config.get("survey_questions"), dict) and config["survey_questions"]:
        SURVEY_QUESTIONS.clear()
        SURVEY_QUESTIONS.update(copy.deepcopy(config["survey_questions"]))

    if isinstance(config.get("category_metadata"), dict) and config["category_metadata"]:
        merged_meta = copy.deepcopy(DEFAULT_CATEGORY_METADATA)
        for k, v in config["category_metadata"].items():
            if isinstance(v, dict):
                base = merged_meta.get(k, {"label": k, "short": k, "icon": "📁", "desc": ""})
                base.update(v)
                merged_meta[k] = base
        CATEGORY_METADATA.clear()
        CATEGORY_METADATA.update(merged_meta)

    if isinstance(config.get("subdimension_labels"), dict) and config["subdimension_labels"]:
        merged_labels = copy.deepcopy(DEFAULT_SUBDIMENSION_LABELS)
        for k, v in config["subdimension_labels"].items():
            if isinstance(v, dict):
                base = merged_labels.get(k, {"en": k, "id": k})
                base.update(v)
                merged_labels[k] = base
        SUBDIMENSION_LABELS.clear()
        SUBDIMENSION_LABELS.update(merged_labels)

    if isinstance(config.get("subdimension_polarity"), dict) and config["subdimension_polarity"]:
        merged_pol = copy.deepcopy(DEFAULT_SUBDIMENSION_POLARITY)
        for k, v in config["subdimension_polarity"].items():
            if v in ("Favorable", "Unfavorable"):
                merged_pol[k] = v
        SUBDIMENSION_POLARITY.clear()
        SUBDIMENSION_POLARITY.update(merged_pol)

def get_subdimension_display_name(sub_key):
    """Mengembalikan nama tampilan sub-dimensi terbaru dari SUBDIMENSION_LABELS."""
    lbl = SUBDIMENSION_LABELS.get(sub_key)
    if not lbl:
        return sub_key
    en_txt = str(lbl.get("en", "")).strip()
    id_txt = str(lbl.get("id", "")).strip()
    if en_txt and id_txt and en_txt.lower() != id_txt.lower():
        return f"{en_txt} / {id_txt}"
    return en_txt or id_txt or sub_key


# =====================================================================
# KONFIGURASI KUESIONER 2: DEPRESSION ANXIETY STRESS SCALES (DASS-42)
# =====================================================================
DASS42_OPTIONS = [
    "0 - Tidak ada atau tidak pernah",
    "1 - Sesuai dengan yang dialami sampai tingkat tertentu, atau kadang-kadang",
    "2 - Sering",
    "3 - Sangat sesuai dengan yang dialami, atau hampir setiap saat"
]

DASS42_SCORING_MAP = {
    "0 - Tidak sesuai dengan saya sama sekali, atau tidak pernah": 0,
    "1 - Sesuai dengan saya sampai tingkat tertentu, atau kadang kadang": 1,
    "2 - Sesuai dengan saya sampai batas yang dapat dipertimbangkan / lumayan sering.": 2,
    "3 - Sangat sesuai dengan saya, atau sering sekali.": 3,
    "0": 0,
    "1": 1,
    "2": 2,
    "3": 3,
}

# Pemetaan nomor item (1-42) ke masing-masing subskala (masing-masing 14 item)
DASS42_SUBSCALE_ITEMS = {
    "Depresi": [3, 5, 10, 13, 16, 17, 21, 24, 26, 31, 34, 37, 38, 42],
    "Kecemasan": [2, 4, 7, 9, 15, 19, 20, 23, 25, 28, 30, 36, 40, 41],
    "Stress": [1, 6, 8, 11, 12, 14, 18, 22, 27, 29, 32, 33, 35, 39],
}

DASS42_SUBSCALE_COLUMNS = {
    "Depresi": "Skor_DASS42_Depresi",
    "Kecemasan": "Skor_DASS42_Kecemasan",
    "Stress": "Skor_DASS42_Stress",
}

DASS42_SEVERITY_ORDER = ["Normal", "Ringan", "Sedang", "Parah", "Sangat parah"]

DASS42_QUESTIONS = [
    {"id": "DASS_1", "no": 1, "subscale": "Stress", "text": "Saya merasa bahwa diri saya menjadi marah karena hal-hal sepele"},
    {"id": "DASS_2", "no": 2, "subscale": "Kecemasan", "text": "Saya merasa bibir saya sering kering"},
    {"id": "DASS_3", "no": 3, "subscale": "Depresi", "text": "Saya sama sekali tidak dapat merasakan perasaan positif."},
    {"id": "DASS_4", "no": 4, "subscale": "Kecemasan", "text": "Saya mengalami kesulitan bernafas (misalnya : seringkali terengah-engah atau tidak dapat bernafas padahal tidak melakukan aktivitas fisik sebelumnya)"},
    {"id": "DASS_5", "no": 5, "subscale": "Depresi", "text": "Saya sepertinya tidak kuat lagi untuk melakukan suatu kegiatan"},
    {"id": "DASS_6", "no": 6, "subscale": "Stress", "text": "Saya cenderung bereaksi berlebihan terhadap suatu situasi"},
    {"id": "DASS_7", "no": 7, "subscale": "Kecemasan", "text": "Saya merasa goyah (misalnya : kaki terasa mau ’copot’)"},
    {"id": "DASS_8", "no": 8, "subscale": "Stress", "text": "Saya merasa sulit untuk bersantai"},
    {"id": "DASS_9", "no": 9, "subscale": "Kecemasan", "text": "Saya menemukan diri saya berada dalam situasi yang membuat saya merasa sangat cemas dan saya akan merasa sangat lega jika semua ini berakhir"},
    {"id": "DASS_10", "no": 10, "subscale": "Depresi", "text": "Saya merasa tidak ada hal yang dapat diharapkan di masa depan"},
    {"id": "DASS_11", "no": 11, "subscale": "Stress", "text": "Saya menemukan diri saya mudah merasa kesal"},
    {"id": "DASS_12", "no": 12, "subscale": "Stress", "text": "Saya merasa telah menghabiskan banyak energi untuk merasa cemas"},
    {"id": "DASS_13", "no": 13, "subscale": "Depresi", "text": "Saya merasa sedih dan tertekan"},
    {"id": "DASS_14", "no": 14, "subscale": "Stress", "text": "TSaya menemukan diri saya menjadi tidak sabar ketika mengalami penundaan (misalnya : kemacetan lalu lintas, menunggu sesuatu)"},
    {"id": "DASS_15", "no": 15, "subscale": "Kecemasan", "text": "Saya merasa lemas seperti mau pingsan"},
    {"id": "DASS_16", "no": 16, "subscale": "Depresi", "text": "Saya merasa saya kehilangan minat akan segala hal"},
    {"id": "DASS_17", "no": 17, "subscale": "Depresi", "text": "Saya merasa bahwa saya tidak berharga sebagai seorang manusia"},
    {"id": "DASS_18", "no": 18, "subscale": "Stress", "text": "Saya merasa bahwa saya mudah tersinggung"},
    {"id": "DASS_19", "no": 19, "subscale": "Kecemasan", "text": "Saya berkeringat secara berlebihan (misalnya : tangan berkeringat), padahal temperatur tidak panas atau tidak melakukan aktivitas fisik sebelumnya"},
    {"id": "DASS_20", "no": 20, "subscale": "Kecemasan", "text": "Saya merasa takut tanpa alasan yang jelas"},
    {"id": "DASS_21", "no": 21, "subscale": "Depresi", "text": "Saya merasa bahwa hidup tidak bermanfaat"},
    {"id": "DASS_22", "no": 22, "subscale": "Stress", "text": "Saya merasa sulit untuk beristirahat"},
    {"id": "DASS_23", "no": 23, "subscale": "Kecemasan", "text": "Saya mengalami kesulitan dalam menelan"},
    {"id": "DASS_24", "no": 24, "subscale": "Depresi", "text": "Saya tidak dapat merasakan kenikmatan dari berbagai hal yang saya lakukan"},
    {"id": "DASS_25", "no": 25, "subscale": "Kecemasan", "text": "Saya menyadari kegiatan jantung, walaupun saya tidak sehabis melakukan aktivitas fisik (misalnya : merasa detak jantung meningkat atau melemah)"},
    {"id": "DASS_26", "no": 26, "subscale": "Depresi", "text": "Saya merasa putus asa dan sedih"},
    {"id": "DASS_27", "no": 27, "subscale": "Stress", "text": "Saya merasa bahwa saya sangat mudah marah"},
    {"id": "DASS_28", "no": 28, "subscale": "Kecemasan", "text": "Saya merasa saya hampir panik"},
    {"id": "DASS_29", "no": 29, "subscale": "Stress", "text": "Saya merasa sulit untuk tenang setelah sesuatu membuat saya kesal"},
    {"id": "DASS_30", "no": 30, "subscale": "Kecemasan", "text": "Saya  takut bahwa  saya  akan  ‘terhambat’ oleh  tugas- tugas sepele yang tidak biasa saya lakukan"},
    {"id": "DASS_31", "no": 31, "subscale": "Depresi", "text": "Saya sulit merasa antusias dalam hal apapun"},
    {"id": "DASS_32", "no": 32, "subscale": "Stress", "text": "Saya  sulit  untuk  sabar  dalam  menghadapi  gangguan terhadap hal yang sedang saya lakukan"},
    {"id": "DASS_33", "no": 33, "subscale": "Stress", "text": "Saya sedang merasa gelisah"},
    {"id": "DASS_34", "no": 34, "subscale": "Depresi", "text": "Saya merasa bahwa saya tidak berharga"},
    {"id": "DASS_35", "no": 35, "subscale": "Stress", "text": "Saya tidak dapat memaklumi hal apapun yang menghalangi saya untuk menyelesaikan hal yang sedang saya lakukan"},
    {"id": "DASS_36", "no": 36, "subscale": "Kecemasan", "text": "Saya merasa sangat ketakutan"},
    {"id": "DASS_37", "no": 37, "subscale": "Depresi", "text": "Saya melihat tidak ada harapan untuk masa depan"},
    {"id": "DASS_38", "no": 38, "subscale": "Depresi", "text": "Saya merasa bahwa hidup tidak berarti"},
    {"id": "DASS_39", "no": 39, "subscale": "Stress", "text": "Saya menemukan diri saya mudah gelisah"},
    {"id": "DASS_40", "no": 40, "subscale": "Kecemasan", "text": "Saya  merasa  khawatir  dengan  situasi  dimana  saya mungkin menjadi panik dan mempermalukan diri sendiri"},
    {"id": "DASS_41", "no": 41, "subscale": "Kecemasan", "text": "Saya merasa gemetar (misalnya : pada tangan)"},
    {"id": "DASS_42", "no": 42, "subscale": "Depresi", "text": "Saya  merasa  sulit  untuk  meningkatkan  inisiatif  dalam melakukan sesuatu"},
]

def calculate_dass42_item_score(answer):
    """Menghitung skor numerik (0-3) untuk satu butir pertanyaan DASS-42."""
    if answer is None:
        return None
    ans_str = str(answer).strip()
    if ans_str in DASS42_SCORING_MAP:
        return DASS42_SCORING_MAP[ans_str]
    if len(ans_str) > 0 and ans_str[0] in ("0", "1", "2", "3"):
        return int(ans_str[0])
    try:
        val = int(float(ans_str))
        if 0 <= val <= 3:
            return val
    except (ValueError, TypeError):
        pass
    return None

def get_dass42_severity(subscale, score):
    """
    Menentukan tingkat keparahan DASS-42 berdasarkan jumlah skor subskala (0-42):
    - Depresi   : 0-9 Normal, 10-13 Ringan, 14-20 Sedang, 21-27 Parah, >=28 Sangat parah
    - Kecemasan : 0-7 Normal, 8-9 Ringan, 10-14 Sedang, 15-19 Parah, >=20 Sangat parah
    - Stress    : 0-14 Normal, 15-18 Ringan, 19-25 Sedang, 26-33 Parah, >=34 Sangat parah
    """
    if score is None:
        return "Normal"
    val = float(score)
    sub = str(subscale).strip().lower()

    if "depresi" in sub or "depression" in sub:
        if val <= 9:
            return "Normal"
        elif val <= 13:
            return "Ringan"
        elif val <= 20:
            return "Sedang"
        elif val <= 27:
            return "Parah"
        else:
            return "Sangat parah"
    elif "cemas" in sub or "anxiety" in sub:
        if val <= 7:
            return "Normal"
        elif val <= 9:
            return "Ringan"
        elif val <= 14:
            return "Sedang"
        elif val <= 19:
            return "Parah"
        else:
            return "Sangat parah"
    elif "stress" in sub or "stres" in sub:
        if val <= 14:
            return "Normal"
        elif val <= 18:
            return "Ringan"
        elif val <= 25:
            return "Sedang"
        elif val <= 33:
            return "Parah"
        else:
            return "Sangat parah"
    return "Normal"

def calculate_dass42_scores(answers):
    """
    Menghitung skor total masing-masing subskala DASS-42 (penjumlahan langsung 14 item, rentang 0-42),
    total keseluruhan (0-126), dan kategori keparahan masing-masing subskala.
    """
    subscale_scores = {}
    severity_levels = {}
    total_score = 0

    for sub_name, item_nos in DASS42_SUBSCALE_ITEMS.items():
        sub_sum = 0
        for no in item_nos:
            qid = f"DASS_{no}"
            ans = answers.get(qid) if answers else None
            sc = calculate_dass42_item_score(ans)
            if sc is not None:
                sub_sum += sc
        subscale_scores[sub_name] = sub_sum
        severity_levels[sub_name] = get_dass42_severity(sub_name, sub_sum)
        total_score += sub_sum

    return subscale_scores, total_score, severity_levels

def compute_dass42_for_df(df):
    """Memastikan kolom skor dan tingkat keparahan DASS-42 terhitung dan valid pada DataFrame."""
    if df is None or df.empty:
        return df

    q_ids = [q["id"] for q in DASS42_QUESTIONS]
    has_q_cols = any(qid in df.columns for qid in q_ids)

    if has_q_cols:
        dep_list, anx_list, str_list, tot_list = [], [], [], []
        dep_sev, anx_sev, str_sev = [], [], []
        for _, row in df.iterrows():
            ans_dict = {qid: row[qid] for qid in q_ids if qid in df.columns and pd.notna(row[qid])}
            scores, tot, sevs = calculate_dass42_scores(ans_dict)
            dep_list.append(scores["Depresi"])
            anx_list.append(scores["Kecemasan"])
            str_list.append(scores["Stress"])
            tot_list.append(tot)
            dep_sev.append(sevs["Depresi"])
            anx_sev.append(sevs["Kecemasan"])
            str_sev.append(sevs["Stress"])
        df["Skor_DASS42_Depresi"] = dep_list
        df["Skor_DASS42_Kecemasan"] = anx_list
        df["Skor_DASS42_Stress"] = str_list
        df["Total_Skor_DASS42"] = tot_list
        df["Tingkat_Depresi"] = dep_sev
        df["Tingkat_Kecemasan"] = anx_sev
        df["Tingkat_Stress"] = str_sev
    else:
        for sub_name, col_name in DASS42_SUBSCALE_COLUMNS.items():
            if col_name in df.columns:
                df[col_name] = pd.to_numeric(df[col_name], errors="coerce").fillna(0)
                df[f"Tingkat_{sub_name}"] = df[col_name].apply(lambda s: get_dass42_severity(sub_name, s))
        if "Total_Skor_DASS42" in df.columns:
            df["Total_Skor_DASS42"] = pd.to_numeric(df["Total_Skor_DASS42"], errors="coerce").fillna(0)

    return df


# =====================================================================
# KONFIGURASI KUESIONER 3: MBTI (MYERS-BRIGGS TYPE INDICATOR)
# =====================================================================
MBTI_SECTIONS = [
    {
        "key": "AB",
        "title": "Bagian 1: Pernyataan A vs Pernyataan B",
        "left_label": "Pernyataan A",
        "right_label": "Pernyataan B",
        "left_code": "E",
        "right_code": "I",
        "dimension_title": "Extraversion (E) atau Introversion (I) - Sumber energi",
        "left_desc": "E: Cenderung mendapatkan energi dari interaksi dengan orang lain.",
        "right_desc": "I: Cenderung mendapatkan energi dari waktu sendiri dan refleksi pribadi.",
        "items": [
            {
                "id": "MBTI_AB1", "no": 1,
                "left_text": "Mengekspresikan semangat ; Memilih berkomunikasi pada sekelompok orang",
                "right_text": "Menyimpan semangat dalam hati; Mencari kesempatan untuk berkomunikasi secara perorangan"
            },
            {
                "id": "MBTI_AB2", "no": 2,
                "left_text": "Spontan, Easy Going, fleksibel; Membangun ide pada saat berbicara",
                "right_text": "Berhati-hati, penuh pertimbangan, kaku; Membangun ide dengan matang baru membicarakannya"
            },
            {
                "id": "MBTI_AB3", "no": 3,
                "left_text": "Bertemu orang dan aktivitas sosial membuat bersemangat",
                "right_text": "Pertemuan dengan orang lain dan aktivitas sosial melelahkan"
            },
            {
                "id": "MBTI_AB4", "no": 4,
                "left_text": "Berorientasi pada dunia eksternal (kegiatan, orang) ; Sosial dan ekspresif",
                "right_text": "Berorientasi pada dunia internal (memori, pemikiran, ide); Tertutup dan mandiri"
            },
            {
                "id": "MBTI_AB5", "no": 5,
                "left_text": "Berinisiatif tinggi hampir dalam berbagai hal meskipun tidak berhubungan dengan dirinya",
                "right_text": "Berinisiatif bila situasi memaksa atau berhubungan dengan kepentingan sendiri"
            },
        ]
    },
    {
        "key": "CD",
        "title": "Bagian 2: Pernyataan C vs Pernyataan D",
        "left_label": "Pernyataan C",
        "right_label": "Pernyataan D",
        "left_code": "S",
        "right_code": "N",
        "dimension_title": "Sensing (S) atau Intuition (N) - Cara menerima informasi",
        "left_desc": "S: Lebih memperhatikan fakta, pengalaman, dan hal konkret.",
        "right_desc": "N: Lebih memperhatikan kemungkinan, ide, dan gambaran besar.",
        "items": [
            {
                "id": "MBTI_CD1", "no": 1,
                "left_text": "Menggunakan keterampilan yang sudah dikuasai",
                "right_text": "Menyukai tantangan untuk menguasai keterampilan baru"
            },
            {
                "id": "MBTI_CD2", "no": 2,
                "left_text": "Menggunakan pengalaman sebagai pedoman",
                "right_text": "Menggunakan imajinasi dan perenungan sebagai pedoman"
            },
            {
                "id": "MBTI_CD3", "no": 3,
                "left_text": "Prosedural dan tradisional",
                "right_text": "Bebas dan dinamis"
            },
            {
                "id": "MBTI_CD4", "no": 4,
                "left_text": "Berbicara mengenai masalah yang dihadapi hari ini dan langkah-langkah praktis mengatasinya; Berfokus pada masa kini (apa yang bisa diperbaiki sekarang)",
                "right_text": "Berbicara mengenai visi masa depan dan konsep konsep mengenai visi tersebut; Berfokus pada masa depan (apa yang mungkin dicapai di masa depan)"
            },
            {
                "id": "MBTI_CD5", "no": 5,
                "left_text": "Memilih fakta lebih penting daripada ide inspiratif",
                "right_text": "Memilih ide inspiratif lebih penting daripada fakta"
            },
        ]
    },
    {
        "key": "EF",
        "title": "Bagian 3: Pernyataan E vs Pernyataan F",
        "left_label": "Pernyataan E",
        "right_label": "Pernyataan F",
        "left_code": "T",
        "right_code": "F",
        "dimension_title": "Thinking (T) vs Feeling (F) - Cara mengambil keputusan",
        "left_desc": "T: Mengutamakan logika, analisis, dan pertimbangan objektif.",
        "right_desc": "F: Mengutamakan nilai pribadi, perasaan, dan dampak keputusan terhadap orang lain.",
        "items": [
            {
                "id": "MBTI_EF1", "no": 1,
                "left_text": "Menganalisa; Mempertanyakan",
                "right_text": "Berempati ; Mengakomodasi"
            },
            {
                "id": "MBTI_EF2", "no": 2,
                "left_text": "Yang penting tujuan tercapai",
                "right_text": "Yang penting situasi harmonis terjaga"
            },
            {
                "id": "MBTI_EF3", "no": 3,
                "left_text": "Bersemangat saat mengkritik dan menemukan kesalahan",
                "right_text": "Bersemangat saat menolong orang keluar dari kesalahan dan meluruskan"
            },
            {
                "id": "MBTI_EF4", "no": 4,
                "left_text": "Sering dianggap keras kepala",
                "right_text": "Sering dianggap terlalu memihak"
            },
            {
                "id": "MBTI_EF5", "no": 5,
                "left_text": "Mengambil keputusan berdasar logika dan aturan main",
                "right_text": "Mengambil keputusan berdasar perasaan pribadi dan kondisi orang lain"
            },
        ]
    },
    {
        "key": "GH",
        "title": "Bagian 4: Pernyataan G vs Pernyataan H",
        "left_label": "Pernyataan G",
        "right_label": "Pernyataan H",
        "left_code": "J",
        "right_code": "P",
        "dimension_title": "Judging (J) vs Perceiving (P) - Cara mengatur kehidupan",
        "left_desc": "J: Menyukai keteraturan, perencanaan, dan keputusan yang terstruktur.",
        "right_desc": "P: Lebih fleksibel, spontan, dan terbuka terhadap perubahan.",
        "items": [
            {
                "id": "MBTI_GH1", "no": 1,
                "left_text": "Terencana dan memiliki deadline jelas",
                "right_text": "Spontan, Fleksibel, tidak diikat waktu"
            },
            {
                "id": "MBTI_GH2", "no": 2,
                "left_text": "Tidak menyukai hal-hal yang bersifat mendadak dan di luar perencanaan",
                "right_text": "Perubahan mendadak tidak jadi masalah"
            },
            {
                "id": "MBTI_GH3", "no": 3,
                "left_text": "Bertindak sesuai apa yang sudah direncanakan",
                "right_text": "Bertindak sesuai situasi dan kondisi yang terjadi saat itu"
            },
            {
                "id": "MBTI_GH4", "no": 4,
                "left_text": "Hidup harus sudah diatur dari awal",
                "right_text": "Hidup seharusnya mengalir sesuai kondisi"
            },
            {
                "id": "MBTI_GH5", "no": 5,
                "left_text": "Puas ketika mampu menjalankan semuanya sesuai rencana",
                "right_text": "Puas ketika mampu beradaptasi dengan momentum yang terjadi"
            },
        ]
    }
]

MBTI_DIMENSION_NOTES = [
    {
        "pair": ("E", "I"),
        "title": "Extraversion (E) atau Introversion (I) - Sumber energi",
        "E": "Cenderung mendapatkan energi dari interaksi dengan orang lain.",
        "I": "Cenderung mendapatkan energi dari waktu sendiri dan refleksi pribadi."
    },
    {
        "pair": ("S", "N"),
        "title": "Sensing (S) atau Intuition (N) - Cara menerima informasi",
        "S": "Lebih memperhatikan fakta, pengalaman, dan hal konkret.",
        "N": "Lebih memperhatikan kemungkinan, ide, dan gambaran besar."
    },
    {
        "pair": ("T", "F"),
        "title": "Thinking (T) vs Feeling (F) - Cara mengambil keputusan",
        "T": "Mengutamakan logika, analisis, dan pertimbangan objektif.",
        "F": "Mengutamakan nilai pribadi, perasaan, dan dampak keputusan terhadap orang lain."
    },
    {
        "pair": ("J", "P"),
        "title": "Judging (J) vs Perceiving (P) - Cara mengatur kehidupan",
        "J": "Menyukai keteraturan, perencanaan, dan keputusan yang terstruktur.",
        "P": "Lebih fleksibel, spontan, dan terbuka terhadap perubahan."
    }
]

def calculate_mbti_scores(answers_mbti):
    """
    Menghitung jumlah pilihan masing-masing kutub (E/I, S/N, T/F, J/P),
    menentukan tipe MBTI 4 huruf, dan menyusun ringkasan catatan (note) untuk tipe tersebut.
    answers_mbti: dict {item_id: 'E'/'I'/'S'/'N'/'T'/'F'/'J'/'P' atau teks pilihan}
    """
    counts = {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0}
    mbti_letters = []
    selected_notes = []

    for sec in MBTI_SECTIONS:
        l_code = sec["left_code"]
        r_code = sec["right_code"]
        for item in sec["items"]:
            ans = answers_mbti.get(item["id"]) if answers_mbti else None
            if ans == l_code or ans == item["left_text"]:
                counts[l_code] += 1
            elif ans == r_code or ans == item["right_text"]:
                counts[r_code] += 1

        winner = l_code if counts[l_code] >= counts[r_code] else r_code
        mbti_letters.append(winner)
        winner_desc = sec["left_desc"] if winner == l_code else sec["right_desc"]
        selected_notes.append(f"{sec['dimension_title']} -> {winner_desc}")

    mbti_type = "".join(mbti_letters)
    summary_note = " | ".join(selected_notes)
    return mbti_type, counts, summary_note
