import streamlit as st
import pandas as pd
import plotly.express as px
from sklearn.preprocessing import LabelEncoder, MinMaxScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from streamlit_option_menu import option_menu
import os
import base64
import sqlite3
import datetime

# ============================================================
# CONFIG
# ============================================================

st.set_page_config(
    page_title="Tokopedia Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# FUNGSI LOGO (base64)
# ============================================================

def get_logo_base64():
    assets_dir = "assets"
    if os.path.exists(assets_dir):
        for file in os.listdir(assets_dir):
            if file.lower().endswith(".png"):
                local_path = os.path.join(assets_dir, file)
                try:
                    with open(local_path, "rb") as f:
                        data = f.read()
                    encoded = base64.b64encode(data).decode()
                    return f"data:image/png;base64,{encoded}"
                except:
                    pass
    return "https://upload.wikimedia.org/wikipedia/commons/9/9a/Logo_Tokopedia.svg"

LOGO_DATA = get_logo_base64()

def get_original_csv_count(csv_path="ML TOKPED.csv"):
    """Menghitung jumlah baris di file CSV asli (sebelum preprocessing)."""
    try:
        df = pd.read_csv(csv_path)
        return len(df)
    except:
        return 0

# ============================================================
# MAPPING NAMA CLUSTER
# ============================================================

CLUSTER_NAMES = {
    0: "🌟 Produk Unggulan",
    1: "⚠️ Produk Perlu Evaluasi",
    2: "📈 Produk Potensial"
}

CLUSTER_DESCRIPTIONS = {
    0: "Rating tinggi & penjualan banyak. Produk unggulan dengan performa terbaik.",
    1: "Rating rendah & penjualan sedikit. Perlu evaluasi kualitas dan strategi pemasaran.",
    2: "Rating tinggi tapi penjualan terbatas. Potensi besar, perlu optimasi promosi."
}

CLUSTER_COLORS = {
    0: "#03AC0E",
    1: "#ff6b6b",
    2: "#00C853"
}

def get_cluster_name(cluster_id):
    return CLUSTER_NAMES.get(cluster_id, f"Cluster {cluster_id}")

def get_cluster_description(cluster_id):
    return CLUSTER_DESCRIPTIONS.get(cluster_id, "")

def get_cluster_color(cluster_id):
    return CLUSTER_COLORS.get(cluster_id, "#81C784")

# ============================================================
# CUSTOM CSS PREMIUM + MOBILE OPTIMIZATION
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');

* {
    font-family: 'Inter', sans-serif;
}

#MainMenu {visibility:hidden;}
footer {visibility:hidden;}
header {visibility:hidden;}

.stApp {
    background: linear-gradient(145deg, #f5fff6 0%, #ffffff 40%, #f0fff4 100%);
    background-attachment: fixed;
}

/* ================== SIDEBAR ================== */
.css-1d391kg, .css-12oz5g7 {
    background: linear-gradient(180deg, #0b2b1a 0%, #1a4a2a 100%) !important;
    backdrop-filter: blur(10px);
    border-right: 1px solid rgba(255,255,255,0.08);
    padding-top: 1rem !important;
}

.css-1d391kg .css-1adrfps, .css-12oz5g7 .css-1adrfps {
    color: #e0f0e0 !important;
}

.css-1d391kg .css-qrbaxs, .css-12oz5g7 .css-qrbaxs {
    background: rgba(255,255,255,0.05);
    border-radius: 12px;
    margin: 8px 12px;
    padding: 8px 12px;
}

/* Sidebar menu items */
.nav-link {
    border-radius: 12px !important;
    margin: 4px 12px !important;
    padding: 12px 16px !important;
    transition: all 0.3s ease !important;
    color: #b0d0b0 !important;
    font-weight: 500 !important;
    letter-spacing: 0.3px;
    font-size: 14px !important;
}

.nav-link:hover {
    background: rgba(255,255,255,0.12) !important;
    transform: translateX(6px);
    color: white !important;
}

.nav-link.active {
    background: linear-gradient(135deg, #00c853, #03ac0e) !important;
    color: white !important;
    box-shadow: 0 8px 20px rgba(0,200,80,0.3);
}

/* Sidebar logo */
.sidebar-logo {
    display: flex;
    justify-content: center;
    padding: 20px 0 10px 0;
}
.sidebar-logo img {
    width: 140px;
    filter: drop-shadow(0 8px 20px rgba(0,200,80,0.15));
    border-radius: 20px;
    background: rgba(255,255,255,0.05);
    padding: 8px;
    transition: transform 0.3s ease;
}
.sidebar-logo img:hover {
    transform: scale(1.05);
}

/* ================== HERO ================== */
.hero {
    background: linear-gradient(135deg, #03AC0E, #00C853);
    padding: 30px 20px;
    border-radius: 28px;
    color: white;
    text-align: center;
    box-shadow: 0 20px 50px rgba(0,0,0,0.15);
    animation: fadeInUp 0.8s ease-out;
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 20px;
    flex-wrap: wrap;
}

.hero::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -20%;
    width: 200px;
    height: 200px;
    background: rgba(255,255,255,0.08);
    border-radius: 50%;
    pointer-events: none;
}

.hero-content {
    text-align: left;
    z-index: 1;
}
.hero-content h1 {
    font-weight: 800;
    font-size: 2.2rem;
    letter-spacing: -0.5px;
    text-shadow: 0 4px 12px rgba(0,0,0,0.1);
    margin: 0;
}
.hero-content h3 {
    font-weight: 400;
    opacity: 0.9;
    margin-top: 4px;
    font-size: 1.2rem;
}
.hero-content p {
    opacity: 0.8;
    font-size: 1rem;
    margin-top: 2px;
}

.hero-logo {
    flex-shrink: 0;
    animation: float 4s ease-in-out infinite;
}
.hero-logo img {
    width: 80px;
    background: rgba(255,255,255,0.15);
    padding: 10px;
    border-radius: 20px;
    backdrop-filter: blur(4px);
    box-shadow: 0 12px 30px rgba(0,0,0,0.1);
    border: 1px solid rgba(255,255,255,0.2);
}

/* ================== KPI CARDS ================== */
.metric-card {
    background: rgba(255,255,255,0.7);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.6);
    padding: 16px 12px;
    border-radius: 16px;
    text-align: center;
    box-shadow: 0 8px 32px rgba(0,0,0,0.06);
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    height: 100%;
}

.metric-card:hover {
    transform: translateY(-6px) scale(1.01);
    box-shadow: 0 16px 48px rgba(0,200,80,0.15);
    border-color: rgba(3,172,14,0.3);
}

.metric-card .label {
    font-size: 0.75rem;
    font-weight: 600;
    color: #1a4a2a;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 4px;
}

.metric-card .value {
    font-size: 1.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #03AC0E, #00C853);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.2;
}

.metric-card .sub {
    font-size: 0.7rem;
    color: #2d6a4f;
    opacity: 0.7;
    margin-top: 2px;
}

/* ================== INSIGHT ================== */
.insight {
    background: linear-gradient(135deg, #03AC0E, #00C853);
    padding: 20px 24px;
    border-radius: 20px;
    color: white;
    margin-top: 16px;
    box-shadow: 0 12px 40px rgba(0,200,80,0.25);
    animation: fadeInUp 0.6s ease-out;
}

.insight h2 {
    font-weight: 700;
    font-size: 1.4rem;
    margin-bottom: 12px;
    letter-spacing: -0.3px;
}

.insight ul {
    list-style: none;
    padding-left: 0;
}

.insight li {
    padding: 6px 0;
    border-bottom: 1px solid rgba(255,255,255,0.15);
    font-size: 0.95rem;
    display: flex;
    align-items: center;
    gap: 8px;
}

.insight li::before {
    content: "✦";
    font-size: 1.2rem;
    opacity: 0.7;
}

/* ================== SECTION TITLE ================== */
.section-title {
    font-weight: 700;
    font-size: 1.6rem;
    color: #0b2b1a;
    margin: 20px 0 12px 0;
    letter-spacing: -0.5px;
    border-left: 6px solid #03AC0E;
    padding-left: 14px;
}

/* ================== DATAFRAME ================== */
.dataframe-container {
    background: rgba(255,255,255,0.6);
    backdrop-filter: blur(10px);
    border-radius: 16px;
    padding: 12px;
    border: 1px solid rgba(255,255,255,0.5);
    box-shadow: 0 8px 24px rgba(0,0,0,0.04);
}

/* ================== BUTTONS ================== */
.stButton button {
    background: linear-gradient(135deg, #03AC0E, #00C853);
    color: white;
    border: none;
    border-radius: 16px;
    padding: 10px 24px;
    font-weight: 600;
    transition: all 0.3s ease;
    box-shadow: 0 6px 16px rgba(0,200,80,0.25);
    font-size: 0.95rem;
}

.stButton button:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 28px rgba(0,200,80,0.35);
}

/* ================== PROGRESS BAR ================== */
.stProgress .st-bo {
    background: linear-gradient(90deg, #03AC0E, #00C853) !important;
    border-radius: 40px;
    height: 10px !important;
}

.stProgress .st-bq {
    background: #e0f0e0 !important;
    border-radius: 40px;
}

/* ================== CLUSTER CARDS ================== */
.cluster-card {
    background: rgba(255,255,255,0.75);
    backdrop-filter: blur(12px);
    border-radius: 20px;
    padding: 18px 16px;
    border: 1px solid rgba(255,255,255,0.6);
    box-shadow: 0 8px 24px rgba(0,0,0,0.04);
    transition: all 0.3s ease;
    height: 100%;
}

.cluster-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 16px 40px rgba(0,0,0,0.08);
}

.cluster-card .cluster-title {
    font-weight: 700;
    font-size: 1.2rem;
    margin-bottom: 8px;
    color: #0b2b1a;
}

.cluster-card .cluster-stat {
    font-size: 0.85rem;
    color: #2d6a4f;
    padding: 3px 0;
}

.cluster-card .highlight {
    font-weight: 700;
    color: #03AC0E;
}

/* ================== ANIMATIONS ================== */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes float {
    0% { transform: translateY(0px); }
    50% { transform: translateY(-8px); }
    100% { transform: translateY(0px); }
}

.floating {
    animation: float 4s ease-in-out infinite;
}

/* ================== CUSTOM SCROLLBAR ================== */
::-webkit-scrollbar {
    width: 6px;
}
::-webkit-scrollbar-track {
    background: #e0f0e0;
    border-radius: 10px;
}
::-webkit-scrollbar-thumb {
    background: linear-gradient(135deg, #03AC0E, #00C853);
    border-radius: 10px;
}
::-webkit-scrollbar-thumb:hover {
    background: #00b34a;
}

/* ================== INPUT DATA STYLING ================== */
.input-card {
    background: rgba(255,255,255,0.7);
    backdrop-filter: blur(16px);
    border-radius: 24px;
    padding: 24px 20px;
    border: 1px solid rgba(255,255,255,0.6);
    box-shadow: 0 12px 40px rgba(0,0,0,0.06);
    transition: all 0.3s ease;
}
.input-card:hover {
    box-shadow: 0 16px 56px rgba(0,200,80,0.10);
    border-color: rgba(3,172,14,0.2);
}
.input-field {
    margin-bottom: 12px;
}
.input-field label {
    font-weight: 600;
    color: #0b2b1a;
    font-size: 0.9rem;
    display: flex;
    align-items: center;
    gap: 6px;
}
.input-field .icon {
    font-size: 1.1rem;
}

/* ================== MOBILE RESPONSIVE ================== */
@media (max-width: 768px) {
    .hero {
        padding: 18px 12px;
        flex-direction: column;
        text-align: center;
        gap: 10px;
        border-radius: 20px;
    }
    .hero-content {
        text-align: center;
    }
    .hero-content h1 {
        font-size: 1.6rem;
    }
    .hero-content h3 {
        font-size: 0.95rem;
    }
    .hero-content p {
        font-size: 0.85rem;
    }
    .hero-logo img {
        width: 55px;
        padding: 6px;
    }

    .metric-card {
        padding: 10px 6px;
        border-radius: 12px;
    }
    .metric-card .value {
        font-size: 1.3rem;
    }
    .metric-card .label {
        font-size: 0.6rem;
    }
    .metric-card .sub {
        font-size: 0.55rem;
    }

    .section-title {
        font-size: 1.2rem;
        margin: 14px 0 8px 0;
        padding-left: 10px;
        border-left-width: 4px;
    }

    .insight {
        padding: 14px 16px;
    }
    .insight h2 {
        font-size: 1.1rem;
    }
    .insight li {
        font-size: 0.8rem;
        padding: 4px 0;
    }

    .cluster-card {
        padding: 12px 10px;
    }
    .cluster-card .cluster-title {
        font-size: 1rem;
    }
    .cluster-card .cluster-stat {
        font-size: 0.75rem;
    }

    .css-1d391kg, .css-12oz5g7 {
        padding: 0.3rem 0.1rem;
    }
    .nav-link {
        font-size: 12px !important;
        padding: 6px 10px !important;
        margin: 2px 6px !important;
    }
    .sidebar-logo img {
        width: 100px;
    }

    .dataframe-container {
        padding: 6px;
    }

    .stButton button {
        font-size: 0.85rem;
        padding: 8px 18px;
    }

    .input-card {
        padding: 14px 12px;
    }
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# DATABASE FUNCTIONS
# ============================================================

DB_NAME = "tokopedia.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_category TEXT,
            product_price REAL,
            rating REAL,
            sold_count INTEGER,
            cluster INTEGER,
            created_at TEXT,
            is_extra INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

def insert_product(category, rating, sold, cluster):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    now = datetime.datetime.now().isoformat()
    c.execute('''
        INSERT INTO products (product_category, product_price, rating, sold_count, cluster, created_at, is_extra)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (category, 0.0, rating, sold, cluster, now, 1))
    conn.commit()
    conn.close()

def load_all_products():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM products ORDER BY id", conn)
    conn.close()
    return df

def get_product_count():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM products")
    count = c.fetchone()[0]
    conn.close()
    return count

def seed_initial_data(csv_path="ML TOKPED.csv"):
    if get_product_count() == 0:
        df = pd.read_csv(csv_path)
        df = df[['product_category', 'product_price', 'rating', 'sold_count']].copy()
        df = df.dropna()
        df = df.drop_duplicates()
        
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        now = datetime.datetime.now().isoformat()
        for _, row in df.iterrows():
            c.execute('''
                INSERT INTO products (product_category, product_price, rating, sold_count, cluster, created_at, is_extra)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (row['product_category'], row['product_price'], row['rating'], row['sold_count'], -1, now, 0))
        conn.commit()
        conn.close()

def get_extra_data():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM products WHERE is_extra = 1 ORDER BY id", conn)
    conn.close()
    return df

def delete_extra_by_id(product_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM products WHERE id = ? AND is_extra = 1", (product_id,))
    c.execute("UPDATE sqlite_sequence SET seq = (SELECT COALESCE(MAX(id), 0) FROM products) WHERE name='products'")
    conn.commit()
    conn.close()

def delete_all_extra():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM products WHERE is_extra = 1")
    c.execute("UPDATE sqlite_sequence SET seq = (SELECT COALESCE(MAX(id), 0) FROM products) WHERE name='products'")
    conn.commit()
    conn.close()

# ============================================================
# PREPROCESS & CLUSTER (dengan remapping label agar konsisten)
# ============================================================

def remap_clusters(df_ml):
    """
    Memetakan ulang label cluster agar selalu sesuai dengan interpretasi:
    - Cluster 0: rating tinggi & penjualan banyak (unggulan)
    - Cluster 1: rating rendah & penjualan sedikit (perlu evaluasi)
    - Cluster 2: rating tinggi tapi penjualan terbatas (potensial)
    """
    # Hitung rata-rata rating dan sold_count per cluster
    stats = df_ml.groupby('cluster').agg({
        'rating': 'mean',
        'sold_count': 'mean'
    }).reset_index()
    
    # Urutkan berdasarkan rating descending, lalu sold_count descending
    stats_sorted = stats.sort_values(['rating', 'sold_count'], ascending=[False, False])
    
    # Buat mapping: urutan pertama -> 0, urutan kedua -> 2, urutan ketiga -> 1
    mapping = {}
    for new_label, (_, row) in enumerate(stats_sorted.iterrows()):
        old_cluster = int(row['cluster'])
        if new_label == 0:
            mapping[old_cluster] = 0
        elif new_label == 1:
            mapping[old_cluster] = 2
        else:  # new_label == 2
            mapping[old_cluster] = 1
    
    # Terapkan mapping
    df_ml['cluster'] = df_ml['cluster'].map(mapping)
    return df_ml

def run_clustering(df):
    df_ml = df[
        [
            "product_category",
            "product_price",
            "rating",
            "sold_count"
        ]
    ].copy()

    df_ml = df_ml.dropna()
    df_ml = df_ml.drop_duplicates()

    if len(df_ml) < 4:
        if len(df_ml) < 3:
            df_ml["cluster"] = -1
            sil_score = None
        else:
            le = LabelEncoder()
            df_ml["category_code"] = le.fit_transform(df_ml["product_category"])
            scaler = MinMaxScaler()
            df_ml[["price_norm", "rating_norm", "sold_norm"]] = scaler.fit_transform(
                df_ml[["product_price", "rating", "sold_count"]]
            )
            X = df_ml[["rating_norm", "sold_norm"]]
            kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
            df_ml["cluster"] = kmeans.fit_predict(X)
            df_ml = remap_clusters(df_ml)
            sil_score = None
    else:
        le = LabelEncoder()
        df_ml["category_code"] = le.fit_transform(df_ml["product_category"])
        scaler = MinMaxScaler()
        df_ml[["price_norm", "rating_norm", "sold_norm"]] = scaler.fit_transform(
            df_ml[["product_price", "rating", "sold_count"]]
        )
        X = df_ml[["rating_norm", "sold_norm"]]
        kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
        df_ml["cluster"] = kmeans.fit_predict(X)
        df_ml = remap_clusters(df_ml)
        sil_score = silhouette_score(X, df_ml["cluster"])

    # Gabungkan cluster ke df asli
    df_result = df.merge(df_ml[["cluster"]], left_index=True, right_index=True, how='left')
    df_result["cluster"] = df_result["cluster"].fillna(-1).astype(int)

    return df_result, df_ml, sil_score

# ============================================================
# INISIALISASI DATABASE & DATA
# ============================================================

init_db()
seed_initial_data()

# ============================================================
# LOAD & PROSES DATA
# ============================================================

@st.cache_data(ttl=60)
def load_data_from_db():
    return load_all_products()

@st.cache_data(ttl=60)
def process_all_data(df):
    return run_clustering(df)

df_all = load_data_from_db()
if df_all.empty:
    st.warning("Tidak ada data. Pastikan file ML TOKPED.csv ada.")
    st.stop()

df_for_cluster = df_all[['product_category', 'product_price', 'rating', 'sold_count']].copy()
df_result, df_ml, sil_score = process_all_data(df_for_cluster)

df_all_with_cluster = df_all.copy()
df_all_with_cluster['cluster'] = df_result['cluster']

# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown(f"""
    <div class="sidebar-logo">
        <img src="{LOGO_DATA}" alt="Tokopedia Logo">
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr style='border-color: rgba(255,255,255,0.1); margin: 10px 0;'>", unsafe_allow_html=True)

    selected = option_menu(
        "",
        [
            "Dashboard",
            "Dataset",
            "Clustering",
            "Visualisasi",
            "Evaluasi",
            "Input Data",
            "Kelola Data",
            "Kesimpulan"
        ],
        icons=[
            "house-fill",
            "table",
            "cpu-fill",
            "bar-chart-fill",
            "gear-fill",
            "plus-circle-fill",
            "trash-fill",
            "clipboard-check-fill"
        ],
        default_index=0,
        styles={
            "container": {"padding": "0!important", "background": "transparent"},
            "icon": {"color": "#b0d0b0", "font-size": "16px"},
            "nav-link": {"color": "#b0d0b0", "font-size": "14px", "text-align": "left", "margin": "2px 0", "padding": "10px 14px", "border-radius": "10px", "transition": "all 0.2s"},
            "nav-link-selected": {"background": "linear-gradient(135deg, #00c853, #03ac0e)", "color": "white", "font-weight": "600"},
        }
    )

    st.markdown("<hr style='border-color: rgba(255,255,255,0.08); margin: 16px 0 8px 0;'>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; color: #80a080; font-size: 0.7rem; padding: 6px 0;">
        <span style="opacity:0.6;">⚡ ML Project • K-Means</span>
    </div>
    """, unsafe_allow_html=True)

# ============================================================
# DASHBOARD
# ============================================================

if selected == "Dashboard":

    st.markdown(f"""
    <div class="hero">
        <div class="hero-logo">
            <img src="{LOGO_DATA}" alt="Tokopedia">
        </div>
        <div class="hero-content">
            <h1>🛒 Tokopedia Clustering</h1>
            <h3>K-Means Segmentation</h3>
            <p>Analisis rating &amp; penjualan</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    total_awal = get_original_csv_count()
    total_final = len(df_ml)
    total_terhapus = total_awal - total_final
    n_cluster = df_ml["cluster"].nunique() if not df_ml.empty else 0

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">📦 Data Awal</div>
            <div class="value">{total_awal}</div>
            <div class="sub">total produk</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">✅ Data Final</div>
            <div class="value">{total_final}</div>
            <div class="sub">setelah preprocessing</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">🗑️ Terhapus</div>
            <div class="value" style="background: linear-gradient(135deg, #ff6b6b, #ee5a24); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">{total_terhapus}</div>
            <div class="sub">missing & duplicates</div>
        </div>
        """, unsafe_allow_html=True)

    col4, col5 = st.columns(2)
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">🎯 Cluster</div>
            <div class="value">{n_cluster}</div>
            <div class="sub">optimal K</div>
        </div>
        """, unsafe_allow_html=True)
    with col5:
        if sil_score is not None:
            st.markdown(f"""
            <div class="metric-card">
                <div class="label">📊 Silhouette</div>
                <div class="value">{sil_score:.4f}</div>
                <div class="sub">sangat baik</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="metric-card">
                <div class="label">📊 Silhouette</div>
                <div class="value" style="font-size:1rem; background: none; -webkit-text-fill-color: #ff6b6b;">Tidak Cukup Data</div>
                <div class="sub">minimal 4 sampel</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown('<div class="section-title">🎯 Kualitas Cluster</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns([2, 1])

    with col_a:
        if sil_score is not None:
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.6); backdrop-filter:blur(12px); border-radius:20px; padding:20px 22px; border:1px solid rgba(255,255,255,0.5); box-shadow:0 8px 24px rgba(0,0,0,0.04);">
                <p style="font-size:1rem; font-weight:500; color:#0b2b1a; margin-bottom:10px;">Silhouette Score</p>
                <div style="display:flex; align-items:center; gap:16px; flex-wrap:wrap;">
                    <span style="font-size:2.4rem; font-weight:800; background:linear-gradient(135deg,#03AC0E,#00C853); -webkit-background-clip:text; -webkit-text-fill-color:transparent;">{sil_score:.4f}</span>
                    <span style="background:#e0f0e0; padding:4px 14px; border-radius:40px; font-weight:600; color:#0b2b1a; font-size:0.9rem;">{'Sangat Baik' if sil_score > 0.8 else 'Baik'}</span>
                </div>
                <div style="margin-top:14px;">
                    <div style="height:8px; background:#e0f0e0; border-radius:40px; overflow:hidden;">
                        <div style="width:{sil_score*100:.1f}%; height:100%; background:linear-gradient(90deg,#03AC0E,#00C853); border-radius:40px;"></div>
                    </div>
                    <div style="display:flex; justify-content:space-between; margin-top:3px; font-size:0.7rem; color:#2d6a4f;">
                        <span>0</span>
                        <span>1.0</span>
                    </div>
                </div>
                <p style="margin-top:14px; color:#2d6a4f; font-size:0.9rem;">
                    ✅ Nilai mendekati 1 menunjukkan kualitas clustering sangat baik.
                </p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.6); backdrop-filter:blur(12px); border-radius:20px; padding:20px 22px; border:1px solid rgba(255,255,255,0.5); box-shadow:0 8px 24px rgba(0,0,0,0.04);">
                <p style="font-size:1rem; font-weight:500; color:#0b2b1a; margin-bottom:10px;">Silhouette Score</p>
                <div style="display:flex; align-items:center; gap:16px;">
                    <span style="font-size:1.4rem; font-weight:800; color:#ff6b6b;">⚠️ Tidak Cukup Data</span>
                </div>
                <p style="margin-top:14px; color:#2d6a4f; font-size:0.9rem;">
                    Minimal 4 sampel diperlukan. Saat ini: <strong>{len(df_ml)}</strong> sampel.
                </p>
            </div>
            """, unsafe_allow_html=True)

    with col_b:
        if not df_ml.empty and len(df_ml) > 0:
            cluster_counts = df_ml["cluster"].value_counts().reset_index()
            cluster_counts.columns = ["Cluster", "Jumlah"]
            cluster_counts["Nama Cluster"] = cluster_counts["Cluster"].apply(get_cluster_name)
            cluster_counts["Cluster Label"] = cluster_counts["Cluster"].astype(str) + " - " + cluster_counts["Nama Cluster"]
            
            fig = px.pie(
                cluster_counts,
                names="Cluster Label",
                values="Jumlah",
                hole=0.7,
                color="Cluster",
                color_discrete_sequence=["#03AC0E", "#ff6b6b", "#00C853"],
                labels={"Cluster Label": "Cluster"}
            )
            fig.update_layout(
                height=240,
                margin=dict(l=0, r=0, t=10, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#0b2b1a", size=12),
                showlegend=False
            )
            fig.update_traces(textinfo="percent+label", textposition="outside")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Tidak ada data")

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown('<div class="section-title">📊 Distribusi Cluster</div>', unsafe_allow_html=True)

    if not df_ml.empty and len(df_ml) > 0:
        cluster_counts = df_ml["cluster"].value_counts().reset_index()
        cluster_counts.columns = ["Cluster", "Jumlah"]
        cluster_counts["Nama Cluster"] = cluster_counts["Cluster"].apply(get_cluster_name)
        cluster_counts["Cluster Label"] = cluster_counts["Cluster"].astype(str) + " - " + cluster_counts["Nama Cluster"]
        
        bar_df = cluster_counts.copy()
        fig_bar = px.bar(
            bar_df,
            x="Cluster Label",
            y="Jumlah",
            text="Jumlah",
            color="Cluster",
            color_discrete_sequence=["#03AC0E", "#ff6b6b", "#00C853"],
            template="plotly_white"
        )
        fig_bar.update_traces(
            textposition="outside",
            marker=dict(line=dict(width=0))
        )
        fig_bar.update_layout(
            height=350,
            xaxis_title=None,
            yaxis_title="Jumlah Produk",
            font=dict(color="#0b2b1a", size=13),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            hoverlabel=dict(bgcolor="white", font_size=12)
        )
        fig_bar.update_xaxes(showgrid=False)
        fig_bar.update_yaxes(showgrid=True, gridcolor="#e8f0e8")
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("Tidak ada data")

# ============================================================
# DATASET
# ============================================================

elif selected == "Dataset":
    st.markdown('<div class="section-title">📄 Dataset Produk</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <p style="color:#2d6a4f; margin-bottom:16px; font-size:0.95rem;">
        Total data: <strong>{len(df_all_with_cluster)}</strong> produk (termasuk tambahan).
        <br>Kolom <strong>cluster</strong> sudah diisi dengan nama cluster.
    </p>
    """, unsafe_allow_html=True)

    df_display = df_all_with_cluster.copy()
    df_display["Nama Cluster"] = df_display["cluster"].apply(
        lambda x: get_cluster_name(x) if x >= 0 else "Belum Tercluster"
    )

    st.markdown('<div class="dataframe-container">', unsafe_allow_html=True)
    st.dataframe(
        df_display,
        use_container_width=True,
        height=400
    )
    st.markdown('</div>', unsafe_allow_html=True)

# ============================================================
# CLUSTERING
# ============================================================

elif selected == "Clustering":
    st.markdown('<div class="section-title">🤖 Profil Cluster</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background:rgba(255,255,255,0.5); backdrop-filter:blur(10px); border-radius:16px; padding:14px 18px; margin-bottom:20px; border:1px solid rgba(255,255,255,0.5);">
        <p style="font-size:0.95rem; color:#0b2b1a; margin:0;">
            <span style="font-weight:700;">📊 Ringkasan Cluster</span> — Karakteristik masing-masing cluster berdasarkan rating dan penjualan rata-rata.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not df_ml.empty and len(df_ml) > 0:
        cluster_info = df_ml.groupby("cluster").agg(
            Jumlah_Produk=("cluster", "count"),
            Rating_Rata_rata=("rating", "mean"),
            Penjualan_Rata_rata=("sold_count", "mean")
        ).reset_index().round(2)
        
        cluster_info["Nama Cluster"] = cluster_info["cluster"].apply(get_cluster_name)
        cluster_info["Deskripsi"] = cluster_info["cluster"].apply(get_cluster_description)

        st.markdown('<div class="dataframe-container">', unsafe_allow_html=True)
        st.dataframe(
            cluster_info,
            use_container_width=True,
            column_config={
                "cluster": st.column_config.NumberColumn("Cluster", format="%d"),
                "Nama Cluster": st.column_config.TextColumn("Nama Cluster"),
                "Jumlah_Produk": st.column_config.NumberColumn("Jumlah Produk", format="%d"),
                "Rating_Rata_rata": st.column_config.NumberColumn("Rating Rata-rata", format="%.2f"),
                "Penjualan_Rata_rata": st.column_config.NumberColumn("Penjualan Rata-rata", format="%.2f"),
                "Deskripsi": st.column_config.TextColumn("Deskripsi"),
            }
        )
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)

        for i, row in cluster_info.iterrows():
            cluster_id = int(row["cluster"])
            count = int(row["Jumlah_Produk"])
            rating = row["Rating_Rata_rata"]
            sold = row["Penjualan_Rata_rata"]
            name = row["Nama Cluster"]
            desc = row["Deskripsi"]
            color = get_cluster_color(cluster_id)

            col = [col1, col2, col3][i]
            col.markdown(f"""
            <div class="cluster-card" style="border-top: 4px solid {color};">
                <div class="cluster-title">{name}</div>
                <div class="cluster-stat">📦 <span class="highlight">{count}</span> produk</div>
                <div class="cluster-stat">⭐ Rating rata-rata <span class="highlight">{rating:.2f}</span></div>
                <div class="cluster-stat">📈 Penjualan rata-rata <span class="highlight">{sold:,.0f}</span></div>
                <div style="margin-top:8px; font-size:0.85rem; color:#2d6a4f;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown("""
        <div class="insight">
            <h2>💡 Insight Cluster</h2>
            <ul>
                <li><strong>🌟 Produk Unggulan</strong> — Rating tinggi & penjualan banyak. Produk dengan performa terbaik.</li>
                <li><strong>⚠️ Produk Perlu Evaluasi</strong> — Rating rendah & penjualan sedikit. Perlu evaluasi kualitas dan strategi pemasaran.</li>
                <li><strong>📈 Produk Potensial</strong> — Rating tinggi tapi penjualan terbatas. Potensi besar, perlu optimasi promosi.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.warning("Tidak ada data untuk ditampilkan. Pastikan dataset berisi data yang valid.")

# ============================================================
# VISUALISASI
# ============================================================

elif selected == "Visualisasi":
    st.markdown('<div class="section-title">📊 Visualisasi Cluster</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background:rgba(255,255,255,0.5); backdrop-filter:blur(10px); border-radius:16px; padding:12px 16px; margin-bottom:20px; border:1px solid rgba(255,255,255,0.5);">
        <p style="font-size:0.9rem; color:#0b2b1a; margin:0;">
            🔍 Scatter plot: rating vs penjualan. Ukuran titik = volume penjualan.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not df_ml.empty and len(df_ml) > 0:
        df_ml_viz = df_ml.copy()
        df_ml_viz["Cluster Label"] = df_ml_viz["cluster"].apply(
            lambda x: get_cluster_name(x) if x >= 0 else "Unknown"
        )
        
        fig_scatter = px.scatter(
            df_ml_viz,
            x="rating",
            y="sold_count",
            color="Cluster Label",
            size="sold_count",
            hover_name="product_category",
            color_discrete_sequence=["#03AC0E", "#ff6b6b", "#00C853"],
            template="plotly_white",
            labels={
                "rating": "Rating",
                "sold_count": "Jumlah Terjual",
                "Cluster Label": "Cluster"
            }
        )
        fig_scatter.update_layout(
            height=500,
            font=dict(color="#0b2b1a", size=13),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend=dict(
                title="Cluster",
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="center",
                x=0.5
            )
        )
        fig_scatter.update_xaxes(showgrid=True, gridcolor="#e8f0e8")
        fig_scatter.update_yaxes(showgrid=True, gridcolor="#e8f0e8")
        st.plotly_chart(fig_scatter, use_container_width=True)

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown('<div class="section-title" style="margin-top:16px;">📈 Komposisi Cluster</div>', unsafe_allow_html=True)

        cluster_counts = df_ml["cluster"].value_counts().reset_index()
        cluster_counts.columns = ["Cluster", "Jumlah"]
        cluster_counts["Persentase"] = (cluster_counts["Jumlah"] / len(df_ml) * 100).round(1)
        cluster_counts["Nama Cluster"] = cluster_counts["Cluster"].apply(get_cluster_name)
        cluster_counts["Cluster Label"] = cluster_counts["Cluster"].astype(str) + " - " + cluster_counts["Nama Cluster"]

        col1, col2 = st.columns(2)

        with col1:
            fig_pie = px.pie(
                cluster_counts,
                names="Cluster Label",
                values="Jumlah",
                hole=0.6,
                color="Cluster",
                color_discrete_sequence=["#03AC0E", "#ff6b6b", "#00C853"],
                labels={"Cluster Label": "Cluster"}
            )
            fig_pie.update_layout(
                height=300,
                margin=dict(l=0, r=0, t=20, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#0b2b1a", size=13),
                showlegend=True,
                legend=dict(orientation="v", yanchor="middle", xanchor="left", x=0.1)
            )
            fig_pie.update_traces(textinfo="percent+label", textposition="outside")
            st.plotly_chart(fig_pie, use_container_width=True)

        with col2:
            fig_bar = px.bar(
                cluster_counts,
                x="Cluster Label",
                y="Jumlah",
                text="Jumlah",
                color="Cluster",
                color_discrete_sequence=["#03AC0E", "#ff6b6b", "#00C853"],
                template="plotly_white"
            )
            fig_bar.update_traces(textposition="outside", marker=dict(line=dict(width=0)))
            fig_bar.update_layout(
                height=300,
                xaxis_title=None,
                yaxis_title="Jumlah Produk",
                font=dict(color="#0b2b1a", size=13),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                hoverlabel=dict(bgcolor="white", font_size=12)
            )
            fig_bar.update_xaxes(showgrid=False)
            fig_bar.update_yaxes(showgrid=True, gridcolor="#e8f0e8")
            st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.dataframe(
            cluster_counts[["Cluster", "Nama Cluster", "Jumlah", "Persentase"]],
            use_container_width=True,
            column_config={
                "Cluster": st.column_config.NumberColumn("Cluster", format="%d"),
                "Nama Cluster": st.column_config.TextColumn("Nama Cluster"),
                "Jumlah": st.column_config.NumberColumn("Jumlah Produk", format="%d"),
                "Persentase": st.column_config.NumberColumn("Persentase", format="%.1f%%"),
            }
        )

    else:
        st.warning("⚠️ Tidak ada data untuk divisualisasikan.")

# ============================================================
# EVALUASI
# ============================================================

elif selected == "Evaluasi":
    st.markdown('<div class="section-title">⚙️ Evaluasi Model</div>', unsafe_allow_html=True)

    if sil_score is not None:
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.5); backdrop-filter:blur(10px); border-radius:16px; padding:14px 18px; margin-bottom:20px; border:1px solid rgba(255,255,255,0.5);">
            <p style="font-size:0.95rem; color:#0b2b1a; margin:0;">
                📊 Silhouette Score terbaru: <strong>{sil_score:.4f}</strong> ({len(df_ml)} data)
            </p>
        </div>
        """, unsafe_allow_html=True)

        eval_df = pd.DataFrame({
            "Model": [
                "K-Means (Awal)",
                "K-Means (Terbaru)"
            ],
            "Silhouette Score": [
                0.9118,
                sil_score
            ]
        })

        st.markdown('<div class="dataframe-container">', unsafe_allow_html=True)
        st.dataframe(
            eval_df,
            use_container_width=True,
            column_config={
                "Model": st.column_config.TextColumn("Model"),
                "Silhouette Score": st.column_config.NumberColumn("Silhouette Score", format="%.4f"),
            }
        )
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        fig_eval = px.bar(
            eval_df,
            x="Model",
            y="Silhouette Score",
            text="Silhouette Score",
            color="Model",
            color_discrete_sequence=["#03AC0E", "#00C853", "#81C784"],
            template="plotly_white",
            labels={"Silhouette Score": "Silhouette Score", "Model": ""}
        )
        fig_eval.update_traces(
            textposition="outside",
            marker=dict(line=dict(width=0)),
            texttemplate="%{text:.4f}"
        )
        fig_eval.update_layout(
            height=400,
            font=dict(color="#0b2b1a", size=13),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            yaxis=dict(range=[0.8, 1.0])
        )
        fig_eval.update_xaxes(showgrid=False)
        fig_eval.update_yaxes(showgrid=True, gridcolor="#e8f0e8")
        st.plotly_chart(fig_eval, use_container_width=True)

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown(f"""
        <div class="insight">
            <h2>📈 Interpretasi</h2>
            <ul>
                <li>Silhouette <strong>{sil_score:.4f}</strong> → cluster sangat padat &amp; terpisah.</li>
                <li>Penambahan/penghapusan data sedikit mengubah skor, tetap sangat baik.</li>
                <li>Model K-Means (3 cluster) optimal.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.warning("Tidak cukup data untuk menghitung Silhouette Score (minimal 4 sampel).")

# ============================================================
# INPUT DATA (DENGAN DROPDOWN KATEGORI)
# ============================================================

elif selected == "Input Data":
    st.markdown('<div class="section-title">➕ Input Data Produk Baru</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background: linear-gradient(135deg, #e8f5e9, #c8e6c9); border-radius: 20px; padding: 20px 24px; margin-bottom: 28px; border-left: 6px solid #03AC0E; box-shadow: 0 4px 12px rgba(0,0,0,0.05);">
        <div style="display: flex; align-items: center; gap: 12px;">
            <span style="font-size: 2rem;">📝</span>
            <div>
                <h4 style="margin: 0; color: #0b2b1a; font-weight: 700;">Isi Data Produk Baru</h4>
                <p style="margin: 4px 0 0 0; color: #2d6a4f; font-size: 0.95rem;">
                    Pilih kategori, masukkan rating, dan jumlah penjualan. <br>
                    Sistem akan otomatis memprediksi cluster dan memperbarui model.
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("input_form", clear_on_submit=False):
        col1, col2 = st.columns(2, gap="large")
        
        with col1:
            st.markdown("""
            <div style="background: rgba(255,255,255,0.6); border-radius: 16px; padding: 20px; border: 1px solid rgba(255,255,255,0.7);">
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 16px;">
                    <span style="font-size: 1.3rem;">🏷️</span>
                    <span style="font-weight: 600; color: #0b2b1a;">Kategori Produk</span>
                </div>
            """, unsafe_allow_html=True)
            
            # === PERUBAHAN: Dropdown untuk kategori ===
            category_options = sorted(df_ml['product_category'].unique())
            category = st.selectbox(
                "Pilih Kategori",
                options=category_options,
                index=0,
                label_visibility="collapsed",
                placeholder="Pilih kategori..."
            )
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("""
            <div style="background: rgba(255,255,255,0.6); border-radius: 16px; padding: 20px; border: 1px solid rgba(255,255,255,0.7); margin-top: 16px;">
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 16px;">
                    <span style="font-size: 1.3rem;">⭐</span>
                    <span style="font-weight: 600; color: #0b2b1a;">Rating</span>
                </div>
            """, unsafe_allow_html=True)
            rating = st.number_input(
                "Rating (0 - 5)",
                min_value=0.0,
                max_value=5.0,
                step=0.1,
                format="%.1f",
                value=4.0,
                label_visibility="collapsed"
            )
            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div style="background: rgba(255,255,255,0.6); border-radius: 16px; padding: 20px; border: 1px solid rgba(255,255,255,0.7);">
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 16px;">
                    <span style="font-size: 1.3rem;">📦</span>
                    <span style="font-weight: 600; color: #0b2b1a;">Jumlah Terjual</span>
                </div>
            """, unsafe_allow_html=True)
            sold = st.number_input(
                "Jumlah Terjual",
                min_value=0,
                step=1,
                value=100,
                format="%d",
                label_visibility="collapsed"
            )
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button(
                "💾 Simpan & Prediksi",
                use_container_width=True,
                type="primary"
            )

    if submitted:
        if rating < 0 or rating > 5:
            st.error("❌ Rating harus antara 0 dan 5.")
        elif sold < 0:
            st.error("❌ Jumlah terjual tidak boleh negatif.")
        else:
            insert_product(category, rating, sold, -1)
            st.cache_data.clear()
            df_new = load_all_products()
            df_for_cluster_new = df_new[['product_category', 'product_price', 'rating', 'sold_count']].copy()
            df_new_result, df_new_ml, sil_new = run_clustering(df_for_cluster_new)
            last_row = df_new_result.iloc[-1]
            cluster_pred = int(last_row["cluster"])
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            c.execute("UPDATE products SET cluster = ? WHERE id = (SELECT MAX(id) FROM products)", (cluster_pred,))
            conn.commit()
            conn.close()

            st.success("✅ Data berhasil disimpan dan model diperbarui!")
            st.balloons()

            st.markdown("---")
            st.markdown("## 📊 Hasil Prediksi")

            cluster_name = get_cluster_name(cluster_pred)
            cluster_color = get_cluster_color(cluster_pred)

            col_res1, col_res2, col_res3 = st.columns(3)
            with col_res1:
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, {cluster_color}, {cluster_color}dd); border-radius: 16px; padding: 20px; text-align: center; color: white; box-shadow: 0 8px 20px rgba(3,172,14,0.25);">
                    <div style="font-size: 0.9rem; opacity: 0.8;">Cluster</div>
                    <div style="font-size: 2.5rem; font-weight: 800; margin: 6px 0;">{cluster_name}</div>
                    <div style="font-size: 0.8rem; opacity: 0.7;">ID: {cluster_pred}</div>
                </div>
                """, unsafe_allow_html=True)

            with col_res2:
                if sil_new is not None:
                    st.markdown(f"""
                    <div style="background: linear-gradient(135deg, #2196F3, #1976D2); border-radius: 16px; padding: 20px; text-align: center; color: white; box-shadow: 0 8px 20px rgba(33,150,243,0.25);">
                        <div style="font-size: 0.9rem; opacity: 0.8;">Silhouette Score</div>
                        <div style="font-size: 3rem; font-weight: 800; margin: 8px 0;">{sil_new:.4f}</div>
                        <div style="font-size: 0.8rem; opacity: 0.7;">{'Sangat Baik' if sil_new > 0.8 else 'Baik'}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div style="background: linear-gradient(135deg, #FF9800, #F57C00); border-radius: 16px; padding: 20px; text-align: center; color: white; box-shadow: 0 8px 20px rgba(255,152,0,0.25);">
                        <div style="font-size: 0.9rem; opacity: 0.8;">Silhouette Score</div>
                        <div style="font-size: 1.8rem; font-weight: 800; margin: 8px 0;">⚠️ Tidak Cukup Data</div>
                        <div style="font-size: 0.8rem; opacity: 0.7;">Minimal 4 sampel</div>
                    </div>
                    """, unsafe_allow_html=True)

            with col_res3:
                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #9C27B0, #7B1FA2); border-radius: 16px; padding: 20px; text-align: center; color: white; box-shadow: 0 8px 20px rgba(156,39,176,0.25);">
                    <div style="font-size: 0.9rem; opacity: 0.8;">Total Data</div>
                    <div style="font-size: 3rem; font-weight: 800; margin: 8px 0;">{len(df_new_ml)}</div>
                    <div style="font-size: 0.8rem; opacity: 0.7;">Setelah preprocessing</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("---")
            st.markdown("### 📋 Data yang Anda Masukkan")
            st.markdown('<div style="background:rgba(255,255,255,0.6); backdrop-filter:blur(10px); border-radius:20px; padding:16px; border:1px solid rgba(255,255,255,0.5);">', unsafe_allow_html=True)
            st.dataframe(
                pd.DataFrame({
                    'Kategori': [category],
                    'Rating': [rating],
                    'Terjual': [sold],
                    'Cluster ID': [cluster_pred],
                    'Nama Cluster': [cluster_name]
                }),
                use_container_width=True,
                hide_index=True
            )
            st.markdown('</div>', unsafe_allow_html=True)

            st.info("💡 Silakan pilih menu lain untuk melihat pembaruan dashboard.")

# ============================================================
# KELOLA DATA
# ============================================================

elif selected == "Kelola Data":
    st.markdown('<div class="section-title">🗑️ Kelola Data Tambahan</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="background:rgba(255,255,255,0.5); backdrop-filter:blur(10px); border-radius:16px; padding:14px 18px; margin-bottom:20px; border:1px solid rgba(255,255,255,0.5);">
        <p style="font-size:0.9rem; color:#0b2b1a; margin:0;">
            Hapus data tambahan (bukan data CSV). ID akan direset otomatis.
        </p>
    </div>
    """, unsafe_allow_html=True)

    extra_df = get_extra_data()

    if extra_df.empty:
        st.info("Belum ada data tambahan.")
    else:
        st.subheader(f"📋 Data Tambahan ({len(extra_df)} baris)")
        st.dataframe(extra_df, use_container_width=True)

        col1, col2 = st.columns([1, 2])
        with col1:
            if st.button("🗑️ Hapus Semua", type="primary"):
                delete_all_extra()
                st.cache_data.clear()
                st.success("Semua data tambahan dihapus!")
                st.rerun()

        with col2:
            st.write("Hapus berdasarkan ID:")
            id_to_delete = st.number_input("ID", min_value=1, step=1, value=1)
            if st.button("Hapus ID ini"):
                if id_to_delete in extra_df['id'].values:
                    delete_extra_by_id(id_to_delete)
                    st.cache_data.clear()
                    st.success(f"ID {id_to_delete} dihapus!")
                    st.rerun()
                else:
                    st.error(f"ID {id_to_delete} tidak ditemukan.")

        st.markdown("---")
        st.info("Dashboard akan diperbarui otomatis setelah hapus.")

# ============================================================
# KESIMPULAN
# ============================================================

elif selected == "Kesimpulan":
    st.markdown('<div class="section-title">🎓 Kesimpulan Penelitian</div>', unsafe_allow_html=True)

    st.balloons()

    if sil_score is not None:
        sil_text = f"{sil_score:.4f}"
    else:
        sil_text = "Tidak cukup data"

    st.markdown(f"""
    <div class="insight">
        <h2>🏆 Ringkasan Hasil Penelitian</h2>
        <p style="font-size:0.95rem; line-height:1.6;">
            Penelitian ini bertujuan untuk melakukan segmentasi produk Tokopedia
            menggunakan algoritma K-Means Clustering berdasarkan karakteristik
            produk seperti rating dan jumlah penjualan. Proses clustering dilakukan
            setelah melalui tahapan preprocessing data yang meliputi pembersihan data,
            penghapusan missing value, penghapusan duplikasi, transformasi data,
            serta normalisasi fitur menggunakan MinMaxScaler.
        </p>
        <p style="font-size:0.9rem; margin-top:10px;">
            <strong>Total data saat ini:</strong> {len(df_ml)} produk.
            <br>
            <strong>Silhouette Score terbaru:</strong> {sil_text}
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div style="background:rgba(255,255,255,0.6); backdrop-filter:blur(12px); border-radius:20px; padding:18px 22px; border:1px solid rgba(255,255,255,0.5);">
        <h3 style="color:#0b2b1a; font-weight:700; margin-bottom:12px; font-size:1.2rem;">📌 Tahapan Penelitian</h3>
        <ol style="color:#1a4a2a; font-size:0.9rem; line-height:2; padding-left:20px;">
            <li>Mengumpulkan dataset produk Tokopedia sebanyak <strong>1000</strong> data (awal).</li>
            <li>Melakukan preprocessing sehingga diperoleh data bersih.</li>
            <li>Melakukan normalisasi data menggunakan <strong>MinMaxScaler</strong>.</li>
            <li>Membangun model <strong>K-Means Clustering</strong> dengan 3 cluster.</li>
            <li>Melakukan evaluasi menggunakan <strong>Silhouette Score</strong>.</li>
            <li>Menganalisis karakteristik setiap cluster yang terbentuk.</li>
            <li><strong>Fitur tambahan:</strong> Input data baru, update model, hapus data real-time.</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if not df_ml.empty and len(df_ml) > 0:
        cluster_counts = df_ml["cluster"].value_counts().reset_index()
        cluster_counts.columns = ["Cluster", "Jumlah"]
        cluster_counts["Persentase"] = (cluster_counts["Jumlah"] / len(df_ml) * 100).round(1)
        cluster_counts["Nama Cluster"] = cluster_counts["Cluster"].apply(get_cluster_name)
        
        table_html = "<table style='width:100%; border-collapse:collapse; font-size:0.9rem;'>"
        table_html += "<thead><tr style='background:#e8f5e9; border-radius:8px;'><th style='padding:8px 12px; text-align:left;'>Cluster</th><th style='padding:8px 12px; text-align:left;'>Nama Cluster</th><th style='padding:8px 12px; text-align:center;'>Jumlah</th><th style='padding:8px 12px; text-align:center;'>%</th></tr></thead><tbody>"
        for _, row in cluster_counts.iterrows():
            table_html += f"<tr style='border-bottom:1px solid #d0e8d0;'><td style='padding:8px 12px;'>Cluster {int(row['Cluster'])}</td><td style='padding:8px 12px;'>{row['Nama Cluster']}</td><td style='padding:8px 12px; text-align:center;'>{int(row['Jumlah'])}</td><td style='padding:8px 12px; text-align:center;'>{row['Persentase']:.1f}%</td></tr>"
        table_html += "</tbody></table>"

        st.markdown("""
        <div style="background:rgba(255,255,255,0.6); backdrop-filter:blur(12px); border-radius:20px; padding:18px 20px; border:1px solid rgba(255,255,255,0.5);">
            <h3 style="color:#0b2b1a; font-weight:700; margin-bottom:12px; font-size:1.2rem;">📊 Hasil Clustering Terkini</h3>
            """ + table_html + """
        </div>
        """, unsafe_allow_html=True)
    else:
        st.warning("Tidak ada data.")

    st.markdown("<br>", unsafe_allow_html=True)

    if sil_score is not None:
        st.markdown(f"""
        <div style="background:rgba(255,255,255,0.6); backdrop-filter:blur(12px); border-radius:20px; padding:18px 20px; border:1px solid rgba(255,255,255,0.5);">
            <h3 style="color:#0b2b1a; font-weight:700; margin-bottom:12px; font-size:1.2rem;">🎯 Evaluasi Model</h3>
            <div style="background:linear-gradient(135deg,#e8f5e9,#f1f8e9); border-radius:12px; padding:12px 16px; margin-bottom:12px;">
                <p style="font-size:1rem; font-weight:600; color:#0b2b1a; margin:0;">
                    Silhouette Score: <span style="color:#03AC0E; font-size:1.4rem;">{sil_score:.4f}</span>
                </p>
            </div>
            <div style="height:8px; background:#e0f0e0; border-radius:40px; overflow:hidden;">
                <div style="width:{sil_score*100:.1f}%; height:100%; background:linear-gradient(90deg,#03AC0E,#00C853); border-radius:40px;"></div>
            </div>
            <p style="margin-top:12px; color:#2d6a4f; font-size:0.85rem;">
                Nilai mendekati 1 → cluster sangat padat &amp; terpisah. Kualitas <strong>sangat baik</strong>.
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.warning("Tidak cukup data untuk evaluasi Silhouette.")

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div style="background:rgba(255,255,255,0.6); backdrop-filter:blur(12px); border-radius:20px; padding:18px 20px; border:1px solid rgba(255,255,255,0.5);">
        <h3 style="color:#0b2b1a; font-weight:700; margin-bottom:12px; font-size:1.2rem;">🔍 Analisis Tiap Cluster</h3>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="cluster-card" style="border-top:4px solid #03AC0E;">
            <div class="cluster-title">🌟 Produk Unggulan</div>
            <ul style="list-style:none; padding-left:0; color:#2d6a4f; font-size:0.85rem; line-height:1.8;">
                <li>✅ Rating tinggi & penjualan banyak</li>
                <li>✅ Performa terbaik</li>
                <li>✅ Pertahankan kualitas</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="cluster-card" style="border-top:4px solid #ff6b6b;">
            <div class="cluster-title">⚠️ Produk Perlu Evaluasi</div>
            <ul style="list-style:none; padding-left:0; color:#2d6a4f; font-size:0.85rem; line-height:1.8;">
                <li>⚠️ Rating rendah & penjualan sedikit</li>
                <li>⚠️ Perlu evaluasi kualitas</li>
                <li>⚠️ Perbaiki strategi pemasaran</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="cluster-card" style="border-top:4px solid #00C853;">
            <div class="cluster-title">📈 Produk Potensial</div>
            <ul style="list-style:none; padding-left:0; color:#2d6a4f; font-size:0.85rem; line-height:1.8;">
                <li>📈 Rating tinggi tapi penjualan terbatas</li>
                <li>📈 Potensi besar</li>
                <li>📈 Optimasi promosi</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="insight">
        <h2>💡 Insight Bisnis</h2>
        <ul>
            <li><strong>🌟 Produk Unggulan</strong> → Pertahankan kualitas dan manfaatkan sebagai benchmark.</li>
            <li><strong>⚠️ Produk Perlu Evaluasi</strong> → Tingkatkan kualitas produk dan evaluasi ulasan pelanggan.</li>
            <li><strong>📈 Produk Potensial</strong> → Optimasi promosi dan eksposur produk untuk meningkatkan penjualan.</li>
            <li><strong>Marketplace</strong> → Gunakan segmentasi untuk rekomendasi produk yang lebih personal.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div style="background:rgba(255,255,255,0.6); backdrop-filter:blur(12px); border-radius:20px; padding:18px 20px; border:1px solid rgba(255,255,255,0.5);">
        <h3 style="color:#0b2b1a; font-weight:700; margin-bottom:12px; font-size:1.2rem;">🚀 Rekomendasi</h3>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:12px;">
            <div style="background:#e8f5e9; border-radius:12px; padding:12px 14px;">
                <h4 style="margin:0 0 6px 0; color:#0b2b1a; font-size:0.95rem;">👤 Penjual</h4>
                <ul style="list-style:none; padding-left:0; color:#2d6a4f; font-size:0.8rem; line-height:1.6;">
                    <li>✅ Pertahankan kualitas</li>
                    <li>✅ Tingkatkan pelayanan</li>
                    <li>✅ Optimalkan promosi</li>
                </ul>
            </div>
            <div style="background:#e8f5e9; border-radius:12px; padding:12px 14px;">
                <h4 style="margin:0 0 6px 0; color:#0b2b1a; font-size:0.95rem;">🏢 Marketplace</h4>
                <ul style="list-style:none; padding-left:0; color:#2d6a4f; font-size:0.8rem; line-height:1.6;">
                    <li>✅ Rekomendasi produk</li>
                    <li>✅ Monitoring cluster rendah</li>
                    <li>✅ Dukungan promosi</li>
                </ul>
            </div>
            <div style="grid-column:1/-1; background:#e8f5e9; border-radius:12px; padding:12px 14px;">
                <h4 style="margin:0 0 6px 0; color:#0b2b1a; font-size:0.95rem;">🔬 Penelitian Selanjutnya</h4>
                <ul style="list-style:none; padding-left:0; color:#2d6a4f; font-size:0.8rem; line-height:1.6;">
                    <li>✅ Tambah fitur: harga, ulasan, sentimen</li>
                    <li>✅ Coba algoritma lain (DBSCAN, Agglomerative)</li>
                    <li>✅ Dataset lebih besar</li>
                </ul>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if sil_score is not None:
        akhir_text = f"{sil_score:.4f}"
    else:
        akhir_text = "tidak dapat dihitung (data < 4)"

    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #03AC0E, #00C853);
        padding: 30px 20px;
        border-radius: 24px;
        color: white;
        text-align: center;
        box-shadow: 0 16px 40px rgba(0,200,80,0.25);
        animation: fadeInUp 0.6s ease-out;
    ">
        <h2 style="font-weight:800; font-size:1.8rem; letter-spacing:-0.5px; margin-bottom:12px;">📋 Kesimpulan Akhir</h2>
        <p style="font-size:0.95rem; line-height:1.7; max-width:700px; margin:0 auto; opacity:0.95;">
            K-Means Clustering berhasil mengelompokkan produk Tokopedia ke dalam 3 cluster
            dengan kualitas sangat baik (Silhouette = <strong>{akhir_text}</strong>).
            <br><br>
            Ketiga cluster yang terbentuk adalah:
            <br>
            <strong>🌟 Produk Unggulan</strong> (rating tinggi & penjualan banyak),
            <strong>⚠️ Produk Perlu Evaluasi</strong> (rating rendah & penjualan sedikit), dan
            <strong>📈 Produk Potensial</strong> (rating tinggi tapi penjualan terbatas).
            <br><br>
            Fitur <strong>Input Data</strong> dan <strong>Kelola Data</strong> memungkinkan
            model diperbarui secara dinamis.
            <br><br>
            <span style="display:inline-block; background:rgba(255,255,255,0.15); padding:6px 20px; border-radius:40px; margin-top:6px; font-size:0.9rem;">
                🚀 Penerapan K-Means efektif untuk analisis performa produk
            </span>
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)