import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import plotly.express as px
import numpy as np
import folium
from streamlit_folium import folium_static 
# ==================== KONFIGURASI HALAMAN ====================
st.set_page_config(
    page_title="Survey Kepuasan Angkutan Lebaran 2026",
    page_icon="📊",
    layout="wide"
)

# ==================== WARNA ====================
DARK_BLUE = "#1a5f7a"
YELLOW = "#FFC107"
GRAY = "#6c757d"
LIGHT_BLUE = "#e8f4f8"
WHITE = "#ffffff"

# CSS
st.markdown(f"""
<style>
    .stApp {{ 
        background: linear-gradient(135deg, {LIGHT_BLUE} 0%, #d4eaf2 100%);
    }}
        /* KOTAK PUTIH UNTUK CHART */
        /* KOTAK PUTIH UNTUK CHART */
    /* BACKGROUND CHART - CSS murni (bukan paper_bgcolor) */
    .chart-bg {{
        background: rgba(255, 255, 255, 0.7);
        border-radius: 20px;
        padding: 10px;
        margin-top: 5px;
        margin-bottom: 15px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border: 1px solid rgba(26, 95, 122, 0.15);
    }}

    /* Plotly di dalam chart-bg */
    .chart-bg .js-plotly-plot {{
        border-radius: 15px;
    }}
    .white-card {{
        background-color: white;
        border-radius: 20px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border: 1px solid #e0e0e0;
        height: auto;  /* TINGGI OTOMATIS MENGIKUTI ISI */
    }}
    /* YELLOW CARD - untuk background kuning transparan */
    .yellow-card {{
        background: rgba(255, 193, 7, 0.12);
        border-radius: 20px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    }}
    
    .yellow-card h4 {{
        margin: 0 0 15px 0;
        color: #1a5f7a;
    }}
    .white-card h4 {{
        margin: 0 0 15px 0;
        color: #1a5f7a;
    }}
    /* CHART CARD WRAPPER (FIXED) */
    .chart-wrapper {{
        background: rgba(255, 255, 255, 0.75);  /* lebih soft */
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);

        border-radius: 18px;
        padding: 18px 20px;

        border: 1px solid rgba(26, 95, 122, 0.25);

        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.12);

        margin-bottom: 20px;

        position: relative;
        z-index: 1;

        overflow: hidden;  /* penting biar chart ikut rounded */
    }}

    /* Judul chart */
    .chart-wrapper h4 {{
        margin: 0 0 12px 0;
        color: #1a5f7a;
        font-weight: 600;
    }}

    /* Plotly fix inside wrapper */
    .chart-wrapper .js-plotly-plot {{
        border-radius: 12px;
    }}

    /* KPI CARD */
    .kpi-card {{
        background: {WHITE};
        border-radius: 15px;
        padding: 1.2rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        border-left: 5px solid {DARK_BLUE};
        margin-bottom: 1rem;
        transition: transform 0.2s;
    }}
    .kpi-card:hover {{
        transform: translateY(-3px);
    }}
    .kpi-label {{
        font-size: 0.85rem;
        color: {GRAY};
        margin-bottom: 0.5rem;
    }}
    .kpi-value {{
        font-size: 2rem;
        font-weight: bold;
        color: {DARK_BLUE};
    }}
    .kpi-category {{
        font-size: 0.8rem;
        color: {YELLOW};
        font-weight: bold;
        margin-top: 0.5rem;
    }}

    /* MAIN HEADER */
    .main-header {{
        background: linear-gradient(135deg, {DARK_BLUE} 0%, #0d3b4f 100%);
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        margin-bottom: 2rem;
        text-align: center;
    }}
    .main-header h1 {{
        color: {WHITE};
        margin: 0;
        font-size: 1.8rem;
    }}
    .main-header p {{
        color: rgba(255,255,255,0.9);
        margin-top: 0.5rem;
    }}

    /* BUTTON */
    .stButton > button {{
        background-color: {DARK_BLUE} !important;
        color: {WHITE} !important;
        border-radius: 25px !important;
        border: none !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: bold !important;
    }}
    .stButton > button:hover {{
        background-color: #0d3b4f !important;
        transform: translateY(-2px);
    }}

    /* SELECTBOX */
    .stSelectbox label {{
        color: {DARK_BLUE} !important;
        font-weight: bold;
    }}
</style>
""", unsafe_allow_html=True)
# ==================== DATA IKM ====================
IKM_DATA = {
    "Nasional": {"value": 82.15, "category": "Baik"},
    "Angkutan Umum Jalan": {"value": 84.50, "category": "Baik"},
    "Udara": {"value": 82.12, "category": "Baik"},
    "Kereta Api": {"value": 94.30, "category": "Sangat Baik"},
    "Laut": {"value": 81.78, "category": "Baik"},
    "ASDP": {"value": 77.48, "category": "Baik"},
    "Mobil Pribadi": {"value": 78.86, "category": "Baik"},
    "Motor Pribadi": {"value": 77.95, "category": "Baik"}
}

# ==================== DATA RESPONDEN PER PROVINSI DENGAN KOORDINAT ====================
# Koordinat (lat, lon) untuk setiap provinsi
PROVINCE_COORDS = {
    "Aceh": [4.6951, 96.7494], "Sumatera Utara": [2.1154, 99.5451], "Sumatera Barat": [-0.7399, 100.8000],
    "Riau": [0.2933, 101.7068], "Kepulauan Riau": [3.9457, 108.1429], "Jambi": [-1.6101, 103.6131],
    "Bengkulu": [-3.7928, 102.2608], "Sumatera Selatan": [-3.3194, 103.9144], "Kepulauan Bangka Belitung": [-2.7410, 106.4406],
    "Lampung": [-4.5585, 105.4068], "DKI Jakarta": [-6.2088, 106.8456], "Banten": [-6.1200, 106.1500],
    "Jawa Barat": [-6.9175, 107.6191], "Jawa Tengah": [-7.0051, 110.4381], "DI Yogyakarta": [-7.7956, 110.3695],
    "Jawa Timur": [-7.2575, 112.7521], "Bali": [-8.3405, 115.0920], "Nusa Tenggara Barat": [-8.6529, 117.3616],
    "Nusa Tenggara Timur": [-8.6574, 121.0794], "Kalimantan Barat": [-0.2788, 111.4753], "Kalimantan Tengah": [-2.2265, 113.9425],
    "Kalimantan Selatan": [-3.0926, 115.2838], "Kalimantan Timur": [-0.5022, 117.1536], "Kalimantan Utara": [3.5539, 116.2256],
    "Sulawesi Utara": [1.4748, 124.8421], "Sulawesi Tengah": [-1.4300, 121.4456], "Sulawesi Selatan": [-5.1477, 119.4327],
    "Sulawesi Tenggara": [-3.9874, 122.4887], "Sulawesi Barat": [-2.4977, 119.3918], "Gorontalo": [0.5435, 123.0568],
    "Maluku": [-3.2385, 130.1453], "Maluku Utara": [1.5709, 127.8088], "Papua Barat": [-1.3362, 133.1747],
    "Papua": [-2.5329, 140.7048], "Papua Selatan": [-6.5000, 139.5000], "Papua Tengah": [-3.5000, 137.5000],
    "Papua Pegunungan": [-4.0000, 139.0000]
}

# Data responden (nilai 0 untuk provinsi yang tidak ada data)
RESPONDEN_VALUES = {
    "Aceh": 0, "Sumatera Utara": 225, "Sumatera Barat": 235, "Riau": 0, "Kepulauan Riau": 70,
    "Jambi": 0, "Bengkulu": 0, "Sumatera Selatan": 75, "Kepulauan Bangka Belitung": 0, "Lampung": 190,
    "DKI Jakarta": 515, "Banten": 290, "Jawa Barat": 735, "Jawa Tengah": 685, "DI Yogyakarta": 345,
    "Jawa Timur": 540, "Bali": 280, "Nusa Tenggara Barat": 110, "Nusa Tenggara Timur": 60,
    "Kalimantan Barat": 0, "Kalimantan Tengah": 50, "Kalimantan Selatan": 0, "Kalimantan Timur": 110, "Kalimantan Utara": 35,
    "Sulawesi Utara": 55, "Sulawesi Tengah": 100, "Sulawesi Selatan": 115, "Sulawesi Tenggara": 0, "Sulawesi Barat": 0,
    "Gorontalo": 0, "Maluku": 45, "Maluku Utara": 0, "Papua Barat": 75, "Papua": 35,
    "Papua Selatan": 45, "Papua Tengah": 0, "Papua Pegunungan": 0
}

# Warna berdasarkan jumlah responden
def get_color_by_count(count):
    if count == 0:
        return "#B0BEC5"  # Abu-abu
    elif count < 50:
        return "#D6EAF8"  # Biru sangat muda
    elif count < 100:
        return "#85C1E9"  # Biru muda
    elif count < 200:
        return "#5DADE2"  # Biru sedang
    elif count < 300:
        return "#3498DB"  # Biru
    elif count < 400:
        return "#2E86C1"  # Biru tua
    elif count < 500:
        return "#2471A3"  # Biru lebih tua
    elif count < 700:
        return "#1F618D"  # Biru sangat tua
    else:
        return DARK_BLUE   # Biru tergelap

# ==================== DATA ARUS MUDIK ====================
PERIODE = ["H-10","H-9","H-8","H-7","H-6","H-5","H-4","H-3","H-2","H-1","H1","H2","H+1","H+2","H+3","H+4","H+5","H+6","H+7","H+8","H+9","H+10"]
MUDIK = [0.1,0.2,0.4,0.8,5,4.5,6.8,12.7,13,12.1,9.2,5,5.3,4,3.4,4.8,5.3,4.2,1.6,1.4,0.1,0]
BALIK = [0,0,0,0,0.2,0.8,1.4,1.5,1.3,0.6,0.3,1.3,5.3,6.9,10.3,14,10.6,12.7,11.7,10.3,6.4,4.3]

# ==================== DATA PROFIL RESPONDEN ====================
GENDER = {"Laki-laki": 59.6, "Perempuan": 40.4}
AGE = {"17-24": 29.3, "25-34": 32.3, "35-44": 19, "45-54": 14, "55-64": 4.5, "65-74": 0.7}
EDUCATION = {"Master/Doktoral": 3.3, "SD/SMP/SMA": 49.4, "Diploma/Sarjana": 47.3}
JOB = {"Tidak Bekerja": 0.9, "Karyawan": 23.1, "Ibu Rumah Tangga": 5.9, "Profesional": 7.7,
       "Pelajar/Mahasiswa": 20.2, "ASN": 10.1, "TNI/POLRI": 1.1, "Petani/Nelayan": 1.9,
       "Wirausaha/Pedagang": 28.6}
INCOME = {"<1jt": 16, "1-2jt": 12.3, "2-4jt": 28.6, "4-6jt": 25.6, "6-8jt": 8.6, "8-10jt": 3.9, ">10jt": 5}
TRANSPORT_COST = {"<250k": 38, "250-500k": 24.3, "500k-1jt": 16.7, "1-1.5jt": 10.1, "1.5-2jt": 5.2, "2-2.5jt": 2.4, ">2.5jt": 3.4}
NON_TRANSPORT_USE = {"Makan dan Minum": 50.07, "Hotel/Penginapan": 5.72, "Oleh-oleh": 24.12, "Uang saku/hadiah/angpao": 17.74, "Lainnya": 2.35}

# ==================== DATA ASPEK PER MODA ====================
ASPECT_DATA = {
    "ASDP": {"Prasarana": 76.84, "Sarana": 77.62, "Manajemen": 78.06},
    "Kereta Api": {"Prasarana": 94.55, "Sarana": 96.45, "Manajemen": 90.97},
    "Laut": {"Prasarana": 80.95, "Sarana": 83.13, "Manajemen": 81.43},
    "Angkutan Umum Jalan": {"Prasarana": 87.54, "Sarana": 84.07, "Manajemen": 82.52},
    "Udara": {"Prasarana": 82.85, "Sarana": 82.29, "Manajemen": 81.13},
    "Motor Pribadi": {"Umum": 79.52, "Manajemen Transportasi": 76.90},
    "Mobil Pribadi": {"Umum": 79.93, "Manajemen Transportasi": 78.14}
}

# ==================== DATA KELUHAN PER MODA ====================
COMPLAINT_DATA = {
    "ASDP": {"Antrean": 36, "Fasilitas": 20, "Keamanan": 8, "Keterlambatan": 5},
    "Kereta Api": {"Tiket terbatas": 37, "Fasilitas Stasiun": 21, "Aplikasi error": 5},
    "Laut": {"Fasilitas Kapal": 15, "Layanan Tiket": 14, "Kemacetan": 13, "Keterlambatan": 5},
    "Angkutan Umum Jalan": {"Kemacetan": 18, "Ketepatan waktu": 14, "Calo": 8, "Informasi": 6, "Jalan Rusak": 3},
    "Udara": {"Tiket Mahal": 37, "DelayInformasi": 20, "Antrean": 15},
    "Motor Pribadi": {"Jalan Rusak": 68, "Kemacetan": 15, "Antrean SPBU": 5},
    "Mobil Pribadi": {"Kemacetan": 42, "Jalan Rusak": 29, "Rest Area": 19}
}

# ==================== FUNGSI CHART ====================

def create_radar_chart():
    # Nama moda dipersingkat/dibagi 2 baris agar tidak kepotong
    moda_list = [
        "Angkutan Umum<br>Jalan",
        "Udara",
        "Kereta Api",
        "Laut",
        "ASDP",
        "Mobil<br>Pribadi",
        "Motor<br>Pribadi"
    ]
    values = [IKM_DATA[m]["value"] for m in ["Angkutan Umum Jalan", "Udara", "Kereta Api", "Laut", "ASDP", "Mobil Pribadi", "Motor Pribadi"]]
    
    fig = go.Figure(data=go.Scatterpolar(
        r=values,
        theta=moda_list,
        fill='toself',
        marker=dict(color=YELLOW, size=6),  # marker lebih kecil
        line=dict(color=DARK_BLUE, width=2),
        fillcolor=f'rgba(26, 95, 122, 0.2)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True, 
                range=[70, 100], 
                tickfont=dict(color=DARK_BLUE, size=10)
            ),
            angularaxis=dict(
                tickfont=dict(color=DARK_BLUE, size=12, weight='bold')
            )
        ),
        showlegend=False,
        height=450,  # TETAP SAMA DENGAN PETA
        paper_bgcolor='white',
        plot_bgcolor='white',
        margin=dict(l=50, r=50, t=20, b=20)  # margin diperkecil agar chart tidak terlalu besar
    )
    return fig

def create_indonesia_map():
    lats = []
    lons = []
    sizes = []
    colors = []
    hover_texts = []
    
    for prov, coords in PROVINCE_COORDS.items():
        count = RESPONDEN_VALUES.get(prov, 0)
        lats.append(coords[0])
        lons.append(coords[1])
        
        if count == 0:
            sizes.append(12)
        else:
            sizes.append(18 + (count / 40))
        
        colors.append(get_color_by_count(count))
        
        if count == 0:
            hover_texts.append(f"{prov}: Tidak ada responden")
        else:
            hover_texts.append(f"{prov}: {count} responden")
    
    fig = go.Figure()
    
    fig.add_trace(go.Scattergeo(
        lon=lons,
        lat=lats,
        mode='markers',
        marker=dict(
            size=sizes,
            color=colors,
            line=dict(width=1, color='white'),
            sizemode='area',
            cmin=0,
            cmax=735,
            colorscale=[
                [0, "#B0BEC5"],
                [0.1, "#D6EAF8"],
                [0.2, "#85C1E9"],
                [0.4, "#5DADE2"],
                [0.6, "#3498DB"],
                [0.8, "#1F618D"],
                [1.0, "#0A3B4F"]
            ],
            colorbar=dict(
                x=1.02,  # Posisi di kanan
                y=0.5,   # Tengah vertikal
                len=0.6,  # Panjang colorbar
                thickness=15,
                tickvals=[0, 100, 200, 300, 400, 500, 600, 700, 735],
                ticktext=["0", "100", "200", "300", "400", "500", "600", "700", "735"]
            ),
            showscale=True
        ),
        text=hover_texts,
        hoverinfo='text'
    ))
    
    fig.update_layout(
        title="",
        geo=dict(
            scope='asia',
            projection_type='mercator',
            center=dict(lat=-2, lon=118),
            lonaxis_range=[95, 141],
            lataxis_range=[-11, 6],
            showcoastlines=True,
            coastlinecolor='gray',
            showland=True,
            landcolor='#f0f0f0',
            showocean=True,
            oceancolor='#c8e4f0'
        ),
        height=450,
        width=None,
        paper_bgcolor='white',
        plot_bgcolor='white',
        margin=dict(l=10, r=60, t=10, b=10)  # margin kanan lebih besar untuk legend
    )
    
    return fig

def create_trend_chart():
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=PERIODE, y=MUDIK,
        name='Arus Mudik',
        line=dict(color=DARK_BLUE, width=3),
        mode='lines+markers',
        marker=dict(size=10, color=DARK_BLUE)
    ))
    
    fig.add_trace(go.Scatter(
        x=PERIODE, y=BALIK,
        name='Arus Balik',
        line=dict(color=YELLOW, width=3),
        mode='lines+markers',
        marker=dict(size=10, color=YELLOW)
    ))
    
    fig.add_vline(x="H1", line_dash="dash", line_color="red", line_width=2)
    fig.add_vline(x="H2", line_dash="dash", line_color="red", line_width=2)
    
    fig.add_annotation(x="H1", y=14, text="HARI RAYA", showarrow=True, 
                       arrowhead=2, arrowcolor="red", font=dict(color="red", size=12))
    
    max_mudik_idx = MUDIK.index(max(MUDIK))
    max_balik_idx = BALIK.index(max(BALIK))
    
    fig.add_annotation(x=PERIODE[max_mudik_idx], y=max(MUDIK), 
                       text=f"Puncak Mudik: {max(MUDIK)}%", showarrow=True,
                       arrowhead=1, bgcolor=YELLOW)
    fig.add_annotation(x=PERIODE[max_balik_idx], y=max(BALIK), 
                       text=f"Puncak Balik: {max(BALIK)}%", showarrow=True,
                       arrowhead=1, bgcolor=YELLOW)
    
    fig.update_layout(
        title="",  # <-- HAPUS JUDUL
        xaxis_title="Periode",
        yaxis_title="Persentase",
        height=420,
        paper_bgcolor='white',
        plot_bgcolor='white',
        margin=dict(l=10, r=10, t=10, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5)
    )
    return fig

def create_pie_chart(labels, values, title, colors=None):
    if colors is None:
        colors = px.colors.sequential.Blues_r
    fig = go.Figure(data=[go.Pie(
        labels=labels, values=values,
        hole=0.3,
        marker=dict(colors=colors),
        textinfo='label+percent',
        textposition='auto'
    )])
    fig.update_layout(title=title, height=400, paper_bgcolor='rgba(0,0,0,0)')
    return fig

def create_bar_chart(categories, values, title, color=DARK_BLUE):
    fig = go.Figure(data=[go.Bar(
        x=categories, y=values,
        marker_color=color,
        text=[f"{v:.1f}" for v in values],
        textposition='outside'
    )])
    fig.update_layout(title=title, height=400, yaxis_title="Nilai",
                      paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    return fig

def create_conditional_table(df, column):
    max_val = df[column].max()
    
    def style_row(val):
        if pd.isna(val):
            return ''
        pct = (val / max_val) * 100
        return f'background: linear-gradient(90deg, {DARK_BLUE} 0%, {DARK_BLUE} {pct}%, white {pct}%)'
    
    styled = df.style.map(lambda x: style_row(x) if isinstance(x, (int, float)) else '', subset=[column])
    return styled

# ==================== TAB 1: UMUM ====================

def tab_umum():
    st.markdown(f"""
    <div class="main-header">
        <h1>SURVEI KEPUASAN ANGKUTAN LEBARAN 2026</h1>
        <p>Index Kepuasan Masyarakat (IKM) Transportasi | Periode Lebaran 2026</p>
    </div>
    """, unsafe_allow_html=True)
    
    moda_values = {k: v["value"] for k, v in IKM_DATA.items() if k != "Nasional"}
    best_moda = max(moda_values.items(), key=lambda x: x[1])
    worst_moda = min(moda_values.items(), key=lambda x: x[1])
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">IKM NASIONAL</div>
            <div class="kpi-value">{IKM_DATA['Nasional']['value']:.2f}</div>
            <div class="kpi-category">{IKM_DATA['Nasional']['category']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">MODA TERBAIK</div>
            <div class="kpi-value">{best_moda[0][:15]}</div>
            <div class="kpi-category">{best_moda[1]:.2f} - {IKM_DATA[best_moda[0]]['category']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">MODA TERENDAH</div>
            <div class="kpi-value">{worst_moda[0][:15]}</div>
            <div class="kpi-category">{worst_moda[1]:.2f} - {IKM_DATA[worst_moda[0]]['category']}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">KATEGORI IKM NASIONAL</div>
            <div class="kpi-value">{IKM_DATA['Nasional']['category']}</div>
            <div class="kpi-category">IKM: {IKM_DATA['Nasional']['value']:.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown('<div class="white-card"><h4> Perbandingan IKM per Moda</h4>', unsafe_allow_html=True)
        st.plotly_chart(create_radar_chart(), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col_b:
        st.markdown('<div class="white-card"><h4> Persebaran Responden per Provinsi</h4>', unsafe_allow_html=True)
        st.plotly_chart(create_indonesia_map(), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="white-card"><h4> Trend Arus Mudik & Balik (10-31 Maret 2026)</h4>', unsafe_allow_html=True)
    st.plotly_chart(create_trend_chart(), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
# ==================== TAB 2: PROFIL RESPONDEN ====================

def tab_profil():
    st.markdown(f"""
    <div class="main-header">
        <h1>PROFIL RESPONDEN</h1>
        <p>Distribusi demografi peserta survei angkutan Lebaran 2026</p>
    </div>
    """, unsafe_allow_html=True)
    
    # ==================== BARIS 1 ====================
    col1, col2 = st.columns(2)
    
    with col1:
        # JENIS KELAMIN - PIE CHART
        st.markdown(f'<div class="white-card"><h4 style="color: {DARK_BLUE};">Jenis Kelamin</h4></div>', unsafe_allow_html=True)
        fig_gender = go.Figure(data=[go.Pie(
            labels=list(GENDER.keys()),
            values=list(GENDER.values()),
            marker=dict(colors=['#0E4A5A', '#F4B400']),
            textinfo='percent',
            textposition='auto',
            textfont=dict(size=12, color='white'),
            pull=[0, 0.03],
            sort=False
        )])
        fig_gender.update_layout(
            height=280,
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            margin=dict(l=5, r=5, t=5, b=5)
        )
        st.plotly_chart(fig_gender, use_container_width=True)
        
        # TINGKAT PENDIDIKAN - PIE CHART
        st.markdown(f'<div class="white-card"><h4 style="color: {DARK_BLUE};">Tingkat Pendidikan</h4></div>', unsafe_allow_html=True)
        fig_edu = go.Figure(data=[go.Pie(
            labels=list(EDUCATION.keys()),
            values=list(EDUCATION.values()),
            marker=dict(colors=['#F4B400', '#FFD166', '#E6E6E6']),
            textinfo='percent',
            textposition='auto',
            textfont=dict(size=12, color='white'),
            pull=[0, 0.03, 0],
            sort=False
        )])
        fig_edu.update_layout(
            height=280,
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            margin=dict(l=5, r=5, t=5, b=5)
        )
        st.plotly_chart(fig_edu, use_container_width=True)
    
    with col2:
        # USIA RESPONDEN - BAR CHART
        st.markdown(f'<div class="white-card"><h4 style="color: {DARK_BLUE};">Usia Responden</h4></div>', unsafe_allow_html=True)
        fig_age = go.Figure(data=[go.Bar(
            x=list(AGE.keys()),
            y=list(AGE.values()),
            marker_color='#0E4A5A',
            text=[f"{v}%" for v in AGE.values()],
            textposition='outside'
        )])
        fig_age.update_layout(
            height=280,
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            xaxis=dict(showgrid=False, showline=False, tickfont=dict(color='black')),
            yaxis=dict(showgrid=False, showline=False, tickfont=dict(color='black')),
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_age, use_container_width=True)
        
        # JENIS PEKERJAAN - BAR CHART HORIZONTAL (tertinggi ke terendah)
        st.markdown(f'<div class="white-card"><h4 style="color: {DARK_BLUE};">Jenis Pekerjaan</h4></div>', unsafe_allow_html=True)
        # Urutkan dari tertinggi ke terendah (Wirausaha di atas)
        sorted_jobs = sorted(JOB.items(), key=lambda x: x[1], reverse=True)
        jobs = [j[0] for j in sorted_jobs]
        vals = [j[1] for j in sorted_jobs]
        fig_job = go.Figure(data=[go.Bar(
            x=vals, y=jobs, orientation='h',
            marker_color='#0E4A5A',
            text=[f"{v}%" for v in vals],
            textposition='outside'
        )])
        fig_job.update_layout(
            height=280,
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            xaxis=dict(showgrid=False, showline=False, tickfont=dict(color='black')),
            yaxis=dict(showgrid=False, showline=False, tickfont=dict(color='black')),
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_job, use_container_width=True)
    
    # ==================== BARIS 2 ====================
    col1, col2 = st.columns(2)
    
    with col1:
        # PENDAPATAN PER BULAN - BAR CHART
        st.markdown(f'<div class="white-card"><h4 style="color: {DARK_BLUE};">Pendapatan per Bulan</h4></div>', unsafe_allow_html=True)
        fig_income = go.Figure(data=[go.Bar(
            x=list(INCOME.keys()),
            y=list(INCOME.values()),
            marker_color='#F4B400',
            text=[f"{v}%" for v in INCOME.values()],
            textposition='outside'
        )])
        fig_income.update_layout(
            height=280,
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            xaxis=dict(showgrid=False, showline=False, tickfont=dict(color='black')),
            yaxis=dict(showgrid=False, showline=False, tickfont=dict(color='black')),
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_income, use_container_width=True)
        
        # PERUNTUKAN BIAYA NON-TRANSPORTASI (diurutkan terbesar ke terkecil)
        st.markdown(f'<div class="white-card"><h4 style="color: {DARK_BLUE};">Peruntukan Biaya Non-Transportasi</h4></div>', unsafe_allow_html=True)
        
        peruntukan_data = {
            "Makan dan Minum": 50.07,
            "Hotel/Penginapan": 5.72,
            "Oleh-oleh": 24.12,
            "Uang saku/hadiah/angpao": 17.74,
            "Lainnya": 2.35
        }
        # Urutkan dari terbesar ke terkecil
        sorted_peruntukan = sorted(peruntukan_data.items(), key=lambda x: x[1], reverse=True)
        df_use = pd.DataFrame(sorted_peruntukan, columns=['Peruntukan', 'Persentase'])
        max_val = df_use['Persentase'].max()
        
        bar_html = ""
        for i, row in df_use.iterrows():
            pct = (row['Persentase'] / max_val) * 100
            bar_html += f"""
            <div style="margin-bottom: 12px;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 3px;">
                    <span style="font-weight: bold; font-size: 13px;">{row['Peruntukan']}</span>
                    <span style="font-size: 13px;">{row['Persentase']:.2f}%</span>
                </div>
                <div style="background-color: #e0e0e0; border-radius: 12px; overflow: hidden; height: 22px;">
                    <div style="background: #0E4A5A; width: {pct}%; height: 100%; border-radius: 12px;"></div>
                </div>
            </div>
            """
        st.markdown(bar_html, unsafe_allow_html=True)
    
    with col2:
        # BIAYA TRANSPORTASI - BAR CHART
        st.markdown(f'<div class="white-card"><h4 style="color: {DARK_BLUE};">Biaya Transportasi</h4></div>', unsafe_allow_html=True)
        fig_transport = go.Figure(data=[go.Bar(
            x=list(TRANSPORT_COST.keys()),
            y=list(TRANSPORT_COST.values()),
            marker_color='#0E4A5A',
            text=[f"{v}%" for v in TRANSPORT_COST.values()],
            textposition='outside'
        )])
        fig_transport.update_layout(
            height=280,
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            xaxis=dict(showgrid=False, showline=False, tickfont=dict(color='black')),
            yaxis=dict(showgrid=False, showline=False, tickfont=dict(color='black')),
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_transport, use_container_width=True)
        
        # BIAYA NON-TRANSPORTASI - PIE CHART (biru tua ke biru muda, legend kanan atas)
        st.markdown(f'<div class="white-card"><h4 style="color: {DARK_BLUE};">Biaya Non-Transportasi</h4></div>', unsafe_allow_html=True)
        
        NON_TRANSPORT_COST_DATA = {
            "<250.000": 52.3,
            "250.000-500.000": 21.3,
            "500.001-1.000.000": 11.3,
            "1.000.001-1.500.000": 6.5,
            "1.500.001-2.000.000": 2.8,
            "2.000.001-2.500.000": 1.4,
            ">2.500.000": 4.5
        }
        # Urutkan dari terbesar ke terkecil (termahal ke termurah)
        sorted_biaya = sorted(NON_TRANSPORT_COST_DATA.items(), key=lambda x: x[1], reverse=True)
        labels_biaya = [b[0] for b in sorted_biaya]
        values_biaya = [b[1] for b in sorted_biaya]
        
        # Warna biru tua ke biru muda (gradasi)
        pie_colors = ['#0E4A5A', '#1F6F8B', '#4A8FAA', '#7BB5C9', '#A8D4E6', '#C9E5F0', '#E5F4F8']
        
        fig_non_transport = go.Figure(data=[go.Pie(
            labels=labels_biaya,
            values=values_biaya,
            marker=dict(colors=pie_colors[:len(labels_biaya)]),
            textinfo='percent',
            textposition='auto',
            textfont=dict(size=10, color='white'),
            pull=[0.05 if i == 0 else 0 for i in range(len(labels_biaya))],
            sort=False
        )])
        fig_non_transport.update_layout(
            height=280,
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            margin=dict(l=5, r=5, t=5, b=5),
            showlegend=True,
            legend=dict(orientation="v", yanchor="top", y=1, xanchor="right", x=1)  # Kanan atas
        )
        st.plotly_chart(fig_non_transport, use_container_width=True)
# ==================== tab moda 3 ====================
def tab_permoda():
    st.markdown(f"""
    <div class="main-header">
        <h1>ANALISIS PER MODA TRANSPORTASI</h1>
        <p>Pilih moda untuk melihat detail kepuasan, aspek, dan keluhan</p>
    </div>
    """, unsafe_allow_html=True)
    
    moda_options = ["ASDP", "Angkutan Umum Jalan", "Kereta Api", "Laut", "Udara", "Motor Pribadi", "Mobil Pribadi"]
    selected = st.selectbox("Pilih Moda Transportasi:", moda_options)
    
    # ==================== DATA KHUSUS ASDP ====================
    if selected == "ASDP":
        
        # Data pelabuhan asal (dengan persentase)
        asal_pelabuhan_data = {
            "Padangbai": 34.87,
            "Ketapang": 31.28,
            "Mamboro": 13.33,
            "Lembar": 10.77,
            "Gilimanuk": 7.69,
            "Nusapenida": 1.03,
            "Merak": 0.51,
            "Bakauheni": 0.51
        }
        
        # Data tujuan pelabuhan (dengan persentase)
        tujuan_pelabuhan_data = {
            "Lembar": 34.36,
            "Gilimanuk": 27.69,
            "Semayang": 13.33,
            "Padangbai": 10.77,
            "Ketapang": 7.69,
            "Lombok": 2.05,
            "Sape": 2.05,
            "Bakauheni": 0.51,
            "Gili Trawangan": 0.51,
            "Merak": 0.51,
            "Bima": 0.51
        }
        
        # Warna kontras untuk pie chart
        asal_colors = ['#0E4A5A', '#1F6F8B', '#8EC1D6', '#F4B400', '#FFD166', '#E6E6E6', '#A8D4E6', '#C9E5F0']
        tujuan_colors = ['#0E4A5A', '#1F6F8B', '#8EC1D6', '#F4B400', '#FFD166', '#E6E6E6', '#A8D4E6', '#C9E5F0', '#4A8FAA', '#7BB5C9', '#D6EEF5']
        
        # 1. KPI 4 KOTAK
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">IKM ASDP</div>
                <div class="kpi-value">{IKM_DATA['ASDP']['value']:.2f}</div>
                <div class="kpi-category">Baik</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">KATEGORI</div>
                <div class="kpi-value">Baik</div>
                <div class="kpi-category">Indeks: {IKM_DATA['ASDP']['value']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBAIK</div>
                <div class="kpi-value">Manajemen</div>
                <div class="kpi-category">78.06</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBURUK</div>
                <div class="kpi-value">Prasarana</div>
                <div class="kpi-category">76.84</div>
            </div>
            """, unsafe_allow_html=True)
        
        # 2. BAR CHART NILAI ASPEK
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Analisis Kepuasan per Aspek - ASDP</h4>', unsafe_allow_html=True)
        
        aspek_asdp = {"Prasarana": 76.84, "Sarana": 77.62, "Manajemen": 78.06}
        fig_aspect = go.Figure(data=[go.Bar(
            x=list(aspek_asdp.keys()),
            y=list(aspek_asdp.values()),
            marker_color=['#0E4A5A', '#F4B400', '#0E4A5A'],
            text=[f"{v:.2f}" for v in aspek_asdp.values()],
            textposition='outside'
        )])
        fig_aspect.update_layout(
            height=300,
            yaxis_title="Indeks Kepuasan",
            yaxis_range=[70, 85],
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_aspect, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 3. PIE CHART ASAL DAN TUJUAN
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Asal Pelabuhan - ASDP</h4>', unsafe_allow_html=True)
            fig_asal = go.Figure(data=[go.Pie(
                labels=[f"{k}" for k, v in asal_pelabuhan_data.items()],
                values=list(asal_pelabuhan_data.values()),
                marker=dict(colors=asal_colors[:len(asal_pelabuhan_data)]),
                textinfo='percent',
                textposition='inside',
                textfont=dict(size=10),
                pull=[0.05 if v > 30 else 0 for v in asal_pelabuhan_data.values()],
                sort=False,
                hovertemplate='<b>%{label}</b><br>Persentase: %{percent}<br>Frekuensi: %{value}<extra></extra>'
            )])
            fig_asal.update_layout(
                height=420,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=10, r=120, t=10, b=10),  # margin kanan besar untuk legend
                showlegend=True,
                legend=dict(
                    orientation="v",
                    yanchor="top",
                    y=1,
                    xanchor="left",
                    x=1.02,  # legend di kanan chart
                    font=dict(size=9),
                    bgcolor='rgba(255,255,255,0.8)',
                    bordercolor='rgba(26,95,122,0.3)',
                    borderwidth=1
                )
            )
            st.plotly_chart(fig_asal, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Tujuan Pelabuhan - ASDP</h4>', unsafe_allow_html=True)
            fig_tujuan = go.Figure(data=[go.Pie(
                labels=[f"{k}" for k, v in tujuan_pelabuhan_data.items()],
                values=list(tujuan_pelabuhan_data.values()),
                marker=dict(colors=tujuan_colors[:len(tujuan_pelabuhan_data)]),
                textinfo='percent',
                textposition='inside',
                textfont=dict(size=10),
                pull=[0.05 if v > 30 else 0 for v in tujuan_pelabuhan_data.values()],
                sort=False,
                hovertemplate='<b>%{label}</b><br>Persentase: %{percent}<br>Frekuensi: %{value}<extra></extra>'
            )])
            fig_tujuan.update_layout(
                height=420,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=10, r=120, t=10, b=10),  # margin kanan besar untuk legend
                showlegend=True,
                legend=dict(
                    orientation="v",
                    yanchor="top",
                    y=1,
                    xanchor="left",
                    x=1.02,  # legend di kanan chart
                    font=dict(size=9),
                    bgcolor='rgba(255,255,255,0.8)',
                    bordercolor='rgba(26,95,122,0.3)',
                    borderwidth=1
                )
            )
            st.plotly_chart(fig_tujuan, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # 4. TABEL INDIKATOR DENGAN KOLOM ASPEK DAN CONDITIONAL FORMATTING (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Instrumen dan Indikator Kepuasan - ASDP</h4>', unsafe_allow_html=True)
        
        indicator_data_asdp = [
            {"No": 1, "Aspek": "Prasarana", "Indikator": "Kebersihan dan kenyamanan ruang tunggu terminal", "Skor": 74.98},
            {"No": 2, "Aspek": "Prasarana", "Indikator": "Ketersediaan fasilitas umum di terminal", "Skor": 74.48},
            {"No": 3, "Aspek": "Prasarana", "Indikator": "Pelayanan petugas di terminal", "Skor": 77.99},
            {"No": 4, "Aspek": "Prasarana", "Indikator": "Ketersediaan area parkir", "Skor": 76.65},
            {"No": 5, "Aspek": "Prasarana", "Indikator": "Keamanan dan ketertiban di pelabuhan", "Skor": 77.74},
            {"No": 6, "Aspek": "Prasarana", "Indikator": "Kesesuaian fasilitas terminal dengan standar", "Skor": 77.32},
            {"No": 7, "Aspek": "Prasarana", "Indikator": "Kemudahan integrasi antar moda transportasi", "Skor": 78.72},
            {"No": 8, "Aspek": "Sarana", "Indikator": "Ketepatan waktu perjalanan", "Skor": 74.06},
            {"No": 9, "Aspek": "Sarana", "Indikator": "Kebersihan dan kenyamanan fasilitas dalam kapal", "Skor": 77.41},
            {"No": 10, "Aspek": "Sarana", "Indikator": "Fasilitas pendukung di kapal", "Skor": 77.07},
            {"No": 11, "Aspek": "Sarana", "Indikator": "Ketersediaan fasilitas keselamatan", "Skor": 78.16},
            {"No": 12, "Aspek": "Sarana", "Indikator": "Keamanan di kapal selama perjalanan", "Skor": 78.33},
            {"No": 13, "Aspek": "Sarana", "Indikator": "Perilaku berkendara petugas dan awak kapal", "Skor": 80.67},
            {"No": 14, "Aspek": "Manajemen", "Indikator": "Kemudahan memperoleh tiket saat Lebaran", "Skor": 80.00},
            {"No": 15, "Aspek": "Manajemen", "Indikator": "Kemudahan informasi jadwal", "Skor": 78.16},
            {"No": 16, "Aspek": "Manajemen", "Indikator": "Keterjangkauan tarif tiket", "Skor": 78.24},
            {"No": 17, "Aspek": "Manajemen", "Indikator": "Sosialisasi keselamatan", "Skor": 76.23},
            {"No": 18, "Aspek": "Manajemen", "Indikator": "Ketersediaan fasilitas Posko Lebaran", "Skor": 76.99},
            {"No": 19, "Aspek": "Manajemen", "Indikator": "Respon petugas terhadap pengaduan", "Skor": 78.74},
        ]
        
        df_indicator_asdp = pd.DataFrame(indicator_data_asdp)
        
        # Conditional formatting dengan gradasi KUNING (YlOrBr)
        styled_indicator = (
            df_indicator_asdp
            .style
            .background_gradient(
                subset=['Skor'],
                cmap='YlOrBr'
            )
            .format({'Skor': '{:.2f}'})
        )
        st.dataframe(styled_indicator, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 5. PETA PERGERAKAN ASDP
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Peta Pergerakan ASDP - Garis Perjalanan</h4>', unsafe_allow_html=True)
        
        # Koordinat pelabuhan
        port_coords = {
            "Padangbai": {"province": "Bali", "lat": -8.5320, "lon": 115.5072},
            "Ketapang": {"province": "Jawa Timur", "lat": -8.1388, "lon": 114.4155},
            "Lembar": {"province": "Nusa Tenggara Barat", "lat": -8.7383, "lon": 116.0884},
            "Merak": {"province": "Banten", "lat": -5.9283, "lon": 105.9839},
            "Bakauheni": {"province": "Lampung", "lat": -5.8579, "lon": 105.7443},
            "Gilimanuk": {"province": "Bali", "lat": -8.1765, "lon": 114.4395},
            "Gili Trawangan": {"province": "Nusa Tenggara Barat", "lat": -8.3492, "lon": 116.0375},
            "Nusapenida": {"province": "Bali", "lat": -8.6796, "lon": 115.5391},
            "Lombok": {"province": "Nusa Tenggara Barat", "lat": -8.5690, "lon": 116.3238},
            "Sape": {"province": "Nusa Tenggara Barat", "lat": -8.5996, "lon": 119.0048},
            "Bima": {"province": "Nusa Tenggara Barat", "lat": -8.4628, "lon": 118.8110},
            "Mamboro": {"province": "Sulawesi Tengah", "lat": -0.8330, "lon": 119.9000},
            "Semayang": {"province": "Kalimantan Timur", "lat": -1.2675, "lon": 116.8275},
        }
        
        # Data rute perjalanan dengan frekuensi
        routes_data = [
            ("Lembar", "Padangbai", 81), ("Gilimanuk", "Ketapang", 69),
            ("Mamboro", "Semayang", 26), ("Ketapang", "Lembar", 5),
            ("Padangbai", "Sape", 4), ("Lombok", "Padangbai", 3),
            ("Bakauheni", "Merak", 2), ("Lembar", "Nusapenida", 2),
            ("Gili Trawangan", "Padangbai", 1), ("Ketapang", "Lombok", 1),
            ("Bima", "Ketapang", 1),
        ]
        
        max_count = max([r[2] for r in routes_data]) if routes_data else 1
        
        # BUAT 2 KOLOM: PETA (75%) + LEGEND (25%)
        col_map, col_legend = st.columns([3, 1])
        
        with col_map:
            m = folium.Map(location=[-3, 118], zoom_start=5, control_scale=True)
            
            # Marker pelabuhan
            for port, info in port_coords.items():
                folium.CircleMarker(
                    location=[info["lat"], info["lon"]],
                    radius=5,
                    color='#0E4A5A',
                    fill=True,
                    fill_color='#0E4A5A',
                    fill_opacity=0.6,
                    popup=f" {port}<br>{info['province']}",
                    weight=1.5,
                    tooltip=port
                ).add_to(m)
            
            # Garis rute dengan ketebalan proporsional
            for from_port, to_port, count in routes_data:
                if from_port in port_coords and to_port in port_coords:
                    from_coord = [port_coords[from_port]["lat"], port_coords[from_port]["lon"]]
                    to_coord = [port_coords[to_port]["lat"], port_coords[to_port]["lon"]]
                    weight = 2 + (count / max_count) * 8
                    # Warna: kuning untuk top 3, biru untuk lainnya
                    if count >= 26:
                        color = "#F4B400"  # KUNING untuk top 3
                    else:
                        color = "#0E4A5A"  # BIRU untuk lainnya
                    
                    folium.PolyLine(
                        locations=[from_coord, to_coord],
                        color=color,
                        weight=weight,
                        opacity=0.7,
                        tooltip=f" {from_port} → {to_port}<br> Frekuensi: {count} perjalanan"
                    ).add_to(m)
            
            folium_static(m, width=950, height=450)
        
        with col_legend:
            st.markdown("""
            <div style="background: white; border-radius: 10px; padding: 12px; border: 1px solid #ddd; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                <b style="color: #0E4A5A;"> KETERANGAN</b>
                <hr style="margin: 8px 0;">
                <div style="margin-bottom: 12px;">
                    <span style="color: #F4B400; font-weight: bold;">🟡 TOP 3 RUTE TERBANYAK</span><br>
                <div style="margin-bottom: 12px;">
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 6. TABEL KELUHAN DENGAN CONDITIONAL FORMATTING (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Top Keluhan Responden - ASDP</h4>', unsafe_allow_html=True)
        
        keluhan_asdp = pd.DataFrame({
            'Keluhan': [
                'Antrean (Antrean panjang saat membeli tiket, kemacetan saat memasuki kapal)',
                'Fasilitas (Toilet kotor, ruang tunggu panas, kapasitas kurang, air bersih kurang)',
                'Keamanan (Kehilangan barang, penipuan tiket)'
            ],
            'Persentase (%)': [36, 20, 8]
        })
        
        # CONDITIONAL FORMATTING DENGAN GRADASI KUNING
        styled_keluhan = (
            keluhan_asdp
            .style
            .background_gradient(
                subset=['Persentase (%)'],
                cmap='YlOrBr'
            )
            .format({'Persentase (%)': '{:.0f}%'})
        )
        st.dataframe(styled_keluhan, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    # ==================== UNTUK MODA LAIN ====================
        # ==================== KHUSUS MODA ANGKUTAN UMUM JALAN ====================
    elif selected == "Angkutan Umum Jalan":
        
        # 1. KPI 4 KOTAK
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">IKM ANGKUTAN UMUM JALAN</div>
                <div class="kpi-value">{IKM_DATA['Angkutan Umum Jalan']['value']:.2f}</div>
                <div class="kpi-category">{IKM_DATA['Angkutan Umum Jalan']['category']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">KATEGORI</div>
                <div class="kpi-value">{IKM_DATA['Angkutan Umum Jalan']['category']}</div>
                <div class="kpi-category">Indeks: {IKM_DATA['Angkutan Umum Jalan']['value']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBAIK</div>
                <div class="kpi-value">Prasarana</div>
                <div class="kpi-category">87.54</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBURUK</div>
                <div class="kpi-value">Manajemen</div>
                <div class="kpi-category">82.52</div>
            </div>
            """, unsafe_allow_html=True)
        
        # 2. BAR CHART NILAI ASPEK
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Analisis Kepuasan per Aspek - Angkutan Umum Jalan</h4>', unsafe_allow_html=True)
        
        aspek_aj = {"Prasarana": 87.54, "Sarana": 84.07, "Manajemen": 82.52}
        fig_aspect = go.Figure(data=[go.Bar(
            x=list(aspek_aj.keys()),
            y=list(aspek_aj.values()),
            marker_color=['#0E4A5A', '#F4B400', '#0E4A5A'],
            text=[f"{v:.2f}" for v in aspek_aj.values()],
            textposition='outside'
        )])
        fig_aspect.update_layout(
            height=300,
            yaxis_title="Indeks Kepuasan",
            yaxis_range=[75, 95],
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_aspect, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 3. TABEL INDIKATOR (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Instrumen dan Indikator Kepuasan - Angkutan Umum Jalan</h4>', unsafe_allow_html=True)
        
        indicator_data_aj = [
            {"No": 1, "Aspek": "Prasarana", "Indikator": "Kebersihan dan kenyamanan ruang tunggu terminal/halte", "Skor": 83.62},
            {"No": 2, "Aspek": "Prasarana", "Indikator": "Ketersediaan fasilitas umum di terminal/halte", "Skor": 84.85},
            {"No": 3, "Aspek": "Prasarana", "Indikator": "Pelayanan petugas di terminal/halte", "Skor": 91.55},
            {"No": 4, "Aspek": "Prasarana", "Indikator": "Keamanan di terminal/halte", "Skor": 91.53},
            {"No": 5, "Aspek": "Prasarana", "Indikator": "Kesesuaian kondisi fasilitas terminal dengan standar", "Skor": 91.88},
            {"No": 6, "Aspek": "Prasarana", "Indikator": "Kemudahan integrasi antar moda transportasi", "Skor": 81.81},
            {"No": 7, "Aspek": "Sarana", "Indikator": "Ketepatan waktu perjalanan", "Skor": 80.86},
            {"No": 8, "Aspek": "Sarana", "Indikator": "Kebersihan dan kenyamanan armada", "Skor": 84.87},
            {"No": 9, "Aspek": "Sarana", "Indikator": "Fasilitas pendukung di armada", "Skor": 83.21},
            {"No": 10, "Aspek": "Sarana", "Indikator": "Ketersediaan fasilitas keselamatan", "Skor": 84.63},
            {"No": 11, "Aspek": "Sarana", "Indikator": "Keamanan di armada selama perjalanan", "Skor": 85.15},
            {"No": 12, "Aspek": "Sarana", "Indikator": "Perilaku berkendara sopir dan awak kendaraan", "Skor": 85.67},
            {"No": 13, "Aspek": "Manajemen", "Indikator": "Kemudahan mendapatkan tiket saat Lebaran", "Skor": 85.39},
            {"No": 14, "Aspek": "Manajemen", "Indikator": "Kemudahan informasi rekayasa lalu lintas", "Skor": 79.33},
            {"No": 15, "Aspek": "Manajemen", "Indikator": "Keterjangkauan tarif angkutan umum", "Skor": 82.37},
            {"No": 16, "Aspek": "Manajemen", "Indikator": "Sosialisasi keselamatan", "Skor": 77.18},
            {"No": 17, "Aspek": "Manajemen", "Indikator": "Ketersediaan fasilitas Posko Lebaran", "Skor": 83.21},
            {"No": 18, "Aspek": "Manajemen", "Indikator": "Respon petugas terhadap pengaduan", "Skor": 83.71},
            {"No": 19, "Aspek": "Manajemen", "Indikator": "Pengaturan lalu lintas contra flow", "Skor": 83.79},
            {"No": 20, "Aspek": "Manajemen", "Indikator": "Optimalisasi penambahan gerbang/pintu tol", "Skor": 85.22},
        ]
        
        df_indicator_aj = pd.DataFrame(indicator_data_aj)
        
        styled_indicator_aj = (
            df_indicator_aj
            .style
            .background_gradient(
                subset=['Skor'],
                cmap='YlOrBr'
            )
            .format({'Skor': '{:.2f}'})
        )
        st.dataframe(styled_indicator_aj, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 4. ASAL TERMINAL - HORIZONTAL BAR CHART (SCROLL)
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Asal Terminal - Angkutan Umum Jalan</h4>', unsafe_allow_html=True)
            
            asal_terminal_data = {
               "Purabaya": 204,
                "Giwangan": 79,
                "Mangkang": 70,
                "Leuwipanjang": 66,
                "Kampung Melayu": 65,
                "Bawen": 55,
                "Kampung Rambutan": 42,
                "Pulogebang": 42,
                "Senen": 42,
                "Tirtonadi": 39,
                "Amplas": 35,
                "Mandalika": 30,
                "Mamboro": 20,
                "senen": 19,
                "Arjosari": 11,
                "Poris Plawad": 7,
                "Bungus": 6,
                "Kambang Putih": 6,
                "Bekasi": 4,
                "Menganti": 4,
                "Bandar Raya Payung Sekaki": 4,
                "Lebak Bulus": 4,
                "Jombang": 4,
                "Blitar": 3,
                "Mojokerto": 3,
                "Ginte Dompu": 3,
                "Madiun": 3,
                "Bojonegoro": 3,
                "Nganjuk": 3,
                "Sudirman": 2,
                "Rajabasa": 2,
                "Pulo Gadung": 2,
                "Purwodadi": 2,
                "kampung Rambutan": 2,
                "Kebumen": 2,
                "Kediri": 2,
                "Ngawi": 2,
                "Tawang Alun": 2,
                "Banyuwangi": 2,
                "Muara Enim": 1,
                "Sekayu": 1,
                "Purworejo": 1,
                "Tanah Abang": 1,
                "Karawang": 1,
                "Kalideres": 1,
                "Mengwi": 1,
                "Jatijajar": 1,
                "Gadang": 1,
                "Daya": 1,
                "Bulupitu": 1,
                "Guntur": 1,
                "Klari": 1,
                "Bayuangga": 1,
                "Sisemut": 1,
                "Colomadu": 1,
                "Baranangsiang": 1,
                "Malalayang": 1,
                "Batu Ampar": 1,
                "Wates": 1,
                "Kertosono": 1,
                "Pare": 1,
                "Tanjung Redeb": 1,
                "Grati": 1,
                "Pandaan": 1,
                "Mendolo": 1,
                "Pacitan": 1,
                "Sragen": 1,
                "Bulakamba": 1,
                "Situbondo": 1,
                "Depok": 1,
                "Gayatri": 1,
                "Seloaji": 1,
                "Tingkir": 1,
                "Palembang": 1,
                "Sampang": 1,
                "Lahat": 1,
                "Wonogiri": 1,
                "Jepara": 1,
                "Sumer Payung": 1,
                "Batu": 1,
                "Pemalang": 1,
                "Bukit Surungan": 1,
                "Jakarta Timur": 1,
                "Lamongan": 1,
                "Giri Adipura": 1,
                "Tawon": 1,
                "Senayan": 1,
                "Bunder": 1,
                "Jombor": 1,
                "Sukoharjo": 1,
                "Poris": 1,
                "Bumi Serpong Damai": 1
            }
            
            # Hitung total dan persentase
            total_asal = sum(asal_terminal_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_asal = sorted(asal_terminal_data.items(), key=lambda x: x[1], reverse=True)
            labels_asal = [item[0] for item in sorted_asal]
            values_asal = [item[1] for item in sorted_asal]
            percentages_asal = [(v / total_asal) * 100 for v in values_asal]
            
            # Buat bar chart horizontal
            fig_asal = go.Figure(data=[go.Bar(
                x=percentages_asal,
                y=labels_asal,
                orientation='h',
                marker_color='#0E4A5A',
                text=[f"{p:.1f}%" for p in percentages_asal],
                textposition='outside',
                textfont=dict(size=9)
            )])
            fig_asal.update_layout(
                height=500,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=9)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_asal) + 5]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=150, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_asal, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Tujuan Terminal - Angkutan Umum Jalan</h4>', unsafe_allow_html=True)
            
            tujuan_terminal_data = {
                        "Purabaya": 60,
                        "Tirtonadi": 40,
                        "Mangkang": 36,
                        "Rajabasa": 35,
                        "Pulogebang": 34,
                        "Alang-Alang Lebar": 32,
                        "Panyabungan": 31,
                        "Arjosari": 27,
                        "Batu Ampar": 21,
                        "Tawang Alun": 21,
                        "Giwangan": 20,
                        "Panorama": 19,
                        "Dara": 18,
                        "Leuwipanjang": 18,
                        "Cilacap": 16,
                        "Bangkalan": 16,
                        "Purboyo": 15,
                        "Seloaji": 15,
                        "Bulupitu": 13,
                        "Nganjuk": 12,
                        "Kebumen": 11,
                        "Subang": 10,
                        "Pakupatan": 10,
                        "Kepuhsari": 10,
                        "Mengwi": 9,
                        "Bekasi": 9,
                        "Brawijaya": 9,
                        "Bungurasih": 9,
                        "Tidar": 9,
                        "Wonogiri": 9,
                        "Poris Plawad": 8,
                        "Gayatri": 8,
                        "Brebes": 8,
                        "Ubung": 8,
                        "Bumiayu": 7,
                        "Indihiang": 7,
                        "Pacitan": 7,
                        "Lamongan": 7,
                        "Situbondo": 6,
                        "Kampung Rambutan": 6,
                        "Rajekwesi": 6,
                        "Baranangsiang": 6,
                        "Minak Koncar": 6,
                        "Tamanan": 6,
                        "Bandar Raya Payung Sekaki": 5,
                        "Trenggalek": 5,
                        "Mandalika": 5,
                        "Patria": 5,
                        "Bawen": 5,
                        "Bayuangga": 5,
                        "Mendolo": 5,
                        "Cikupa": 4,
                        "Sukabumi": 4,
                        "Guntur Melati": 4,
                        "Lebak Bulus": 4,
                        "Purworejo": 4,
                        "Pilangsari": 4,
                        "Pasirhayam": 4,
                        "Pare": 4,
                        "Tuban": 4,
                        "Padang Sidempuan": 4,
                        "Kertonegoro": 4,
                        "Cibitung": 4,
                        "Purwodadi": 4,
                        "Bandar Jaya": 3,
                        "Wonosari": 3,
                        "Cileunyi": 3,
                        "Pandaan": 3,
                        "Tegal": 3,
                        "Jepara": 3,
                        "Terboyo": 3,
                        "Leuwiliang": 3,
                        "Banjarnegara": 3,
                        "Kadubanen": 3,
                        "0": 3,
                        "Mandiraja": 3,
                        "Maospati": 3,
                        "Amplas": 3,
                        "Hargeulis": 2,
                        "Arya Wiraraja": 2,
                        "Kertajaya": 2,
                        "Ungaran": 2,
                        "Negara": 2,
                        "Sunggingan": 2,
                        "Sampang": 2,
                        "Bunder": 2,
                        "cepu": 2,
                        "Kembang Joyo": 2,
                        "Baturetno": 2,
                        "Batang": 2,
                        "Tingkir": 2,
                        "Gombong": 2,
                        "Pekalongan": 2,
                        "Bahurekso": 2,
                        "Cikarang": 2,
                        "Demak": 2,
                        "Cepu": 2,
                        "Mulyojati": 2,
                        "Ciakar": 2,
                        "Tawangmangu": 2,
                        "Jatijajar": 2,
                        "Alam Barajo": 2,
                        "Kertosono": 2,
                        "Secang": 2,
                        "Sumbawa": 2,
                        "Kuningan": 2,
                        "Jati Kudus": 2,
                        "Jombor": 2,
                        "Kutoarjo": 2,
                        "Sungai Kunjang": 2,
                        "Harjamukti": 2,
                        "Anak Air": 2,
                        "Ginte": 2,
                        "Maspati": 1,
                        "Empang": 1,
                        "Dompu": 1,
                        "Mrican": 1,
                        "Dara Bima": 1,
                        "Banyuangga": 1,
                        "Muara Labuh": 1,
                        "Nendagung": 1,
                        "Kudus": 1,
                        "Jajag": 1,
                        "KM 12": 1,
                        "Cilegon": 1,
                        "Kalibalok": 1,
                        "Ciganea": 1,
                        "Palur": 1,
                        "Pool Gubuk Kalung": 1,
                        "Surodakan": 1,
                        "Boroko": 1,
                        "Jatingaleh": 1,
                        "Banjaran": 1,
                        "Kaliwungu": 1,
                        "Landungsari": 1,
                        "Menggala": 1,
                        "Balarajo": 1,
                        "Gambut Barakat": 1,
                        "Karang Tinggi": 1,
                        "Pangkalan Balai": 1,
                        "R Soekarno": 1,
                        "Klaten": 1,
                        "Sungai Dareh": 1,
                        "Mandala": 1,
                        "Cirebon": 1,
                        "Klampok": 1,
                        "Salatiga": 1,
                        "Sebangkul": 1,
                        "Kalideres": 1,
                        "Tembesi": 1,
                        "Sadang": 1,
                        "Ir. Soekarno": 1,
                        "Karangjati": 1,
                        "Banyumanik": 1,
                        "Wonorejo": 1,
                        "Tanjung": 1,
                        "Genang": 1,
                        "Wates": 1,
                        "Kartasura": 1,
                        "Tanjungpandan": 1,
                        "Pemalang": 1,
                        "Bayung Lencir": 1,
                        "Godong": 1,
                        "Bimoku": 1,
                        "Brakan": 1,
                        "Tanamira": 1,
                        "Purbalingga": 1,
                        "Pasuruan": 1,
                        "Cikampek": 1,
                        "Klari": 1,
                        "Ketapang": 1,
                        "Terpadu Merak": 1,
                        "Ponorogo": 1
            }
            
            # Hitung total dan persentase
            total_tujuan = sum(tujuan_terminal_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_tujuan = sorted(tujuan_terminal_data.items(), key=lambda x: x[1], reverse=True)
            labels_tujuan = [item[0] for item in sorted_tujuan]
            values_tujuan = [item[1] for item in sorted_tujuan]
            percentages_tujuan = [(v / total_tujuan) * 100 for v in values_tujuan]
            
            # Buat bar chart horizontal
            fig_tujuan = go.Figure(data=[go.Bar(
                x=percentages_tujuan,
                y=labels_tujuan,
                orientation='h',
                marker_color='#0E4A5A',
                text=[f"{p:.1f}%" for p in percentages_tujuan],
                textposition='outside',
                textfont=dict(size=9)
            )])
            fig_tujuan.update_layout(
                height=500,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=9)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_tujuan) + 5]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=150, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_tujuan, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        # 5. PIE CHART MODA MENUJU TERMINAL
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Moda Menuju Terminal</h4>', unsafe_allow_html=True)
            
            moda_ke_terminal = {
                "Bus": 27.2, "Ojek Motor Online": 25.2, "Taksi Mobil Online": 21.3,
                "Motor Pribadi": 12.6, "Mobil Pribadi": 10.9, "KRL": 0.7
            }
            
            fig_masuk = go.Figure(data=[go.Pie(
                labels=[f"{k} ({v}%)" for k, v in moda_ke_terminal.items()],
                values=list(moda_ke_terminal.values()),
                marker=dict(colors=['#0E4A5A', '#1F6F8B', '#8EC1D6', '#F4B400', '#FFD166', '#E6E6E6']),
                textinfo='label+percent',
                textposition='auto',
                textfont=dict(size=11),  # HAPUS color='white'
                sort=False
            )])
            fig_masuk.update_layout(
                height=350,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                showlegend=False,
                margin=dict(l=10, r=10, t=10, b=10)
            )
            st.plotly_chart(fig_masuk, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Moda Menuju Lokasi Akhir</h4>', unsafe_allow_html=True)
            
            moda_dari_terminal = {
                "Ojek Motor Online": 25.9, "Mobil Pribadi": 22.7, "Motor Pribadi": 17.6,
                "Bus": 15.8, "Taksi Mobil Online": 14.5, "Jalan Kaki": 1.2
            }
            
            fig_keluar = go.Figure(data=[go.Pie(
                labels=[f"{k} ({v}%)" for k, v in moda_dari_terminal.items()],
                values=list(moda_dari_terminal.values()),
                marker=dict(colors=['#0E4A5A', '#1F6F8B', '#8EC1D6', '#F4B400', '#FFD166', '#E6E6E6']),
                textinfo='label+percent',
                textposition='auto',
                textfont=dict(size=11),  # HAPUS color='white'
                sort=False
            )])
            fig_keluar.update_layout(
                height=350,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                showlegend=False,
                margin=dict(l=10, r=10, t=10, b=10)
            )
            st.plotly_chart(fig_keluar, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # 6. PETA PERGERAKAN TERMINAL (LENGKAP DENGAN 430 RUTE)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Peta Pergerakan Terminal - Angkutan Umum Jalan</h4>', unsafe_allow_html=True)

        # ==================================================
        # KOORDINAT TERMINAL (LENGKAP)
        # ==================================================

        terminal_coords = {
            "Amplas": {"lat": 3.5850, "lon": 98.6630, "province": "Sumatera Utara"},
            "Panyabungan": {"lat": 0.8620, "lon": 99.5840, "province": "Sumatera Utara"},
            "Giwangan": {"lat": -7.8221, "lon": 110.3819, "province": "DI Yogyakarta"},
            "Rajabasa": {"lat": -5.3530, "lon": 105.2680, "province": "Lampung"},
            "Bawen": {"lat": -7.2320, "lon": 110.4420, "province": "Jawa Tengah"},
            "Mangkang": {"lat": -6.9830, "lon": 110.3660, "province": "Jawa Tengah"},
            "Purabaya": {"lat": -7.2750, "lon": 112.7310, "province": "Jawa Timur"},
            "Senen": {"lat": -6.1760, "lon": 106.8430, "province": "DKI Jakarta"},
            "Kampung Melayu": {"lat": -6.2340, "lon": 106.8570, "province": "DKI Jakarta"},
            "Leuwipanjang": {"lat": -6.9260, "lon": 107.5920, "province": "Jawa Barat"},
            "Kampung Rambutan": {"lat": -6.2620, "lon": 106.8640, "province": "DKI Jakarta"},
            "Pulogebang": {"lat": -6.1810, "lon": 106.9540, "province": "DKI Jakarta"},
            "Tirtonadi": {"lat": -7.5500, "lon": 110.8210, "province": "Jawa Tengah"},
            "Arjosari": {"lat": -7.9800, "lon": 112.6400, "province": "Jawa Timur"},
            "Batu Ampar": {"lat": -1.1800, "lon": 116.8500, "province": "Kalimantan Timur"},
            "Mamboro": {"lat": -1.2798, "lon": 119.9167, "province": "Sulawesi Tengah"},
            "Seloaji": {"lat": -7.5500, "lon": 110.5500, "province": "Jawa Tengah"},
            "Dara": {"lat": -8.5700, "lon": 116.1400, "province": "Nusa Tenggara Barat"},
            "Mandalika": {"lat": -8.8967, "lon": 116.3100, "province": "Nusa Tenggara Barat"},
            "Nganjuk": {"lat": -7.6000, "lon": 111.9000, "province": "Jawa Timur"},
            "Tawang Alun": {"lat": -8.0800, "lon": 113.2400, "province": "Jawa Timur"},
            "Panorama": {"lat": -6.3000, "lon": 106.8000, "province": "DKI Jakarta"},
            "Purboyo": {"lat": -7.5000, "lon": 112.7000, "province": "Jawa Timur"},
            "Alang-Alang Lebar": {"lat": -2.9900, "lon": 104.7600, "province": "Sumatera Selatan"},
            "Poris Plawad": {"lat": -6.1790, "lon": 106.6120, "province": "Banten"},
            "Bekasi": {"lat": -6.2333, "lon": 106.9833, "province": "Jawa Barat"},
            "Cilacap": {"lat": -7.7333, "lon": 109.0000, "province": "Jawa Tengah"},
            "Bangkalan": {"lat": -7.0500, "lon": 112.7500, "province": "Jawa Timur"},
            "Gayatri": {"lat": -7.5000, "lon": 110.7000, "province": "Jawa Tengah"},
            "Bungurasih": {"lat": -7.2800, "lon": 112.7300, "province": "Jawa Timur"},
            "Kepuhsari": {"lat": -7.8000, "lon": 110.8000, "province": "Jawa Tengah"},
            "Brawijaya": {"lat": -8.1500, "lon": 113.7000, "province": "Jawa Timur"},
            "Pacitan": {"lat": -8.2000, "lon": 111.1000, "province": "Jawa Timur"},
            "Lamongan": {"lat": -7.1167, "lon": 112.4167, "province": "Jawa Timur"},
            "Pakupatan": {"lat": -6.2500, "lon": 106.2000, "province": "Banten"},
            "Kebumen": {"lat": -7.6667, "lon": 109.6500, "province": "Jawa Tengah"},
            "Subang": {"lat": -6.5667, "lon": 107.7500, "province": "Jawa Barat"},
            "Mengwi": {"lat": -8.5333, "lon": 115.1667, "province": "Bali"},
            "Ubung": {"lat": -8.6333, "lon": 115.2000, "province": "Bali"},
            "Brebes": {"lat": -6.8667, "lon": 109.0500, "province": "Jawa Tengah"},
            "Bulupitu": {"lat": -7.4167, "lon": 109.2333, "province": "Jawa Tengah"},
            "Purworejo": {"lat": -7.7167, "lon": 110.0000, "province": "Jawa Tengah"},
            "Wonogiri": {"lat": -7.8167, "lon": 110.9167, "province": "Jawa Tengah"},
            "Trenggalek": {"lat": -8.0833, "lon": 111.7000, "province": "Jawa Timur"},
            "Patria": {"lat": -7.7500, "lon": 110.5000, "province": "Jawa Tengah"},
            "Rajekwesi": {"lat": -7.1667, "lon": 111.8833, "province": "Jawa Timur"},
            "Tuban": {"lat": -6.9000, "lon": 112.0500, "province": "Jawa Timur"},
            "Baranangsiang": {"lat": -6.6000, "lon": 106.8000, "province": "Jawa Barat"},
            "Situbondo": {"lat": -7.7000, "lon": 114.0500, "province": "Jawa Timur"},
            "Jombang": {"lat": -7.5500, "lon": 112.2333, "province": "Jawa Timur"},
            "Blitar": {"lat": -8.1000, "lon": 112.1500, "province": "Jawa Timur"},
            "Madiun": {"lat": -7.6167, "lon": 111.5167, "province": "Jawa Timur"},
            "Bojonegoro": {"lat": -7.1500, "lon": 111.8833, "province": "Jawa Timur"},
            "Cirebon": {"lat": -6.7167, "lon": 108.5667, "province": "Jawa Barat"},
            "Kuningan": {"lat": -6.9833, "lon": 108.4833, "province": "Jawa Barat"},
            "Tegal": {"lat": -6.8667, "lon": 109.1333, "province": "Jawa Tengah"},
            "Bumiayu": {"lat": -7.2500, "lon": 109.0000, "province": "Jawa Tengah"},
            "Pekalongan": {"lat": -6.8833, "lon": 109.6667, "province": "Jawa Tengah"},
            "Semarang": {"lat": -6.9667, "lon": 110.4167, "province": "Jawa Tengah"},
            "Yogyakarta": {"lat": -7.7956, "lon": 110.3695, "province": "DI Yogyakarta"},
            "Bandung": {"lat": -6.9175, "lon": 107.6191, "province": "Jawa Barat"},
            "Jakarta": {"lat": -6.2088, "lon": 106.8456, "province": "DKI Jakarta"},
            "Surabaya": {"lat": -7.2575, "lon": 112.7521, "province": "Jawa Timur"},
            "Medan": {"lat": 3.5952, "lon": 98.6722, "province": "Sumatera Utara"},
            "Palembang": {"lat": -2.9761, "lon": 104.7754, "province": "Sumatera Selatan"},
            "Padang Sidempuan": {"lat": 1.3730, "lon": 99.2720, "province": "Sumatera Utara"},
            "Bandar Raya Payung Sekaki": {"lat": -5.4580, "lon": 105.2600, "province": "Lampung"},
            "Bungus": {"lat": -1.0000, "lon": 100.4000, "province": "Sumatera Barat"},
            "Kambang Putih": {"lat": -8.1000, "lon": 113.0000, "province": "Jawa Timur"},
            "Menganti": {"lat": -7.3000, "lon": 112.6500, "province": "Jawa Timur"},
            "Lebak Bulus": {"lat": -6.2800, "lon": 106.7800, "province": "DKI Jakarta"},
            "Ginte Dompu": {"lat": -8.5300, "lon": 118.4800, "province": "Nusa Tenggara Barat"},
            "Sudirman": {"lat": -6.2000, "lon": 106.8000, "province": "DKI Jakarta"},
            "Pulo Gadung": {"lat": -6.1900, "lon": 106.8900, "province": "DKI Jakarta"},
            "Purwodadi": {"lat": -7.0833, "lon": 110.9167, "province": "Jawa Tengah"},
            "Tidar": {"lat": -7.2500, "lon": 112.7500, "province": "Jawa Timur"},
            "Baturetno": {"lat": -7.8000, "lon": 110.9000, "province": "Jawa Tengah"},
            "Tingkir": {"lat": -7.3500, "lon": 110.4500, "province": "Jawa Tengah"},
            "Anak Air": {"lat": -0.9000, "lon": 100.3500, "province": "Sumatera Barat"},
            "Kertajaya": {"lat": -7.5500, "lon": 112.6500, "province": "Jawa Timur"},
            "Jombor": {"lat": -7.7500, "lon": 110.4000, "province": "DI Yogyakarta"},
            "Mendolo": {"lat": -7.5000, "lon": 110.5000, "province": "Jawa Tengah"},
            "Cibitung": {"lat": -6.2500, "lon": 106.9800, "province": "Jawa Barat"},
            "Cileunyi": {"lat": -6.9300, "lon": 107.7500, "province": "Jawa Barat"},
            "Cikupa": {"lat": -6.2300, "lon": 106.5000, "province": "Banten"},
            "Kertosono": {"lat": -7.6000, "lon": 112.1000, "province": "Jawa Timur"},
            "Sukabumi": {"lat": -6.9167, "lon": 106.9167, "province": "Jawa Barat"},
            "Guntur Melati": {"lat": -6.3000, "lon": 106.9500, "province": "Jawa Barat"},
            "Leuwiliang": {"lat": -6.6000, "lon": 106.6333, "province": "Jawa Barat"},
            "Pilangsari": {"lat": -7.1000, "lon": 109.0000, "province": "Jawa Tengah"},
            "Pasirhayam": {"lat": -6.5000, "lon": 107.0000, "province": "Jawa Barat"},
            "Pare": {"lat": -7.7667, "lon": 112.2000, "province": "Jawa Timur"},
            "Padang": {"lat": -0.9471, "lon": 100.4172, "province": "Sumatera Barat"},
            "Bandar Jaya": {"lat": -5.2000, "lon": 105.2000, "province": "Lampung"},
            "Wonosari": {"lat": -7.9667, "lon": 110.6000, "province": "DI Yogyakarta"},
            "Tamanan": {"lat": -7.6500, "lon": 111.5500, "province": "Jawa Timur"},
            "Indihiang": {"lat": -7.3167, "lon": 108.1833, "province": "Jawa Barat"},
            "Maospati": {"lat": -7.6000, "lon": 111.5333, "province": "Jawa Timur"},
            "Mulyojati": {"lat": -7.5000, "lon": 109.5000, "province": "Jawa Tengah"},
            "Ciakar": {"lat": -7.3000, "lon": 108.4000, "province": "Jawa Barat"},
            "Tawangmangu": {"lat": -7.6500, "lon": 111.1000, "province": "Jawa Tengah"},
            "Karang Tinggi": {"lat": -3.7500, "lon": 102.4500, "province": "Bengkulu"},
            "Pangkalan Balai": {"lat": -3.1000, "lon": 104.7500, "province": "Sumatera Selatan"},
            "Klaten": {"lat": -7.7000, "lon": 110.6000, "province": "Jawa Tengah"},
            "Cepu": {"lat": -7.1500, "lon": 111.5833, "province": "Jawa Tengah"},
            "Demak": {"lat": -6.9000, "lon": 110.6333, "province": "Jawa Tengah"},
            "Kutoarjo": {"lat": -7.7167, "lon": 110.0000, "province": "Jawa Tengah"},
            "Gombong": {"lat": -7.6000, "lon": 109.5000, "province": "Jawa Tengah"},
            "Pemalang": {"lat": -6.8833, "lon": 109.3667, "province": "Jawa Tengah"},
            "Batang": {"lat": -6.9000, "lon": 109.7333, "province": "Jawa Tengah"},
            "Kudus": {"lat": -6.8000, "lon": 110.8333, "province": "Jawa Tengah"},
            "Jepara": {"lat": -6.6000, "lon": 110.6667, "province": "Jawa Tengah"},
            "Purwokerto": {"lat": -7.4167, "lon": 109.2333, "province": "Jawa Tengah"},
            "Cikarang": {"lat": -6.2500, "lon": 107.1500, "province": "Jawa Barat"},
            "R Soekarno": {"lat": -7.5500, "lon": 111.0000, "province": "Jawa Tengah"},
            "KM 12": {"lat": -6.2000, "lon": 106.9000, "province": "DKI Jakarta"},
            "Klari": {"lat": -6.3500, "lon": 107.3500, "province": "Jawa Barat"},
            "Sampang": {"lat": -7.2000, "lon": 113.2500, "province": "Jawa Timur"},
            "Bayuangga": {"lat": -7.5000, "lon": 112.6500, "province": "Jawa Timur"},
            "Sekayu": {"lat": -2.9000, "lon": 103.7500, "province": "Sumatera Selatan"},
            "Terboyo": {"lat": -6.9500, "lon": 110.4000, "province": "Jawa Tengah"},
            "Tanah Abang": {"lat": -6.2000, "lon": 106.8000, "province": "DKI Jakarta"},
            "Kalideres": {"lat": -6.1500, "lon": 106.7000, "province": "DKI Jakarta"},
            "Pinang": {"lat": -6.3000, "lon": 106.8000, "province": "Banten"},
            "Merak": {"lat": -5.9300, "lon": 106.0300, "province": "Banten"},
            "Bakauheni": {"lat": -5.8600, "lon": 105.7500, "province": "Lampung"},
            "Cilegon": {"lat": -6.0200, "lon": 106.0200, "province": "Banten"},
            "Rangkasbitung": {"lat": -6.3500, "lon": 106.2500, "province": "Banten"},
            "Pandeglang": {"lat": -6.3200, "lon": 106.1000, "province": "Banten"},
            "Serang": {"lat": -6.1200, "lon": 106.1500, "province": "Banten"},
            "Tangerang": {"lat": -6.1800, "lon": 106.6300, "province": "Banten"},
            "Cileungsi": {"lat": -6.4800, "lon": 106.9500, "province": "Jawa Barat"},
            "Karawang": {"lat": -6.3000, "lon": 107.3000, "province": "Jawa Barat"},
            "Garut": {"lat": -7.2167, "lon": 107.9000, "province": "Jawa Barat"},
            "Tasikmalaya": {"lat": -7.3500, "lon": 108.2000, "province": "Jawa Barat"},
            "Ciamis": {"lat": -7.3333, "lon": 108.3500, "province": "Jawa Barat"},
            "Banjar": {"lat": -7.3667, "lon": 108.5333, "province": "Jawa Barat"},
            "Majalengka": {"lat": -6.8333, "lon": 108.2167, "province": "Jawa Barat"},
            "Sumedang": {"lat": -6.8500, "lon": 107.9167, "province": "Jawa Barat"},
            "Cimahi": {"lat": -6.8833, "lon": 107.5333, "province": "Jawa Barat"},
            "Bogor": {"lat": -6.5944, "lon": 106.7892, "province": "Jawa Barat"},
            "Depok": {"lat": -6.3944, "lon": 106.8229, "province": "Jawa Barat"},
            "Bekasi": {"lat": -6.2333, "lon": 106.9833, "province": "Jawa Barat"},
            "Cikampek": {"lat": -6.4000, "lon": 107.4500, "province": "Jawa Barat"},
        }

        # ==================================================
        # RUTE LENGKAP (430 DATA)
        # ==================================================

        routes_data = [
            ("Amplas", "Panyabungan", 30),
            ("Batu Ampar", "Mamboro", 20),
            ("Arjosari", "Purabaya", 20),
            ("Purabaya", "Tirtonadi", 18),
            ("Purabaya", "Seloaji", 15),
            ("Dara", "Mandalika", 15),
            ("Mangkang", "Purabaya", 14),
            ("Nganjuk", "Purabaya", 14),
            ("Giwangan", "Rajabasa", 13),
            ("Giwangan", "Panorama", 13),
            ("Purabaya", "Tawang Alun", 13),
            ("Giwangan", "Purabaya", 12),
            ("Pulogebang", "Purabaya", 11),
            ("Alang-Alang Lebar", "Giwangan", 11),
            ("Mangkang", "Pulogebang", 10),
            ("Purabaya", "Purboyo", 10),
            ("Alang-Alang Lebar", "Kampung Melayu", 10),
            ("Cilacap", "Kampung Rambutan", 10),
            ("Mangkang", "Rajabasa", 9),
            ("Mangkang", "senen", 8),
            ("Lamongan", "Purabaya", 7),
            ("Gayatri", "Purabaya", 7),
            ("Bungurasih", "Purabaya", 7),
            ("Pulogebang", "Tirtonadi", 7),
            ("Leuwipanjang", "Pulogebang", 7),
            ("Leuwipanjang", "Purabaya", 7),
            ("Kepuhsari", "Purabaya", 7),
            ("Bawen", "Kebumen", 6),
            ("Bangkalan", "Purabaya", 6),
            ("Giwangan", "Poris Plawad", 6),
            ("Brawijaya", "Tirtonadi", 6),
            ("Pacitan", "Purabaya", 6),
            ("Kampung Rambutan", "Leuwipanjang", 6),
            ("Leuwipanjang", "Mengwi", 5),
            ("Giwangan", "Pakupatan", 5),
            ("Giwangan", "Pulogebang", 5),
            ("Alang-Alang Lebar", "Senen", 5),
            ("Purabaya", "Trenggalek", 4),
            ("Bandar Raya Payung Sekaki", "Bawen", 4),
            ("Leuwipanjang", "Rajabasa", 4),
            ("Baranangsiang", "Leuwipanjang", 4),
            ("Purabaya", "Rajekwesi", 4),
            ("Bawen", "Bulupitu", 4),
            ("Patria", "Purabaya", 4),
            ("Kampung Melayu", "Mangkang", 4),
            ("Mandalika", "Purabaya", 4),
            ("Amplas", "Padang Sidempuan", 4),
            ("Mangkang", "Poris Plawad", 4),
            ("Senen", "Subang", 4),
            ("Cilacap", "Kampung Melayu", 4),
            ("Bekasi", "Leuwipanjang", 4),
            ("Purabaya", "Tuban", 4),
            ("Kampung Melayu", "Subang", 4),
            ("Leuwipanjang", "Mangkang", 4),
            ("Mangkang", "Pakupatan", 3),
            ("Brawijaya", "Purabaya", 3),
            ("Banjarnegara", "Bawen", 3),
            ("Kampung Rambutan", "Kebumen", 3),
            ("Pare", "Purabaya", 3),
            ("Lebak Bulus", "Leuwipanjang", 3),
            ("Leuwiliang", "Leuwipanjang", 3),
            ("Bawen", "Brebes", 3),
            ("Purabaya", "Tamanan", 3),
            ("Leuwipanjang", "Ubung", 3),
            ("Panorama", "Senen", 3),
            ("Indihiang", "Leuwipanjang", 3),
            ("Blitar", "Purabaya", 3),
            ("Giwangan", "Wonogiri", 3),
            ("Jombang", "Purabaya", 3),
            ("Giwangan", "Leuwipanjang", 3),
            ("Bangkalan", "Pulogebang", 3),
            ("Tirtonadi", "Tirtonadi", 3),
            ("Ginte Dompu", "Mandalika", 3),
            ("Bungus", "Pulogebang", 3),
            ("Giwangan", "Tirtonadi", 3),
            ("Bawen", "Tirtonadi", 3),
            ("Brebes", "Kampung Rambutan", 3),
            ("Bulupitu", "Kampung Rambutan", 3),
            ("Kampung Rambutan", "Rajabasa", 3),
            ("Kampung Melayu", "Pasirhayam", 3),
            ("Bayuangga", "Purabaya", 3),
            ("Maospati", "Purabaya", 3),
            ("Bekasi", "Purabaya", 3),
            ("Bawen", "Purworejo", 3),
            ("Alang-Alang Lebar", "Mangkang", 3),
            ("Bungus", "Rajabasa", 2),
            ("Arjosari", "Kampung Rambutan", 2),
            ("Bandar Jaya", "Giwangan", 2),
            ("Bawen", "Kuningan", 2),
            ("0", "Pulogebang", 2),
            ("Mangkang", "Senen", 2),
            ("Tirtonadi", "senen", 2),
            ("Ginte", "Mandalika", 2),
            ("Tirtonadi", "Wonogiri", 2),
            ("Bawen", "Kutoarjo", 2),
            ("Kampung Melayu", "Panorama", 2),
            ("Kampung Rambutan", "Pulogebang", 2),
            ("Guntur Melati", "Kampung Melayu", 2),
            ("Pulogebang", "Sampang", 2),
            ("Bandar Raya Payung Sekaki", "Giwangan", 2),
            ("Bawen", "Leuwipanjang", 2),
            ("Cibitung", "Mangkang", 2),
            ("Cileunyi", "Mangkang", 2),
            ("Purabaya", "Tidar", 2),
            ("Baturetno", "Tirtonadi", 2),
            ("Giwangan", "Mengwi", 2),
            ("Alang-Alang Lebar", "Bawen", 2),
            ("Gayatri", "Mangkang", 2),
            ("Giwangan", "Kebumen", 2),
            ("Purabaya", "senen", 2),
            ("Giwangan", "Wonosari", 2),
            ("Arjosari", "Giwangan", 2),
            ("Tingkir", "senen", 2),
            ("Anak Air", "Kampung Melayu", 2),
            ("Kampung Melayu", "Rajabasa", 2),
            ("Arjosari", "Tirtonadi", 2),
            ("Kampung Melayu", "Tidar", 2),
            ("Kertajaya", "Purabaya", 2),
            ("Jombor", "Leuwipanjang", 2),
            ("Bangkalan", "Mangkang", 2),
            ("Giwangan", "Mendolo", 2),
            ("Mengwi", "Purabaya", 2),
            ("Situbondo", "Tirtonadi", 2),
            ("Lebak Bulus", "Mangkang", 2),
            ("Tawangmangu", "Tirtonadi", 2),
            ("Demak", "Senen", 2),
            ("Senen", "Tidar", 2),
            ("Guntur Melati", "Senen", 2),
            ("Bekasi", "Ungaran", 2),
            ("Cikupa", "Mangkang", 2),
            ("Giwangan", "Kampung Rambutan", 2),
            ("Kampung Rambutan", "Purabaya", 2),
            ("Kampung Melayu", "Tawang Alun", 2),
            ("Arya Wiraraja", "Purabaya", 2),
            ("Kampung Melayu", "Mandiraja", 2),
            ("Leuwipanjang", "Sukabumi", 2),
            ("Arjosari", "Mandalika", 2),
            ("Pilangsari", "Tirtonadi", 2),
            ("Purabaya", "Wonogiri", 2),
            ("Cepu", "Purabaya", 2),
            ("Amplas", "Kampung Melayu", 2),
            ("Kertonegoro", "Purabaya", 2),
            ("Cikarang", "Leuwipanjang", 2),
            ("Hargeulis", "Kampung Rambutan", 2),
            ("Indihiang", "Kampung Melayu", 2),
            ("Bumiayu", "Tirtonadi", 2),
            ("Madiun", "Purabaya", 2),
        ]

        # ==================================================
        # TAMBAHKAN SISA RUTE FREKUENSI 1 (sebagian dari 430 data)
        # ==================================================

        routes_frekuensi_1 = [
            ("Purwodadi", "senen", 1), ("Bumiayu", "Sekayu", 1), ("Palur", "Pulogebang", 1),
            ("Bawen", "Terboyo", 1), ("Kembang Joyo", "senen", 1), ("Kalideres", "Panyabungan", 1),
            ("Amplas", "Bandar Raya Payung Sekaki", 1), ("Bawen", "Jepara", 1), ("Karawang", "Mangkang", 1),
            ("Tanah Abang", "cepu", 1), ("Mangkang", "Sunggingan", 1), ("Kertonegoro", "Mangkang", 1),
            ("Bojonegoro", "Purbalingga", 1), ("Mangkang", "Tegal", 1), ("Daya", "Kembang Joyo", 1),
            ("Gombong", "Mangkang", 1), ("Empang", "Mandalika", 1), ("Bayung Lencir", "Mangkang", 1),
            ("Pandaan", "Purabaya", 1), ("Mangkang", "Situbondo", 1), ("Gadang", "Tirtonadi", 1),
            ("Jatijajar", "Pekalongan", 1), ("Jajag", "Tirtonadi", 1), ("Pulogebang", "Trenggalek", 1),
            ("Bawen", "Kudus", 1), ("Arjosari", "Bangkalan", 1), ("Pulogebang", "Ubung", 1),
            ("Rajabasa", "Senen", 1), ("Giwangan", "Mulyojati", 1), ("Bawen", "Cirebon", 1),
            ("Panorama", "Pulogebang", 1), ("Kertosono", "Mangkang", 1), ("Patria", "Pulogebang", 1),
            ("Giwangan", "Situbondo", 1), ("Pool Gubuk Kalung", "Pulogebang", 1), ("Jepara", "Kampung Melayu", 1),
            ("Banyuwangi", "Mandiraja", 1), ("Klari", "Tirtonadi", 1), ("KM 12", "Pulogebang", 1),
            ("Genang", "Pulogebang", 1), ("Kadubanen", "Purabaya", 1), ("Bojonegoro", "Tawang Alun", 1),
            ("Muara Enim", "Pulogebang", 1), ("Mandala", "Poris Plawad", 1), ("Bayuangga", "Mangkang", 1),
            ("Bulupitu", "Mangkang", 1), ("Batang", "Mangkang", 1), ("Pulogebang", "Tawang Alun", 1),
            ("Mangkang", "Seloaji", 1), ("Minak Koncar", "Mojokerto", 1), ("Minak Koncar", "Purabaya", 1),
            ("Baranangsiang", "Nendagung", 1), ("Kampung Rambutan", "Tegal", 1), ("Dompu", "Mandalika", 1),
            ("Leuwipanjang", "Poris Plawad", 1), ("Poris", "Poris Plawad", 1), ("Bulupitu", "Tirtonadi", 1),
            ("Rajekwesi", "Tawang Alun", 1), ("Bumiayu", "Mangkang", 1), ("Menganti", "Purboyo", 1),
            ("Mangkang", "Purworejo", 1), ("Mangkang", "Purboyo", 1), ("Dara Bima", "Mandalika", 1),
            ("Cibitung", "Colomadu", 1), ("Pekalongan", "Rajabasa", 1), ("Giwangan", "Mangkang", 1),
            ("Kebumen", "Mangkang", 1), ("Purabaya", "Senen", 1), ("Bungus", "Muara Labuh", 1),
            ("Banyuwangi", "Giwangan", 1), ("Cikupa", "Kampung Melayu", 1), ("Baranangsiang", "Giwangan", 1),
            ("Bandar Jaya", "Poris Plawad", 1), ("Leuwipanjang", "kampung Rambutan", 1), ("Purboyo", "Senen", 1),
            ("Secang", "Senen", 1), ("Mandalika", "Sumbawa", 1), ("Senen", "Sunggingan", 1),
            ("Mangkang", "Pasirhayam", 1), ("Kampung Rambutan", "Palembang", 1), ("Kampung Melayu", "Karang Tinggi", 1),
            ("Baranangsiang", "Mangkang", 1), ("Cibitung", "Purabaya", 1), ("Jati Kudus", "Senen", 1),
            ("Bumiayu", "Kampung Rambutan", 1), ("Arjosari", "kampung Rambutan", 1), ("Bangkalan", "Kampung Rambutan", 1),
            ("Bulakamba", "Kampung Rambutan", 1), ("Bawen", "Menggala", 1), ("Leuwipanjang", "Terpadu Merak", 1),
            ("Bawen", "Tidar", 1), ("Bahurekso", "Kampung Rambutan", 1), ("Cilacap", "Senen", 1),
            ("Mendolo", "Senen", 1), ("Batu Ampar", "Sungai Kunjang", 1), ("Bawen", "Subang", 1),
            ("Giwangan", "Kepuhsari", 1), ("Dara", "Senen", 1), ("Bulupitu", "Senen", 1),
            ("Bawen", "Cilacap", 1), ("Bawen", "Bekasi", 1), ("Bawen", "Harjamukti", 1),
            ("Bawen", "Tawang Alun", 1), ("Bawen", "Secang", 1), ("Gambut Barakat", "Senen", 1),
            ("Pakupatan", "Senen", 1), ("Kaliwungu", "senen", 1), ("Kampung Melayu", "Leuwipanjang", 1),
            ("Cikupa", "Kampung Rambutan", 1), ("Bulupitu", "Sragen", 1), ("Mangkang", "Tirtonadi", 1),
            ("Landungsari", "Mangkang", 1), ("Amplas", "Senen", 1), ("Minak Koncar", "Senen", 1),
            ("Senen", "Tawang Alun", 1), ("Tirtonadi", "Wates", 1), ("Kampung Melayu", "Pangkalan Balai", 1),
            ("Purboyo", "Tirtonadi", 1), ("Ketapang", "Tirtonadi", 1), ("Kertosono", "Tirtonadi", 1),
            ("Pare", "Tirtonadi", 1), ("Sungai Kunjang", "Tanjung Redeb", 1), ("Senen", "Sukabumi", 1),
            ("Kartasura", "Lebak Bulus", 1), ("Grati", "Tirtonadi", 1), ("Giwangan", "Sukabumi", 1),
            ("Banyumanik", "Leuwipanjang", 1), ("Giwangan", "Jatijajar", 1), ("Brebes", "Guntur", 1),
            ("Kepuhsari", "Pandaan", 1), ("Arjosari", "Purboyo", 1), ("Arjosari", "Bekasi", 1),
            ("Mendolo", "Wonogiri", 1), ("Brebes", "Kampung Melayu", 1), ("Mangkang", "Negara", 1),
            ("Kampung Melayu", "Mendolo", 1), ("Dara", "Kampung Melayu", 1), ("Purworejo", "Wonogiri", 1),
            ("Indihiang", "Mangkang", 1), ("Kalibalok", "Mangkang", 1), ("Bahurekso", "Sisemut", 1),
            ("Cikampek", "Mangkang", 1), ("Bawen", "Gombong", 1), ("Tirtonadi", "Wonorejo", 1),
            ("Boroko", "Malalayang", 1), ("Bawen", "Jatingaleh", 1), ("Kalideres", "Leuwipanjang", 1),
            ("Bumi Serpong Damai", "Mangkang", 1), ("Purwodadi", "Senayan", 1), ("Leuwipanjang", "Terboyo", 1),
            ("Leuwipanjang", "Tidar", 1), ("Arjosari", "Bungurasih", 1), ("Kampung Melayu", "Minak Koncar", 1),
            ("Ir. Soekarno", "Kampung Melayu", 1), ("Kampung Melayu", "Purabaya", 1), ("Sukoharjo", "Tirtonadi", 1),
            ("Arjosari", "Pandaan", 1), ("Bawen", "Jombor", 1), ("Banjaran", "Bawen", 1),
            ("Bawen", "Klaten", 1), ("Kampung Rambutan", "Pasuruan", 1), ("Kertosono", "Purabaya", 1),
            ("Arjosari", "Leuwipanjang", 1), ("Pulogebang", "R Soekarno", 1), ("Bumiayu", "Senen", 1),
            ("Senen", "Wates", 1), ("Bayuangga", "Senen", 1), ("Menganti", "Pare", 1),
            ("Bandar Raya Payung Sekaki", "Senen", 1), ("Ciakar", "Senen", 1), ("Kadubanen", "Senen", 1),
            ("Bawen", "Karangjati", 1), ("Kertonegoro", "Tirtonadi", 1), ("Bawen", "Tembesi", 1),
            ("Dara", "Purabaya", 1), ("Pemalang", "Pulogebang", 1), ("Leuwipanjang", "Sadang", 1),
            ("Bawen", "Mendolo", 1), ("Ponorogo", "Pulogebang", 1), ("Batu Ampar", "Tawon", 1),
            ("Leuwipanjang", "Pilangsari", 1), ("Mrican", "Pulogebang", 1), ("Ngawi", "Purabaya", 1),
            ("Bayuangga", "Kampung Melayu", 1), ("Bulupitu", "Leuwipanjang", 1), ("Purwodadi", "Tirtonadi", 1),
            ("Menganti", "Tirtonadi", 1), ("Pulogebang", "Sebangkul", 1), ("Bandar Raya Payung Sekaki", "Kampung Melayu", 1),
            ("Subang", "Sudirman", 1), ("Klari", "Leuwipanjang", 1), ("Kampung Melayu", "Tanjungpandan", 1),
            ("Alam Barajo", "Pulo Gadung", 1), ("Leuwipanjang", "Tirtonadi", 1), ("Jati Kudus", "Leuwipanjang", 1),
            ("Bungurasih", "Madiun", 1), ("Bangkalan", "Bunder", 1), ("Jatijajar", "Purabaya", 1),
            ("Kambang Putih", "Purabaya", 1), ("Sumbawa", "senen", 1), ("Bojonegoro", "Purabaya", 1),
            ("Bunder", "Situbondo", 1), ("Rajabasa", "Tegal", 1), ("Depok", "Mangkang", 1),
            ("Kepuhsari", "Tirtonadi", 1), ("Jepara", "Pulo Gadung", 1), ("Alam Barajo", "Leuwipanjang", 1),
            ("Bawen", "Cilegon", 1), ("Maspati", "Pulogebang", 1), ("Alang-Alang Lebar", "Kampung Rambutan", 1),
            ("Ciakar", "Kampung Melayu", 1), ("Pulogebang", "Surodakan", 1), ("Kediri", "Ubung", 1),
            ("Ciganea", "Mangkang", 1), ("Cileunyi", "Lebak Bulus", 1), ("Balarajo", "Pulogebang", 1),
            ("Kadubanen", "Kampung Melayu", 1), ("Bekasi", "Mangkang", 1), ("Mangkang", "Mulyojati", 1),
            ("Purabaya", "Tingkir", 1), ("Bulupitu", "Pulogebang", 1), ("Bawen", "Salatiga", 1),
            ("Arjosari", "Lahat", 1), ("Bawen", "Mangkang", 1), ("Minak Koncar", "Tirtonadi", 1),
            ("Negara", "Purabaya", 1), ("Arjosari", "Mojokerto", 1), ("Leuwipanjang", "Pakupatan", 1),
            ("Godong", "Leuwipanjang", 1), ("Mojokerto", "Purabaya", 1), ("Kambang Putih", "Pulogebang", 1),
            ("Mandalika", "Tanamira", 1), ("Mandalika", "Sumer Payung", 1), ("Bawen", "Klampok", 1),
            ("Leuwipanjang", "Tanjung", 1), ("cepu", "senen", 1), ("Kampung Melayu", "Pulogebang", 1),
            ("Harjamukti", "Purabaya", 1), ("Pacitan", "Tirtonadi", 1), ("Indihiang", "Pulogebang", 1),
            ("Kampung Melayu", "Mengwi", 1), ("Jombang", "Tawang Alun", 1), ("Bimoku", "Mandalika", 1),
            ("Jepara", "Tamanan", 1), ("Pandaan", "Sampang", 1), ("Banyuangga", "Pulogebang", 1),
            ("Bawen", "Rajekwesi", 1), ("Leuwipanjang", "Sudirman", 1), ("Kampung Melayu", "Kebumen", 1),
            ("Bangkalan", "Kambang Putih", 1), ("Nganjuk", "Ubung", 1), ("Kampung Melayu", "Ubung", 1),
            ("Kampung Rambutan", "Purwodadi", 1), ("Kampung Melayu", "Wonosari", 1), ("Purabaya", "Rajabasa", 1),
            ("Bangkalan", "Ngawi", 1), ("Pacitan", "Tawang Alun", 1), ("Bawen", "Brakan", 1),
            ("Purabaya", "Purabaya", 1), ("Kambang Putih", "Ubung", 1), ("Bunder", "Purabaya", 1),
            ("Kediri", "Pulogebang", 1), ("Purabaya", "Situbondo", 1), ("Kambang Putih", "Situbondo", 1),
            ("Pemalang", "Purabaya", 1), ("Bekasi", "Bulupitu", 1), ("Arjosari", "Kampung Melayu", 1),
            ("Purabaya", "Purwodadi", 1), ("0", "Mandalika", 1), ("Giwangan", "Mandalika", 1),
            ("Bukit Surungan", "Sungai Dareh", 1), ("Minak Koncar", "Poris Plawad", 1), ("Jakarta Timur", "Mangkang", 1),
            ("Lebak Bulus", "Tidar", 1), ("Batang", "Purwodadi", 1), ("Lamongan", "Tamanan", 1),
            ("Pilangsari", "Purabaya", 1), ("Mangkang", "Wonogiri", 1), ("Kambang Putih", "Tawang Alun", 1),
            ("Bumiayu", "Giri Adipura", 1), ("Menganti", "Tamanan", 1), ("Batu", "Purabaya", 1),
            ("Purabaya", "Terboyo", 1),
        ]

        # Gabungkan semua rute
        all_routes = routes_data + routes_frekuensi_1

        # ==================================================
        # BUAT PETA
        # ==================================================

        max_count = max([r[2] for r in all_routes]) if all_routes else 1

        # BUAT 2 KOLOM: PETA + LEGEND
        col_map, col_legend = st.columns([3, 1])

        with col_map:
            m_terminal = folium.Map(location=[-3, 118], zoom_start=5)

            # Marker untuk semua terminal
            for terminal, info in terminal_coords.items():
                folium.CircleMarker(
                    location=[info["lat"], info["lon"]],
                    radius=4,
                    color='#0E4A5A',
                    fill=True,
                    fill_color='#0E4A5A',
                    fill_opacity=0.5,
                    popup=f"<b>{terminal}</b><br>{info.get('province', '')}",
                    weight=1.2,
                    tooltip=terminal
                ).add_to(m_terminal)

            # Garis rute (dengan warna berbeda berdasarkan frekuensi)
            for from_term, to_term, count in all_routes:
                if from_term in terminal_coords and to_term in terminal_coords:
                    from_coord = [terminal_coords[from_term]["lat"], terminal_coords[from_term]["lon"]]
                    to_coord = [terminal_coords[to_term]["lat"], terminal_coords[to_term]["lon"]]
                    
                    # Ketebalan garis proporsional dengan frekuensi
                    weight = 1 + (count / max_count) * 4
                    
                    # Warna berdasarkan frekuensi
                    if count >= 20:
                        line_color = '#F4B400'  # KUNING (frekuensi tinggi)
                    elif count >= 10:
                        line_color = '#0E4A5A'  # BIRU (frekuensi sedang)
                    elif count >= 5:
                        line_color = '#0E4A5A'  # BIRU (frekuensi rendah)
                    else:
                        line_color = '#0E4A5A'  # BIRU (frekuensi sangat rendah)
                    
                    folium.PolyLine(
                        locations=[from_coord, to_coord],
                        color=line_color,
                        weight=weight,
                        opacity=0.5,
                        tooltip=f"{from_term} → {to_term}<br> Frekuensi: {count}"
                    ).add_to(m_terminal)
            
            folium_static(m_terminal, width=950, height=450)

        with col_legend:
            st.markdown("""
            <div style="background: white; border-radius: 10px; padding: 12px; border: 1px solid #ddd; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                <b style="color: #0E4A5A;"> KETERANGAN</b>
                <hr style="margin: 8px 0;">
                <div style="margin-bottom: 12px;">
                    <span style="color: #F4B400; font-weight: bold;">🟡 TOP 3 RUTE TERBANYAK</span><br>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)
                
        # 7. TABEL KELUHAN (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Top Keluhan Responden - Angkutan Umum Jalan</h4>', unsafe_allow_html=True)
        
        keluhan_aj = pd.DataFrame({
            'Keluhan': [
                'Manajemen Lalu Lintas & Kemacetan',
                'Ketepatan Waktu (Kedatangan & keberangkatan tidak sesuai jadwal)',
                'Calo (Calo tiket dan porter masih marak)',
                'Pelayanan Informasi',
                'Infrastruktur & Kondisi Jalan'
            ],
            'Persentase (%)': [18, 14, 8, 6, 3]
        })
        
        styled_keluhan_aj = (
            keluhan_aj
            .style
            .background_gradient(
                subset=['Persentase (%)'],
                cmap='YlOrBr'
            )
            .format({'Persentase (%)': '{:.0f}%'})
        )
        st.dataframe(styled_keluhan_aj, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        # ==================== KHUSUS MODA KERETA API ====================
    elif selected == "Kereta Api":
        
        # 1. KPI 4 KOTAK
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">IKM KERETA API</div>
                <div class="kpi-value">{IKM_DATA['Kereta Api']['value']:.2f}</div>
                <div class="kpi-category">{IKM_DATA['Kereta Api']['category']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">KATEGORI</div>
                <div class="kpi-value">{IKM_DATA['Kereta Api']['category']}</div>
                <div class="kpi-category">Indeks: {IKM_DATA['Kereta Api']['value']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBAIK</div>
                <div class="kpi-value">Sarana</div>
                <div class="kpi-category">96.45</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBURUK</div>
                <div class="kpi-value">Manajemen</div>
                <div class="kpi-category">90.97</div>
            </div>
            """, unsafe_allow_html=True)
        
        # 2. BAR CHART NILAI ASPEK
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Analisis Kepuasan per Aspek - Kereta Api</h4>', unsafe_allow_html=True)
        
        aspek_ka = {"Prasarana": 94.55, "Sarana": 96.45, "Manajemen": 90.97}
        fig_aspect = go.Figure(data=[go.Bar(
            x=list(aspek_ka.keys()),
            y=list(aspek_ka.values()),
            marker_color=['#0E4A5A', '#F4B400', '#0E4A5A'],
            text=[f"{v:.2f}" for v in aspek_ka.values()],
            textposition='outside'
        )])
        fig_aspect.update_layout(
            height=300,
            yaxis_title="Indeks Kepuasan",
            yaxis_range=[85, 100],
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_aspect, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 3. TABEL INDIKATOR (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Instrumen dan Indikator Kepuasan - Kereta Api</h4>', unsafe_allow_html=True)
        
        indicator_data_ka = [
            {"No": 1, "Aspek": "Prasarana", "Indikator": "Ketersediaan fasilitas umum, kesehatan, dan keselamatan di stasiun", "Skor": 93.09},
            {"No": 2, "Aspek": "Prasarana", "Indikator": "Kebersihan dan kenyamanan ruang tunggu dan toilet stasiun", "Skor": 94.32},
            {"No": 3, "Aspek": "Prasarana", "Indikator": "Pelayanan petugas di stasiun", "Skor": 95.52},
            {"No": 4, "Aspek": "Prasarana", "Indikator": "Keamanan di stasiun", "Skor": 96.33},
            {"No": 5, "Aspek": "Prasarana", "Indikator": "Kesesuaian kondisi fasilitas stasiun dengan standar pelayanan", "Skor": 95.56},
            {"No": 6, "Aspek": "Prasarana", "Indikator": "Kemudahan integrasi antar moda transportasi", "Skor": 92.50},
            {"No": 7, "Aspek": "Sarana", "Indikator": "Informasi kereta (nama, relasi, stasiun, nomor kereta & kursi)", "Skor": 95.63},
            {"No": 8, "Aspek": "Sarana", "Indikator": "Ketepatan waktu perjalanan (berangkat & datang)", "Skor": 97.18},
            {"No": 9, "Aspek": "Sarana", "Indikator": "Kebersihan dan kenyamanan kereta", "Skor": 94.53},
            {"No": 10, "Aspek": "Sarana", "Indikator": "Fasilitas pendukung di kereta", "Skor": 96.44},
            {"No": 11, "Aspek": "Sarana", "Indikator": "Fasilitas keselamatan & kesehatan", "Skor": 97.07},
            {"No": 12, "Aspek": "Sarana", "Indikator": "Keamanan di kereta selama perjalanan", "Skor": 97.28},
            {"No": 13, "Aspek": "Sarana", "Indikator": "Pelayanan dan keramahan crew kereta", "Skor": 97.04},
            {"No": 14, "Aspek": "Manajemen", "Indikator": "Kemudahan memperoleh tiket saat lebaran", "Skor": 88.75},
            {"No": 15, "Aspek": "Manajemen", "Indikator": "Keterjangkauan tarif tiket", "Skor": 91.99},
            {"No": 16, "Aspek": "Manajemen", "Indikator": "Kemudahan informasi (jadwal, gangguan, dll)", "Skor": 96.26},
            {"No": 17, "Aspek": "Manajemen", "Indikator": "Manfaat program angkutan motor gratis", "Skor": 83.16},
            {"No": 18, "Aspek": "Manajemen", "Indikator": "Aksesibilitas/integrasi dengan moda lain", "Skor": 94.67},
        ]
        
        df_indicator_ka = pd.DataFrame(indicator_data_ka)
        
        styled_indicator_ka = (
            df_indicator_ka
            .style
            .background_gradient(
                subset=['Skor'],
                cmap='YlOrBr'
            )
            .format({'Skor': '{:.2f}'})
        )
        st.dataframe(styled_indicator_ka, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 4. ASAL STASIUN - HORIZONTAL BAR CHART (WARNA BIRU)
        col1, col2 = st.columns(2) 
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Asal Stasiun - Kereta Api</h4>', unsafe_allow_html=True)
            
            # DATA ASAL STASIUN LENGKAP (SESUAI DATA BARU ANDA)
            asal_stasiun_data = {
                "Stasiun Gubeng": 93,
                "Stasiun Semarang Tawang": 67,
                "Stasiun Pasar Turi": 61,
                "Stasiun Gambir": 54,
                "Stasiun Tugu Yogyakarta": 51,
                "Stasiun Solo Balapan": 50,
                "Stasiun Padang": 34,
                "Stasiun Kualanamu": 31,
                "Stasiun Padalarang": 26,
                "Stasiun Pasar Senen": 21,
                "Stasiun Bogor": 18,
                "Stasiun Malang Kota Baru": 10,
                "Stasiun Halim": 10,
                "Stasiun Tasikmalaya": 8,
                "Stasiun Jember": 7,
                "Stasiun Cirebon CN": 7,
                "Stasiun Tegal": 6,
                "Stasiun Medan": 6,
                "Stasiun Bekasi": 5,
                "Stasiun Purwokerto": 5,
                "Stasiun Garut": 5,
                "Stasiun Cepu": 5,
                "Stasiun Bandung": 5,
                "Stasiun Semarang Poncol": 4,
                "Stasiun Jatinegara": 4,
                "Stasiun Jombang": 3,
                "Stasiun Madiun": 3,
                "Stasiun Cilebut": 3,
                "Stasiun Jakarta Kota": 3,
                "Stasiun Indro": 3,
                "Stasiun Bojonegoro": 3,
                "Stasiun Manggarai": 3,
                "Stasiun Mangga Besar": 3,
                "Stasiun Lawang": 2,
                "Stasiun Rogojampi": 2,
                "Stasiun Kurai Taji": 2,
                "Stasiun Jayakarta": 2,
                "Stasiun Wonokromo": 2,
                "Stasiun Cibadak": 2,
                "Stasiun Gang Sentiong": 2,
                "Stasiun Sukabumi": 2,
                "Stasiun Lubuk Alung": 2,
                "Stasiun Bojong Gede": 2,
                "Stasiun Ciawi": 2,
                "Stasiun Banjar": 2,
                "Stasiun Lamongan": 2,
                "Stasiun Cikarang": 2,
                "Stasiun Pekalongan": 2,
                "Stasiun Cikini": 2,
                "Stasiun Naras": 2,
                "Stasiun Mojokerto": 2,
                "Stasiun Blitar": 1,
                "Stasiun Kebumen": 1,
                "Stasiun Sragen": 1,
                "Stasiun Tarik": 1,
                "Stasiun Lempuyangan": 1,
                "Stasiun BNI City": 1,
                "Stasiun Bandara Soekarno Hatta": 1,
                "Stasiun Duduk": 1,
                "Stasiun Banyumas": 1,
                "Stasiun Pariaman": 1,
                "Stasiun Kalideres": 1,
                "Stasiun Ketapang": 1,
                "Stasiun Jatibarang": 1,
                "Stasiun Kediri": 1,
                "Stasiun Prujakan": 1,
                "Stasiun Cimahi": 1,
                "Stasiun Kalistail": 1,
                "Stasiun Kayu Tanam": 1,
                "Stasiun Sancaka": 1,
                "Stasiun Trenggalek": 1,
                "Stasiun Karawang": 1,
                "Stasiun Mandai": 1
            }
            
            # Hitung total dan persentase
            total_asal = sum(asal_stasiun_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_asal = sorted(asal_stasiun_data.items(), key=lambda x: x[1], reverse=True)
            labels_asal = [item[0] for item in sorted_asal]
            values_asal = [item[1] for item in sorted_asal]
            percentages_asal = [(v / total_asal) * 100 for v in values_asal]
            
            # Buat bar chart horizontal dengan warna BIRU
            fig_asal = go.Figure(data=[go.Bar(
                x=percentages_asal,
                y=labels_asal,
                orientation='h',
                marker_color='#0E4A5A',  # WARNA BIRU TUA
                text=[f"{p:.1f}%" for p in percentages_asal],
                textposition='outside',
                textfont=dict(size=9)
            )])
            fig_asal.update_layout(
                height=550,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=9)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_asal) + 3]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=180, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_asal, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Tujuan Stasiun - Kereta Api</h4>', unsafe_allow_html=True)
            
            # DATA TUJUAN STASIUN LENGKAP (SESUAI DATA BARU ANDA)
            tujuan_stasiun_data = {
                "Stasiun Bandung": 112,
                "Stasiun Gubeng": 52,
                "Stasiun Bogor": 38,
                "Stasiun Pasar Turi": 38,
                "Stasiun Medan": 30,
                "Stasiun Pasar Senen": 29,
                "Stasiun Tugu Yogyakarta": 26,
                "Stasiun Halim": 21,
                "Stasiun Pariaman": 21,
                "Stasiun Solo Balapan": 19,
                "Stasiun Semarang Tawang": 18,
                "Stasiun Purwokerto": 17,
                "Stasiun Malang Kota Baru": 15,
                "Stasiun Gambir": 15,
                "Stasiun Bekasi": 9,
                "Stasiun Cepu": 9,
                "Stasiun Bojonegoro": 9,
                "Stasiun Jember": 9,
                "Stasiun Padang": 8,
                "Stasiun Babat": 8,
                "Stasiun Lubuk Alung": 7,
                "Stasiun Sukabumi": 7,
                "Stasiun Madiun": 6,
                "Stasiun Semarang Poncol": 6,
                "Stasiun Cirebon CN": 6,
                "Stasiun Mojokerto": 6,
                "Stasiun Padalarang": 6,
                "Stasiun Kualanamu": 5,
                "Stasiun Kediri": 5,
                "Stasiun Lempuyangan": 5,
                "Stasiun Jombang": 5,
                "Stasiun Pekalongan": 4,
                "Stasiun Tegal": 4,
                "Stasiun Gang Sentiong": 4,
                "Stasiun Pasuruan": 4,
                "Stasiun Cikarang": 4,
                "Stasiun Kutoarjo": 4,
                "Stasiun Banyuwangi": 3,
                "Stasiun Tulungagung": 3,
                "Stasiun Cilacap": 3,
                "Stasiun Indro": 3,
                "Stasiun Karawang": 3,
                "Stasiun Jakarta Kota": 3,
                "Stasiun Probolinggo": 3,
                "Stasiun Cikampek": 3,
                "Stasiun Bandara Internasional Minangkabau": 3,
                "Stasiun Ketanggungan": 2,
                "Stasiun Rogojampi": 2,
                "Stasiun Garut": 2,
                "Stasiun Wonogiri": 2,
                "Stasiun Klaten": 2,
                "Stasiun Kedungjati": 2,
                "Stasiun Lamongan": 2,
                "Stasiun Gresik": 2,
                "Stasiun Gombong": 2,
                "Stasiun Kayu Tanam": 2,
                "Stasiun Brebes": 2,
                "Stasiun Kebumen": 1,
                "Stasiun Purwakarta": 1,
                "Stasiun Pemalang": 1,
                "Stasiun Blora": 1,
                "Stasiun Jatinegara": 1,
                "Stasiun Tegalluar": 1,
                "Stasiun Cimahi": 1,
                "Stasiun Malang Kota Lama": 1,
                "Stasiun Banjar": 1,
                "Stasiun Bumiayu": 1,
                "Stasiun Boyolali": 1,
                "Stasiun Leles": 1,
                "Stasiun Mangga Besar": 1,
                "Stasiun Jayakarta": 1,
                "Stasiun Cikini": 1,
                "Stasiun Blitar": 1,
                "Stasiun Kradenan": 1,
                "Stasiun Telawa": 1,
                "Stasiun Ketapang": 1,
                "Stasiun Cerme": 1,
                "Stasiun Cilebut": 1,
                "Stasiun Pucuk": 1,
                "Stasiun Gedangan": 1,
                "Stasiun Krian": 1,
                "Stasiun Wonokromo": 1,
                "Stasiun Kras": 1,
                "Stasiun Sumberejo": 1,
                "Stasiun Sicincin": 1,
                "Stasiun Kalistail": 1,
                "Stasiun Ngrombo": 1,
                "Stasiun Ponorogo": 1,
                "Stasiun Trenggalek": 1,
                "Stasiun Bonkawung": 1,
                "Stasiun Tasikmalaya": 1,
                "Stasiun Taneterilau": 1
            }
            
            # Hitung total dan persentase
            total_tujuan = sum(tujuan_stasiun_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_tujuan = sorted(tujuan_stasiun_data.items(), key=lambda x: x[1], reverse=True)
            labels_tujuan = [item[0] for item in sorted_tujuan]
            values_tujuan = [item[1] for item in sorted_tujuan]
            percentages_tujuan = [(v / total_tujuan) * 100 for v in values_tujuan]
            
            # Buat bar chart horizontal dengan warna KUNING
            fig_tujuan = go.Figure(data=[go.Bar(
                x=percentages_tujuan,
                y=labels_tujuan,
                orientation='h',
                marker_color='#F4B400',  # WARNA KUNING
                text=[f"{p:.1f}%" for p in percentages_tujuan],
                textposition='outside',
                textfont=dict(size=9)
            )])
            fig_tujuan.update_layout(
                height=550,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=9)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_tujuan) + 3]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=220, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_tujuan, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        # 5. PIE CHART MODA MENUJU STASIUN
        col1, col2 ,col3= st.columns(3)
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Moda Menuju Stasiun</h4>', unsafe_allow_html=True)
            
            moda_ke_stasiun = {
                "Ojek Motor Online": 24.1, "Taksi": 19.5, "Motor Pribadi": 12.0,
                "Taksi Mobil Online": 7.0, "Bus": 5.3, "Kereta": 1.8, "Angkutan Kota": 0.7
            }
            
            fig_masuk = go.Figure(data=[go.Pie(
                labels=[f"{k} ({v}%)" for k, v in moda_ke_stasiun.items()],
                values=list(moda_ke_stasiun.values()),
                marker=dict(colors=['#0E4A5A', '#1F6F8B', '#8EC1D6', '#F4B400', '#FFD166', '#E6E6E6', '#A8D4E6']),
                textinfo='label+percent',
                textposition='auto',
                textfont=dict(size=10),  # HAPUS color='white'
                sort=False
            )])
            fig_masuk.update_layout(
                height=320,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                showlegend=False,
                margin=dict(l=5, r=5, t=5, b=5)
            )
            st.plotly_chart(fig_masuk, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Moda Menuju Lokasi Akhir</h4>', unsafe_allow_html=True)
            
            moda_dari_stasiun = {
                "Taksi Mobil Online": 27.6, "Mobil Pribadi": 25.2, "Ojek Motor Online": 24.9,
                "Motor Pribadi": 13.3, "Bus": 4.0, "Travel": 1.3, "Kereta": 0.9
            }
            
            fig_keluar = go.Figure(data=[go.Pie(
                labels=[f"{k} ({v}%)" for k, v in moda_dari_stasiun.items()],
                values=list(moda_dari_stasiun.values()),
                marker=dict(colors=['#0E4A5A', '#1F6F8B', '#8EC1D6', '#F4B400', '#FFD166', '#E6E6E6', '#A8D4E6']),
                textinfo='label+percent',
                textposition='auto',
                textfont=dict(size=10),  # HAPUS color='white'
                sort=False
            )])
            fig_keluar.update_layout(
                height=320,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                showlegend=False,
                margin=dict(l=5, r=5, t=5, b=5)
            )
            st.plotly_chart(fig_keluar, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with col3:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Kelas Kereta Api yang Digunakan</h4>', unsafe_allow_html=True)
            
            kelas_ka = {
                "KA Ekonomi": 48.1, "KA Eksekutif": 40.7, "KA Komuter": 9.3, "KCIC": 0.7
            }
            
            fig_kelas = go.Figure(data=[go.Pie(
                labels=[f"{k} ({v}%)" for k, v in kelas_ka.items()],
                values=list(kelas_ka.values()),
                marker=dict(colors=['#0E4A5A', '#F4B400', '#1F6F8B', '#8EC1D6']),
                textinfo='label+percent',
                textposition='auto',
                textfont=dict(size=11),  # HAPUS color='white'
                pull=[0.05 if v > 40 else 0 for v in kelas_ka.values()],
                sort=False
            )])
            fig_kelas.update_layout(
                height=320,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                showlegend=False,
                margin=dict(l=5, r=5, t=5, b=5)
            )
            st.plotly_chart(fig_kelas, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
            
        # 6. KELAS KERETA & PETA PERGERAKAN
        
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Peta Pergerakan Stasiun - Kereta Api</h4>', unsafe_allow_html=True)
            
            # KOORDINAT STASIUN LENGKAP (DATA ANDA TETAP UTUH)
        station_coords = {
                "Gubeng": {"lat": -7.2650, "lon": 112.7390},
                "Solo Balapan": {"lat": -7.5600, "lon": 110.8250},
                "Semarang Tawang": {"lat": -6.9660, "lon": 110.4250},
                "Gambir": {"lat": -6.1760, "lon": 106.8300},
                "Pasar Turi": {"lat": -7.2480, "lon": 112.7430},
                "Tugu Yogyakarta": {"lat": -7.7880, "lon": 110.3630},
                "Bogor": {"lat": -6.5970, "lon": 106.7910},
                "Padalarang": {"lat": -6.8370, "lon": 107.4930},
                "Kualanamu": {"lat": 3.6430, "lon": 98.8850},
                "Pasar Senen": {"lat": -6.1740, "lon": 106.8450},
                "Bandung": {"lat": -6.9140, "lon": 107.6010},
                "Medan": {"lat": 3.5950, "lon": 98.6720},
                "Padang": {"lat": -0.9470, "lon": 100.3540},
                "Halim": {"lat": -6.2570, "lon": 106.8910},
                "Malang Kota Baru": {"lat": -7.9800, "lon": 112.6300},
                "Cirebon CN": {"lat": -6.7320, "lon": 108.5670},
                "Jember": {"lat": -8.1840, "lon": 113.6680},
                "Bekasi": {"lat": -6.2350, "lon": 106.9930},
                "Purwokerto": {"lat": -7.4210, "lon": 109.2330},
                "Bojonegoro": {"lat": -7.1540, "lon": 111.8760},
                "Jombang": {"lat": -7.5460, "lon": 112.2330},
                "Madiun": {"lat": -7.6230, "lon": 111.5260},
                "Cepu": {"lat": -7.1470, "lon": 111.5900},
                "Manggarai": {"lat": -6.2100, "lon": 106.8500},
                "Gang Sentiong": {"lat": -6.2000, "lon": 106.8570},
                "Jakarta Kota": {"lat": -6.1370, "lon": 106.8130},
                "Sukabumi": {"lat": -6.9180, "lon": 106.9270},
                "Lubuk Alung": {"lat": -0.7080, "lon": 100.3280},
                "Pariaman": {"lat": -0.6260, "lon": 100.1200},
                "Kayu Tanam": {"lat": -0.5490, "lon": 100.6080},
                "Indro": {"lat": 0.7900, "lon": 100.8050},
                "Garut": {"lat": -7.2150, "lon": 107.9020},
                "Tasikmalaya": {"lat": -7.3270, "lon": 108.2140},
                "Tegal": {"lat": -6.8700, "lon": 109.1400},
                "Cikarang": {"lat": -6.2560, "lon": 107.1520},
                "Cilebut": {"lat": -6.5500, "lon": 106.7900},
                "Jatinegara": {"lat": -6.2180, "lon": 106.8700},
                "Cikini": {"lat": -6.1920, "lon": 106.8380},
                "Ciawi": {"lat": -6.6500, "lon": 106.8500},
                "Cibadak": {"lat": -6.8800, "lon": 106.7440},
                "Mangga Besar": {"lat": -6.1500, "lon": 106.8260},
                "Jayakarta": {"lat": -6.1660, "lon": 106.8320},
                "Naras": {"lat": -0.9200, "lon": 100.3900},
                "Kurai Taji": {"lat": -0.8660, "lon": 100.3880},
                "Ketapang": {"lat": -8.1380, "lon": 114.4155},
                "Lawang": {"lat": -7.8350, "lon": 112.6940},
                "Banjar": {"lat": -7.3740, "lon": 108.5340},
                "Rogojampi": {"lat": -8.3140, "lon": 114.0780},
                "Lempuyangan": {"lat": -7.8150, "lon": 110.3800},
                "Wonokromo": {"lat": -7.2900, "lon": 112.7390},
                "Semarang Poncol": {"lat": -6.9710, "lon": 110.4140},
                "Banyuwangi": {"lat": -8.2180, "lon": 114.3760},
                "Telawa": {"lat": -7.4060, "lon": 110.3370},
                "Cilacap": {"lat": -7.7220, "lon": 109.0000},
                "Kradenan": {"lat": -7.6130, "lon": 111.5580},
                "Brebes": {"lat": -6.8700, "lon": 109.0400},
                "Pemalang": {"lat": -6.8880, "lon": 109.3840},
                "Cikampek": {"lat": -6.4180, "lon": 107.4560},
                "Purwakarta": {"lat": -6.5470, "lon": 107.4380},
                "Blora": {"lat": -6.9680, "lon": 111.4180},
                "Tegalluar": {"lat": -6.9310, "lon": 107.6380},
                "Cimahi": {"lat": -6.8720, "lon": 107.5360},
                "Wonogiri": {"lat": -7.8170, "lon": 110.9180},
                "Kebumen": {"lat": -7.6720, "lon": 109.6550},
                "Kutoarjo": {"lat": -7.7170, "lon": 109.9170},
                "Tulungagung": {"lat": -8.0650, "lon": 111.9100},
                "Pasuruan": {"lat": -7.6450, "lon": 112.9070},
                "Probolinggo": {"lat": -7.7540, "lon": 113.2150},
                "Mojokerto": {"lat": -7.4670, "lon": 112.4330},
                "Klaten": {"lat": -7.7020, "lon": 110.6060},
                "Gombong": {"lat": -7.6070, "lon": 109.5140},
                "Blitar": {"lat": -8.0990, "lon": 112.1650},
                "Babat": {"lat": -7.1120, "lon": 112.1630},
                "Sragen": {"lat": -7.4320, "lon": 111.0190},
                "Pekalongan": {"lat": -6.8880, "lon": 109.6720},
                "Karawang": {"lat": -6.3220, "lon": 107.3070},
                "Kalideres": {"lat": -6.1510, "lon": 106.6900},
                "Ponorogo": {"lat": -7.8680, "lon": 111.4630},
                "Trenggalek": {"lat": -8.0760, "lon": 111.7060},
                "Krian": {"lat": -7.4110, "lon": 112.5880},
                "Leles": {"lat": -7.1150, "lon": 107.8820},
                "Boyolali": {"lat": -7.5270, "lon": 110.5910},
                "Bangil": {"lat": -7.5970, "lon": 112.7850},
            }
            
            # SEMUA DATA RUTE KERETA API (226 RUTE LENGKAP SESUAI DATA BARU ANDA)
        routes_ka_all = [
                ("Kualanamu", "Medan", 35), ("Gubeng", "Tugu Yogyakarta", 28),
                ("Bandung", "Gambir", 27), ("Halim", "Padalarang", 26), ("Padang", "Pariaman", 22),
                ("Pasar Turi", "Semarang Tawang", 15), ("Bandung", "Gubeng", 15), ("Bandung", "Tugu Yogyakarta", 14),
                ("Gubeng", "Solo Balapan", 14), ("Pasar Senen", "Tugu Yogyakarta", 11), ("Bojonegoro", "Pasar Turi", 11),
                ("Lubuk Alung", "Padang", 9), ("Gubeng", "Jember", 9), ("Pasar Senen", "Pasar Turi", 9),
                ("Gambir", "Tugu Yogyakarta", 8), ("Bandung", "Semarang Tawang", 8), ("Bandung", "Solo Balapan", 8),
                ("Cepu", "Pasar Turi", 8), ("Gubeng", "Malang Kota Baru", 7), ("Bandung", "Pasar Turi", 7),
                ("Pasar Turi", "Semarang Poncol", 7), ("Gambir", "Semarang Tawang", 6), ("Gubeng", "Semarang Tawang", 6),
                ("Gubeng", "Madiun", 6), ("Bogor", "Gang Sentiong", 6), ("Semarang Tawang", "Solo Balapan", 6),
                ("Bandung", "Tasikmalaya", 6), ("Gambir", "Purwokerto", 6), ("Gambir", "Pasar Turi", 5),
                ("Pasar Senen", "Semarang Tawang", 5), ("Gubeng", "Pasar Senen", 5), ("Gubeng", "Jombang", 5),
                ("Bogor", "Pasar Senen", 5), ("Bandung", "Bogor", 5), ("Purwokerto", "Solo Balapan", 5),
                ("Purwokerto", "Semarang Tawang", 5), ("Bandung", "Tegal", 5), ("Bekasi", "Bogor", 4),
                ("Malang Kota Baru", "Pasar Senen", 4), ("Cirebon CN", "Gambir", 4), ("Bandung", "Bekasi", 4),
                ("Babat", "Semarang Tawang", 4), ("Gubeng", "Lempuyangan", 4), ("Cepu", "Semarang Tawang", 4),
                ("Bandara Internasional Minangkabau", "Padang", 3), ("Gubeng", "Probolinggo", 3), ("Bogor", "Cikarang", 3),
                 ("Malang Kota Baru", "Solo Balapan", 3), ("Gubeng", "Kediri", 3),
                ("Mojokerto", "Tugu Yogyakarta", 3), ("Banyuwangi", "Semarang Tawang", 3), ("Kayu Tanam", "Padang", 3),
                ("Pasar Turi", "Pekalongan", 3),  ("Bogor", "Jakarta Kota", 3),
                ("Mojokerto", "Pasar Turi", 3), ("Bogor", "Malang Kota Baru", 3), ("Karawang", "Padalarang", 3),
                ("Bandung", "Garut", 3), ("Bandung", "Halim", 3), ("Bandung", "Cirebon CN", 3),
                ("Solo Balapan", "Tugu Yogyakarta", 3), ("Gambir", "Kediri", 2), ("Jakarta Kota", "Solo Balapan", 2),
                ("Bandung", "Malang Kota Baru", 2), ("Kedungjati", "Solo Balapan", 2), ("Bogor", "Cirebon CN", 2),
                ("Solo Balapan", "Solo Balapan", 2), ("Kutoarjo", "Tugu Yogyakarta", 2), ("Bekasi", "Semarang Tawang", 2),
                ("Ketanggungan", "Solo Balapan", 2), ("Gambir", "Gubeng", 2), ("Bekasi", "Gubeng", 2),
                ("Brebes", "Semarang Tawang", 2), ("Pasuruan", "Solo Balapan", 2), ("Babat", "Pasar Turi", 2),
                ("Bekasi", "Pasar Turi", 2), ("Gresik", "Pasar Turi", 2), ("Cilacap", "Semarang Tawang", 2),
                ("Solo Balapan", "Tulungagung", 2), ("Kutoarjo", "Pasar Senen", 2), ("Bogor", "Manggarai", 2),
                ("Pasar Turi", "Tegal", 2), ("Bogor", "Cilebut", 2), ("Gubeng", "Klaten", 2),
                ("Semarang Tawang", "Tugu Yogyakarta", 2), ("Bandung", "Pekalongan", 2), ("Cikampek", "Pasar Turi", 2),
                ("Pasar Turi", "Trenggalek", 2), ("Bogor", "Purwokerto", 2), ("Bogor", "Tugu Yogyakarta", 2),
                ("Gubeng", "Rogojampi", 2), ("Gambir", "Solo Balapan", 2), ("Gombong", "Gubeng", 2),
                ("Cirebon CN", "Semarang Tawang", 2), ("Naras", "Padang", 2), ("Bogor", "Jatinegara", 2),
                ("Kurai Taji", "Padang", 2), ("Gubeng", "Pasuruan", 2), ("Gubeng", "Ketapang", 2),
                ("Bogor", "Mangga Besar", 2), ("Cikarang", "Gubeng", 2), ("Banjar", "Gubeng", 2),
                ("Pasar Senen", "Solo Balapan", 2),
                # Rute frekuensi 1 (semua dimasukkan)
                ("Gambir", "Pekalongan", 1), ("Pemalang", "Semarang Tawang", 1), ("Purwakarta", "Semarang Tawang", 1),
                ("Cilacap", "Solo Balapan", 1), ("Kradenan", "Semarang Tawang", 1), ("Gambir", "Tulungagung", 1),
                ("Padalarang", "Pasar Senen", 1), ("Gambir", "Jombang", 1), ("Cikarang", "Solo Balapan", 1),
                ("Solo Balapan", "Telawa", 1), ("Lawang", "Sukabumi", 1),
                ("Blora", "Purwokerto", 1), ("Cikampek", "Semarang Tawang", 1), ("Lempuyangan", "Solo Balapan", 1),
                ("Padalarang", "Tegalluar", 1), ("Cimahi", "Gambir", 1), ("Jember", "Solo Balapan", 1),
                ("Bogor", "Cibadak", 1), ("Garut", "Semarang Tawang", 1), ("Halim", "Semarang Tawang", 1),
                ("Malang Kota Baru", "Rogojampi", 1), ("Kebumen", "Pasar Senen", 1), ("Bogor", "Lawang", 1),
                ("Lempuyangan", "Rogojampi", 1), ("Cirebon CN", "Jember", 1), ("Jayakarta", "Sukabumi", 1),
                ("Bogor", "Cikini", 1), ("Mangga Besar", "Wonokromo", 1), ("Garut", "Halim", 1),
                ("Madiun", "Solo Balapan", 1), ("Bojong Gede", "Cikini", 1), ("Garut", "Madiun", 1),
                ("Bogor", "Gambir", 1), ("Bogor", "Ciawi", 1), ("Bogor", "Jayakarta", 1),
                ("Malang Kota Baru", "Sukabumi", 1), ("Boyolali", "Manggarai", 1), 
                ("BNI City", "Gubeng", 1), ("Gubeng", "Tegal", 1), ("Bogor", "Solo Balapan", 1),
                ("Pasar Turi", "Wonogiri", 1), ("Malang Kota Baru", "Purwokerto", 1), ("Bogor", "Semarang Tawang", 1),
                ("Sukabumi", "Sukabumi", 1), ("Banyumas", "Solo Balapan", 1), ("Purwokerto", "Tasikmalaya", 1),
                ("Sukabumi", "Tegal", 1), ("Jember", "Madiun", 1), ("Ciawi", "Sukabumi", 1),
                ("Semarang Tawang", "Tegal", 1), ("Jatinegara", "Semarang Tawang", 1), ("Bandung", "Blitar", 1),
                ("Bandung", "Padalarang", 1), ("Bandung", "Cibadak", 1), ("Cirebon CN", "Solo Balapan", 1),
                ("Garut", "Tugu Yogyakarta", 1), ("Cilebut", "Jayakarta", 1), ("Bandara Soekarno Hatta", "Bogor", 1),
                ("Gubeng", "Leles", 1), ("Bumiayu", "Semarang Tawang", 1), ("Gubeng", "Malang Kota Lama", 1),
                ("Gubeng", "Ponorogo", 1), ("Gedangan", "Pasar Turi", 1), ("Lamongan", "Wonokromo", 1),
                ("Pasar Turi", "Prujakan", 1), ("Cerme", "Pasar Turi", 1), ("Pasar Turi", "Sumberejo", 1),
                ("Bonkawung", "Pasar Turi", 1), ("Bandung", "Bandung", 1), ("Bojonegoro", "Gubeng", 1),
                ("Cepu", "Gubeng", 1), ("Kras", "Pasar Turi", 1), ("Jember", "Pasar Turi", 1),
                ("Cikini", "Semarang Tawang", 1), ("Duduk", "Pasar Turi", 1), ("Jember", "Pasar Senen", 1),
                ("Jember", "Semarang Tawang", 1), ("Gubeng", "Tasikmalaya", 1), ("Blitar", "Gubeng", 1),
                ("Malang Kota Baru", "Wonokromo", 1), ("Gubeng", "Sragen", 1), ("Bojong Gede", "Pasar Turi", 1),
                ("Pasar Turi", "Tarik", 1), ("Malang Kota Baru", "Pucuk", 1), ("Padang", "Sicincin", 1),
                ("Kediri", "Semarang Poncol", 1), ("Babat", "Gubeng", 1), ("Gubeng", "Kebumen", 1),
                ("Kalideres", "Solo Balapan", 1), ("Mangga Besar", "Tugu Yogyakarta", 1), ("Gubeng", "Gubeng", 1),
                ("Gambir", "Semarang Poncol", 1), ("Lamongan", "Semarang Tawang", 1), ("Jatinegara", "Sukabumi", 1),
                ("Jakarta Kota", "Wonogiri", 1), ("Bogor", "Sukabumi", 1), ("Bogor", "Gubeng", 1),
                ("Banjar", "Bogor", 1), ("Lamongan", "Pasar Senen", 1), ("Babat", "Mojokerto", 1),
                ("Kalistail", "Tugu Yogyakarta", 1), ("Jatinegara", "Pasar Turi", 1), ("Lamongan", "Pasar Turi", 1),
                ("Gubeng", "Purwokerto", 1), ("Kalistail", "Pasar Senen", 1), ("Tasikmalaya", "Tugu Yogyakarta", 1),
                ("Gubeng", "Sancaka", 1), ("Cepu", "Jember", 1), ("Gubeng", "Mojokerto", 1),
                ("Karawang", "Pasar Turi", 1), ("Gubeng", "Krian", 1), ("Gambir", "Pasar Senen", 1),
                ("Cilebut", "Semarang Poncol", 1), ("Jombang", "Solo Balapan", 1), ("Cimahi", "Pasar Turi", 1),
                ("Jombang", "Malang Kota Baru", 1), ("Ngrombo", "Pasar Turi", 1), ("Mandai", "Taneterilau", 1),
                ("Bogor", "Jatibarang", 1)
            ]
            
            # Ambil frekuensi maksimum (tetap dipakai untuk ketebalan garis)
            # Ambil frekuensi maksimum (tetap dipakai untuk ketebalan garis)
        max_count_ka = max([r[2] for r in routes_ka_all]) if routes_ka_all else 1

            # Definisi warna berdasarkan threshold
        COLOR_KUNING = '#F4B400'  # frekuensi >= 27
        COLOR_HIJAU  = '#0E4A5A'  # frekuensi < 27
        col_map, col_legend = st.columns([4, 1])   
        with col_map: 
            m_ka = folium.Map(location=[-2, 118], zoom_start=5)
            
            # Marker stasiun
            for station, info in station_coords.items():
                folium.CircleMarker(
                        location=[info["lat"], info["lon"]],
                        radius=3,
                        color='#0E4A5A',
                        fill=True,
                        fill_color='#0E4A5A',
                        fill_opacity=0.5,
                        popup=station,
                        weight=1
                    ).add_to(m_ka)
                
                # Garis rute (SEMUA 226 RUTE)
            for i, (from_station, to_station, count) in enumerate(routes_ka_all):
                if from_station in station_coords and to_station in station_coords:
                    from_coord = [station_coords[from_station]["lat"], station_coords[from_station]["lon"]]
                    to_coord = [station_coords[to_station]["lat"], station_coords[to_station]["lon"]]
                    weight = 0.5 + (count / max_count_ka) * 3
                    color = COLOR_KUNING if count >= 27 else COLOR_HIJAU
                        
                    folium.PolyLine(
                            locations=[from_coord, to_coord],
                            color=color,
                            weight=weight,
                            opacity=0.5,
                            tooltip=f"{from_station} → {to_station}: {count}"
                        ).add_to(m_ka)
                
            folium_static(m_ka, width=950, height=350)
        with col_legend:
            st.markdown("""
            <div style="background: white; border-radius: 10px; padding: 12px; border: 1px solid #ddd; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                <b style="color: #0E4A5A;"> KETERANGAN</b>
                <hr style="margin: 8px 0;">
                <div style="margin-bottom: 12px;">
                    <span style="color: #F4B400; font-weight: bold;">🟡 TOP 3 RUTE TERBANYAK</span><br>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)        
        # 7. TABEL KELUHAN (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Top Keluhan Responden - Kereta Api</h4>', unsafe_allow_html=True)
        
        keluhan_ka = pd.DataFrame({
            'Keluhan': [
                'Tiket (Tiket terbatas & cepat habis, harga mahal terutama saat lebaran)',
                'Fasilitas Stasiun (Jumlah kursi di ruang tunggu tidak mencukupi)',
                'Aplikasi (Aplikasi KAI Access sering error saat pengguna banyak)'
            ],
            'Persentase (%)': [37, 21, 5]
        })
        
        styled_keluhan_ka = (
            keluhan_ka
            .style
            .background_gradient(
                subset=['Persentase (%)'],
                cmap='YlOrBr'
            )
            .format({'Persentase (%)': '{:.0f}%'})
        )
        st.dataframe(styled_keluhan_ka, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        # ==================== KHUSUS MODA LAUT ====================
    elif selected == "Laut":
        
        # 1. KPI 4 KOTAK
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">IKM LAUT</div>
                <div class="kpi-value">{IKM_DATA['Laut']['value']:.2f}</div>
                <div class="kpi-category">{IKM_DATA['Laut']['category']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">KATEGORI</div>
                <div class="kpi-value">{IKM_DATA['Laut']['category']}</div>
                <div class="kpi-category">Indeks: {IKM_DATA['Laut']['value']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBAIK</div>
                <div class="kpi-value">Sarana</div>
                <div class="kpi-category">83.13</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBURUK</div>
                <div class="kpi-value">Manajemen</div>
                <div class="kpi-category">80.95</div>
            </div>
            """, unsafe_allow_html=True)
        
        # 2. BAR CHART NILAI ASPEK
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Analisis Kepuasan per Aspek - Moda Laut</h4>', unsafe_allow_html=True)
        
        aspek_laut = {"Prasarana": 80.95, "Sarana": 83.13, "Manajemen": 81.43}
        fig_aspect = go.Figure(data=[go.Bar(
            x=list(aspek_laut.keys()),
            y=list(aspek_laut.values()),
            marker_color=['#0E4A5A', '#F4B400', '#0E4A5A'],
            text=[f"{v:.2f}" for v in aspek_laut.values()],
            textposition='outside'
        )])
        fig_aspect.update_layout(
            height=300,
            yaxis_title="Indeks Kepuasan",
            yaxis_range=[75, 90],
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_aspect, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 3. TABEL INDIKATOR (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Instrumen dan Indikator Kepuasan - Moda Laut</h4>', unsafe_allow_html=True)
        
        indicator_data_laut = [
            {"No": 1, "Aspek": "Prasarana", "Indikator": "Kebersihan dan kenyamanan ruang tunggu terminal", "Skor": 83.09},
            {"No": 2, "Aspek": "Prasarana", "Indikator": "Ketersediaan fasilitas umum di terminal", "Skor": 81.64},
            {"No": 3, "Aspek": "Prasarana", "Indikator": "Keamanan di pelabuhan", "Skor": 83.87},
            {"No": 4, "Aspek": "Prasarana", "Indikator": "Pelayanan petugas di terminal pelabuhan", "Skor": 83.95},
            {"No": 5, "Aspek": "Prasarana", "Indikator": "Ketersediaan informasi jadwal", "Skor": 80.43},
            {"No": 6, "Aspek": "Prasarana", "Indikator": "Kesesuaian fasilitas dengan standar", "Skor": 82.35},
            {"No": 7, "Aspek": "Prasarana", "Indikator": "Kemudahan integrasi antar moda", "Skor": 71.29},
            {"No": 8, "Aspek": "Sarana", "Indikator": "Ketepatan waktu perjalanan", "Skor": 80.47},
            {"No": 9, "Aspek": "Sarana", "Indikator": "Kebersihan dan kenyamanan kapal", "Skor": 81.53},
            {"No": 10, "Aspek": "Sarana", "Indikator": "Fasilitas pendukung (colokan, toilet, kantin)", "Skor": 82.31},
            {"No": 11, "Aspek": "Sarana", "Indikator": "Kapasitas kapal tidak overload", "Skor": 82.23},
            {"No": 12, "Aspek": "Sarana", "Indikator": "Ketersediaan fasilitas keselamatan", "Skor": 84.23},
            {"No": 13, "Aspek": "Sarana", "Indikator": "Keamanan di kapal", "Skor": 85.52},
            {"No": 14, "Aspek": "Sarana", "Indikator": "Perilaku nahkoda dan crew kapal", "Skor": 85.64},
            {"No": 15, "Aspek": "Manajemen", "Indikator": "Pengaturan penumpang di deck", "Skor": 81.88},
            {"No": 16, "Aspek": "Manajemen", "Indikator": "Kemudahan memperoleh tiket saat lebaran", "Skor": 83.76},
            {"No": 17, "Aspek": "Manajemen", "Indikator": "Kemudahan membeli tiket online (Ferizy)", "Skor": 80.08},
            {"No": 18, "Aspek": "Manajemen", "Indikator": "Kemudahan check-in digital", "Skor": 81.33},
            {"No": 19, "Aspek": "Manajemen", "Indikator": "Keterjangkauan tarif tiket", "Skor": 81.88},
            {"No": 20, "Aspek": "Manajemen", "Indikator": "Manajemen antrean kendaraan/penumpang", "Skor": 82.43},
            {"No": 21, "Aspek": "Manajemen", "Indikator": "Sosialisasi keselamatan", "Skor": 78.43},
            {"No": 22, "Aspek": "Manajemen", "Indikator": "Kemudahan informasi jadwal", "Skor": 82.78},
            {"No": 23, "Aspek": "Manajemen", "Indikator": "Ketersediaan fasilitas Posko", "Skor": 83.60},
            {"No": 24, "Aspek": "Manajemen", "Indikator": "Respon petugas terhadap pengaduan", "Skor": 84.23},
            {"No": 25, "Aspek": "Manajemen", "Indikator": "Manfaat program mudik gratis", "Skor": 75.34},
        ]
        
        df_indicator_laut = pd.DataFrame(indicator_data_laut)
        
        styled_indicator_laut = (
            df_indicator_laut
            .style
            .background_gradient(
                subset=['Skor'],
                cmap='YlOrBr'
            )
            .format({'Skor': '{:.2f}'})
        )
        st.dataframe(styled_indicator_laut, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
                # 6. ASAL PELABUHAN - HORIZONTAL BAR CHART (WARNA BIRU)
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Asal Pelabuhan</h4>', unsafe_allow_html=True)
            
            # DATA ASAL PELABUHAN LENGKAP (SESUAI DATA BARU ANDA)
            asal_pelabuhan_data = {
                "Tanjung Perak": 191,
                "Merak": 111,
                "Tanjung Emas": 45,
                "Bakauheni": 42,
                "Padang Bai": 40,
                "Soekarno Hatta": 35,
                "Sekupang": 29,
                "Tanjung Pinang": 27,
                "Tanjung Uban": 25,
                "Batu Ampar Batam": 22,
                "Dwikora": 18,
                "Labuan Bajo": 10,
                "Kumai": 8,
                "Semayang": 7,
                "Lembar": 7,
                "Gili Trawangan": 5,
                "Sampit": 4,
                "Tenau": 3,
                "Lombok": 3,
                "Gilimanuk": 3,
                "Pantoloan": 2,
                "Telaga Punggur Batam": 2,
                "Benoa": 2,
                "Lawuleba": 2,
                "Ketapang": 1,
                "Tanjung Batu": 1,
                "Trisakti Banjarmasin": 1,
                "Tanjung Merah": 1
            }
            
            # Hitung total dan persentase
            total_asal = sum(asal_pelabuhan_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_asal = sorted(asal_pelabuhan_data.items(), key=lambda x: x[1], reverse=True)
            labels_asal = [item[0] for item in sorted_asal]
            values_asal = [item[1] for item in sorted_asal]
            percentages_asal = [(v / total_asal) * 100 for v in values_asal]
            
            # Buat bar chart horizontal dengan warna BIRU
            fig_asal = go.Figure(data=[go.Bar(
                x=percentages_asal,
                y=labels_asal,
                orientation='h',
                marker_color='#0E4A5A',
                text=[f"{p:.1f}%" for p in percentages_asal],
                textposition='outside',
                textfont=dict(size=10)
            )])
            fig_asal.update_layout(
                height=550,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=10)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_asal) + 5]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=180, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_asal, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Tujuan Pelabuhan</h4>', unsafe_allow_html=True)
            
            # DATA TUJUAN PELABUHAN LENGKAP (SESUAI DATA BARU ANDA)
            tujuan_pelabuhan_data = {
                "Bakauheni": 112,
                "Trisakti": 63,
                "Lembar": 49,
                "Merak": 42,
                "Tanjung Perak": 35,
                "Semayang": 34,
                "Kumai": 33,
                "Tanjung Emas": 28,
                "Pontianak": 28,
                "Belawan": 22,
                "Soekarno-Hatta": 21,
                "Gili Trawangan": 18,
                "Tanjung Balai Karimun": 16,
                "Telaga Punggur": 15,
                "Sampit": 14,
                "Padang Bai": 13,
                "Punggur Batam": 12,
                "Tanjung Batu": 10,
                "Labuan Bajo": 9,
                "Selat Panjang": 7,
                "Bima": 7,
                "Sri Mandah Moro": 5,
                "Lorens": 5,
                "Maumere": 4,
                "Gili Meno": 4,
                "Ketapang": 3,
                "Pulau Burung": 3,
                "Bangsal": 3,
                "Tanjung Pinang Kepri": 3,
                "Durai": 2,
                "Dwikora": 2,
                "Gili Mas": 2,
                "Moro": 2,
                "Tembilahan": 2,
                "Baubau": 1,
                "IPPI": 1,
                "Tanjung Berlian": 1,
                "Urung": 1,
                "Sungai Guntung": 1,
                "Tanjung Harapan": 1,
                "Gilimanuk": 1,
                "tenau": 1,
                "Sabandar Kepri": 1,
                "Yos Sudarso": 1,
                "Haka Guntung": 1,
                "Sadang Bui": 1,
                "Flores": 1,
                "Tanjung Lingga": 1,
                "Sepinggan": 1,
                "Wae klambu": 1,
                "Jagoh Dabo Singkep": 1,
                "Helong": 1,
                "Dumai": 1
            }
            
            # Hitung total dan persentase
            total_tujuan = sum(tujuan_pelabuhan_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_tujuan = sorted(tujuan_pelabuhan_data.items(), key=lambda x: x[1], reverse=True)
            labels_tujuan = [item[0] for item in sorted_tujuan]
            values_tujuan = [item[1] for item in sorted_tujuan]
            percentages_tujuan = [(v / total_tujuan) * 100 for v in values_tujuan]
            
            # Buat bar chart horizontal dengan warna KUNING
            fig_tujuan = go.Figure(data=[go.Bar(
                x=percentages_tujuan,
                y=labels_tujuan,
                orientation='h',
                marker_color='#F4B400',
                text=[f"{p:.1f}%" for p in percentages_tujuan],
                textposition='outside',
                textfont=dict(size=10)
            )])
            fig_tujuan.update_layout(
                height=550,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=10)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_tujuan) + 5]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=200, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_tujuan, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        # 4. PIE CHART MODA KE PELABUHAN & MODA TUJUAN & JENIS KAPAL
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Moda Menuju Pelabuhan</h4>', unsafe_allow_html=True)
            
            moda_ke_pelabuhan = {
                "Taksi": 25.8, "Mobil Pribadi": 22.1, "Bus": 16.5, "Motor Pribadi": 15,
                "Ojek Motor Online": 7.7, "Taksi Mobil Online": 5.4, "Mobil Travel": 3.4, "Mobil Sewa": 1.2
            }
            
            fig_ke_pelabuhan = go.Figure(data=[go.Pie(
                labels=[f"{k}" for k, v in moda_ke_pelabuhan.items()],
                values=list(moda_ke_pelabuhan.values()),
                marker=dict(colors=['#0E4A5A', '#1F6F8B', '#8EC1D6', '#F4B400', '#FFD166', '#E6E6E6', '#A8D4E6', '#C9E5F0']),
                textinfo='percent',
                textposition='inside',
                textfont=dict(size=9),
                pull=[0.05 if v > 20 else 0 for v in moda_ke_pelabuhan.values()],
                sort=False,
                hovertemplate='<b>%{label}</b><br>Persentase: %{percent}<br>Frekuensi: %{value}<extra></extra>'
            )])
            fig_ke_pelabuhan.update_layout(
                height=380,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=10, r=100, t=10, b=10),
                showlegend=True,
                legend=dict(
                    orientation="v",
                    yanchor="top",
                    y=1,
                    xanchor="left",
                    x=1.02,
                    font=dict(size=8),
                    bgcolor='rgba(255,255,255,0.8)',
                    bordercolor='rgba(26,95,122,0.3)',
                    borderwidth=1
                )
            )
            st.plotly_chart(fig_ke_pelabuhan, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Moda Menuju Lokasi Akhir</h4>', unsafe_allow_html=True)
            
            moda_dari_pelabuhan = {
                "Mobil Pribadi": 28.3, "Taksi Mobil Online": 21.2, "Motor Pribadi": 19.6,
                "Bus": 14.8, "Ojek Motor": 6.6, "Travel": 4.5, "Jalan Kaki": 3.1, "Kapal Kecil": 0.8
            }
            
            fig_dari_pelabuhan = go.Figure(data=[go.Pie(
                labels=[f"{k}" for k, v in moda_dari_pelabuhan.items()],
                values=list(moda_dari_pelabuhan.values()),
                marker=dict(colors=['#0E4A5A', '#1F6F8B', '#8EC1D6', '#F4B400', '#FFD166', '#E6E6E6', '#A8D4E6', '#C9E5F0']),
                textinfo='percent',
                textposition='inside',
                textfont=dict(size=9),
                pull=[0.05 if v > 20 else 0 for v in moda_dari_pelabuhan.values()],
                sort=False,
                hovertemplate='<b>%{label}</b><br>Persentase: %{percent}<br>Frekuensi: %{value}<extra></extra>'
            )])
            fig_dari_pelabuhan.update_layout(
                height=380,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=10, r=100, t=10, b=10),
                showlegend=True,
                legend=dict(
                    orientation="v",
                    yanchor="top",
                    y=1,
                    xanchor="left",
                    x=1.02,
                    font=dict(size=8),
                    bgcolor='rgba(255,255,255,0.8)',
                    bordercolor='rgba(26,95,122,0.3)',
                    borderwidth=1
                )
            )
            st.plotly_chart(fig_dari_pelabuhan, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Jenis Kapal yang Digunakan</h4>', unsafe_allow_html=True)
            
            # DATA JENIS KAPAL (diurutkan dari terbesar ke terkecil)
            jenis_kapal = {
                "Roro": 23.6, "Ferry": 11.3, "Dharma Kartika": 10.7, "KM Kalimutu": 4.6,
                "Doro Londa": 4.5, "Dharma Rucitra": 4.3, "DLN Oasis": 4.0, "Lawit": 3.9,
                "KM Kelud": 3.4, "Gunung Dempo": 3.1, "Dharma Kencana": 2.8, "Kirana": 2.6,
                "PELNI": 2.5, "Kapal Tilong Kabila": 1.9, "Marina": 1.5, "Mila Utama": 0.8
            }
            
            # Urutkan dari tertinggi ke terendah
            sorted_kapal = sorted(jenis_kapal.items(), key=lambda x: x[1], reverse=True)
            labels_kapal = [item[0] for item in sorted_kapal]
            values_kapal = [item[1] for item in sorted_kapal]
            
            # Buat Bar Chart Horizontal
            fig_kapal = go.Figure(data=[go.Bar(
                x=values_kapal,
                y=labels_kapal,
                orientation='h',
                marker_color='#0E4A5A',
                text=[f"{v}%" for v in values_kapal],
                textposition='outside',
                textfont=dict(size=9)
            )])
            fig_kapal.update_layout(
                height=380,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=9)),
                xaxis=dict(showgrid=False, showline=True, range=[0, 28]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=120, r=10, t=10, b=10)
            )
            st.plotly_chart(fig_kapal, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        # 5. JENIS KAPAL & PETA PERGERAKAN (SAMPINGAN)

        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Peta Pergerakan Pelabuhan - Moda Laut</h4>', unsafe_allow_html=True)
            
            # KOORDINAT PELABUHAN LENGKAP
        port_coords_laut = {
                "Merak": {"lat": -5.9283, "lon": 105.9839},
                "Bakauheni": {"lat": -5.8579, "lon": 105.7443},
                "Tanjung Perak": {"lat": -7.2100, "lon": 112.7230},
                "Soekarno Hatta": {"lat": -5.0610, "lon": 119.5500},
                "Padang Bai": {"lat": -8.5320, "lon": 115.5072},
                "Lembar": {"lat": -8.7383, "lon": 116.0884},
                "Tanjung Pinang": {"lat": 0.9170, "lon": 104.4500},
                "Tanjung Emas": {"lat": -6.9500, "lon": 110.4170},
                "Pontianak": {"lat": -0.0263, "lon": 109.3425},
                "Kumai": {"lat": -2.7330, "lon": 111.7330},
                "Trisakti": {"lat": -3.3160, "lon": 114.5920},
                "Semayang": {"lat": -1.2798, "lon": 119.9167},
                "Gilimanuk": {"lat": -8.1765, "lon": 114.4395},
                "Ketapang": {"lat": -8.1388, "lon": 114.4155},
                "Gili Trawangan": {"lat": -8.3492, "lon": 116.0375},
                "Gili Meno": {"lat": -8.3500, "lon": 116.0500},
                "Bangsal": {"lat": -8.3340, "lon": 116.0740},
                "Sekupang": {"lat": 1.1200, "lon": 103.9200},
                "Tanjung Batu": {"lat": 0.4830, "lon": 104.3830},
                "Telaga Punggur": {"lat": 1.0200, "lon": 104.0500},
                "Batu Ampar Batam": {"lat": 1.1500, "lon": 104.0000},
                "Belawan": {"lat": 3.7830, "lon": 98.6830},
                "Tanjung Uban": {"lat": 1.0500, "lon": 104.2000},
                "Dwikora": {"lat": -6.1000, "lon": 106.9000},
                "Labuan Bajo": {"lat": -8.4960, "lon": 119.8870},
                "Tenau": {"lat": -10.1670, "lon": 123.6000},
                "Sampit": {"lat": -2.5330, "lon": 112.9500},
                "Benoa": {"lat": -8.7470, "lon": 115.2170},
                "Lombok": {"lat": -8.5690, "lon": 116.3238},
                "Maumere": {"lat": -8.6180, "lon": 122.2120},
                "Bima": {"lat": -8.4628, "lon": 118.8110},
                "IPPI": {"lat": -7.2000, "lon": 112.7300},
                "Yos Sudarso": {"lat": -2.5000, "lon": 140.7000},
                "Gili Mas": {"lat": -8.3340, "lon": 116.0740},
                "Punggur Batam": {"lat": 1.0200, "lon": 104.0500},
                "Tanjung Balai Karimun": {"lat": 0.8000, "lon": 103.6000},
                "Tanjung Merah": {"lat": -1.3000, "lon": 116.8000},
                "Pantoloan": {"lat": -0.6833, "lon": 119.7500},
                "Telaga Punggur Batam": {"lat": 1.0200, "lon": 104.0500},
                "Lawuleba": {"lat": -7.6000, "lon": 127.0000},
                "Baubau": {"lat": -5.4667, "lon": 122.6167},
                "Tanjung Lingga": {"lat": -0.2000, "lon": 104.6000},
                "Sepinggan": {"lat": -1.2670, "lon": 116.8940},
                "Helong": {"lat": -10.2000, "lon": 123.6000},
                "Flores": {"lat": -8.6000, "lon": 121.1000},
                "Dumai": {"lat": 1.6667, "lon": 101.4500},
                "Wae klambu": {"lat": -8.5000, "lon": 119.8000},
                "Sabandar Kepri": {"lat": 1.1000, "lon": 104.5000},
                "Haka Guntung": {"lat": 1.0500, "lon": 104.2000},
                "Jagoh Dabo Singkep": {"lat": -0.5000, "lon": 104.6000},
                "Durai": {"lat": 1.0000, "lon": 103.8000},
                "Moro": {"lat": 0.8000, "lon": 103.4000},
                "Sri Mandah Moro": {"lat": 0.8000, "lon": 103.4000},
                "Selat Panjang": {"lat": 0.9667, "lon": 102.7000},
                "Tembilahan": {"lat": -0.5333, "lon": 103.1667},
                "Tanjung Berlian": {"lat": -5.0000, "lon": 105.0000},
                "Urung": {"lat": 1.0000, "lon": 104.0000},
                "Sungai Guntung": {"lat": 0.5000, "lon": 103.5000},
                "Tanjung Harapan": {"lat": -6.0000, "lon": 106.0000},
                "Yos Sudarso": {"lat": -2.5000, "lon": 140.7000},
                "Gili Mas": {"lat": -8.3340, "lon": 116.0740},
                "Sadang Bui": {"lat": -7.5000, "lon": 112.5000},
            }
            
            # SEMUA RUTE PELABUHAN (77 RUTE LENGKAP SESUAI DATA BARU ANDA)
        routes_laut_all = [
                ("Bakauheni", "Merak", 153), ("Tanjung Perak", "Trisakti", 62),
                ("Soekarno Hatta", "Tanjung Perak", 32), ("Semayang", "Tanjung Perak", 32),
                ("Lembar", "Tanjung Perak", 31), ("Pontianak", "Tanjung Emas", 28),
                ("Kumai", "Tanjung Perak", 26), ("Gili Trawangan", "Padang Bai", 23),
                ("Batu Ampar Batam", "Belawan", 22), ("Dwikora", "Tanjung Emas", 20),
                ("Lembar", "Padang Bai", 19), ("Tanjung Balai Karimun", "Tanjung Pinang", 15),
                ("Tanjung Uban", "Telaga Punggur", 13), ("Punggur Batam", "Tanjung Uban", 12),
                ("Sampit", "Tanjung Emas", 11), ("Kumai", "Tanjung Emas", 11),
                ("Soekarno-Hatta", "Tanjung Perak", 11), ("Labuan Bajo", "Soekarno-Hatta", 10),
                ("Sekupang", "Tanjung Batu", 9), ("Sekupang", "Selat Panjang", 7),
                ("Sampit", "Tanjung Perak", 6), ("Sri Mandah Moro", "Tanjung Pinang", 5),
                ("Lorens", "Tanjung Perak", 5), ("Bima", "Tanjung Perak", 4),
                ("Gilimanuk", "Ketapang", 4), ("Gili Meno", "Padang Bai", 4),
                ("Pulau Burung", "Sekupang", 3), ("Labuan Bajo", "Lombok", 3),
                ("Bima", "Padang Bai", 3), ("Bangsal", "Padang Bai", 3), ("Lembar", "Semayang", 3),
                ("Maumere", "Tanjung Perak", 3), ("Sekupang", "Tembilahan", 2),
                ("Tanjung Pinang", "Telaga Punggur", 2), ("Labuan Bajo", "Soekarno Hatta", 2),
                ("Moro", "Tanjung Pinang", 2), ("Benoa", "Labuan Bajo", 2), ("Kumai", "Lembar", 2),
                ("Gili Mas", "Semayang", 2), ("Labuan Bajo", "Tanjung Perak", 2),
                ("Tanjung Pinang Kepri", "Telaga Punggur Batam", 2), ("Pantoloan", "Semayang", 1),
                ("Maumere", "Soekarno Hatta", 1), ("Sekupang", "Tanjung Berlian", 1),
                ("Sekupang", "Urung", 1), ("Sekupang", "Tanjung Balai Karimun", 1),
                ("Sekupang", "Sungai Guntung", 1), ("Sekupang", "Tanjung Harapan", 1),
                ("Lembar", "Pantoloan", 1), ("Semayang", "tenau", 1),
                ("Tanjung Batu", "Tanjung Pinang Kepri", 1), ("Baubau", "Tanjung Perak", 1),
                ("Tanjung Perak", "Trisakti Banjarmasin", 1), ("Tanjung Batu", "Tanjung Pinang", 1),
                ("Haka Guntung", "Sekupang", 1), ("Lawuleba", "Trisakti", 1),
                ("Jagoh Dabo Singkep", "Tanjung Pinang", 1), ("Durai", "Tanjung Pinang", 1),
                ("Padang Bai", "Semayang", 1), ("Tanjung Perak", "Tenau", 1),
                ("Sadang Bui", "Tanjung Perak", 1), ("Durai", "Sekupang", 1),
                ("Lawuleba", "Tanjung Perak", 1), ("Tanjung Perak", "Yos Sudarso", 1),
                ("Kumai", "Tenau", 1), ("IPPI", "Tanjung Perak", 1), ("Sabandar Kepri", "Sekupang", 1),
                ("Tanjung Lingga", "Tanjung Perak", 1), ("Sepinggan", "Tanjung Perak", 1),
                ("Semayang", "Tanjung Merah", 1), ("Tanjung Emas", "Tanjung Emas", 1),
                ("Bakauheni", "Tanjung Emas", 1), ("Kumai", "Wae klambu", 1), ("Sampit", "Tenau", 1),
                ("Helong", "Tanjung Perak", 1), ("Flores", "Tanjung Perak", 1), ("Dumai", "Tanjung Perak", 1)
            ]
            
        max_count_laut = max([r[2] for r in routes_laut_all]) if routes_laut_all else 1
        col_map, col_legend = st.columns([3, 1])  
        with col_map:
            m_laut = folium.Map(location=[-2, 118], zoom_start=5)
            
            # Marker pelabuhan
            for port, info in port_coords_laut.items():
                folium.CircleMarker(
                    location=[info["lat"], info["lon"]],
                    radius=3,
                    color='#0E4A5A',
                    fill=True,
                    fill_color='#0E4A5A',
                    fill_opacity=0.5,
                    popup=port,
                    weight=1
                ).add_to(m_laut)
            
            # Garis rute (SEMUA 77 RUTE)
            for from_port, to_port, count in routes_laut_all:
                if from_port in port_coords_laut and to_port in port_coords_laut:
                    from_coord = [port_coords_laut[from_port]["lat"], port_coords_laut[from_port]["lon"]]
                    to_coord = [port_coords_laut[to_port]["lat"], port_coords_laut[to_port]["lon"]]
                    weight = 0.5 + (count / max_count_laut) * 4
                    color = "#0E4A5A" if count < 32 else "#F4B400" 
                    
                    folium.PolyLine(
                        locations=[from_coord, to_coord],
                        color=color,
                        weight=weight,
                        opacity=0.5,
                        tooltip=f"{from_port} → {to_port}: {count}"
                    ).add_to(m_laut)
            
            folium_static(m_laut, width=9500, height=400)
            st.markdown('</div>', unsafe_allow_html=True)
        with col_legend:
             st.markdown("""
            <div style="background: white; border-radius: 10px; padding: 12px; border: 1px solid #ddd; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                <b style="color: #0E4A5A;"> KETERANGAN</b>
                <hr style="margin: 8px 0;">
                <div style="margin-bottom: 12px;">
                    <span style="color: #F4B400; font-weight: bold;">🟡 TOP 3 RUTE TERBANYAK</span><br>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)            
        # 7. TABEL KELUHAN (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Top Keluhan Responden - Moda Laut</h4>', unsafe_allow_html=True)
        
        keluhan_laut = pd.DataFrame({
            'Keluhan': [
                'Fasilitas Kapal & Pelabuhan (Toilet kotor, AC kurang dingin, ruang tunggu panas, kursi terbatas)',
                'Layanan Tiket (Antrean panjang, harga tidak seragam, tiket cepat habis)',
                'Kemacetan (Terjadi kemacetan ketika memasuki area pelabuhan)',
                'Keterlambatan Kapal (Waktu keberangkatan tidak sesuai jadwal)'
            ],
            'Persentase (%)': [15, 14, 13, 5]
        })
        
        styled_keluhan_laut = (
            keluhan_laut
            .style
            .background_gradient(
                subset=['Persentase (%)'],
                cmap='YlOrBr'
            )
            .format({'Persentase (%)': '{:.0f}%'})
        )
        st.dataframe(styled_keluhan_laut, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        # ==================== KHUSUS MODA UDARA ====================
    elif selected == "Udara":
        
        # 1. KPI 4 KOTAK
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">IKM UDARA</div>
                <div class="kpi-value">{IKM_DATA['Udara']['value']:.2f}</div>
                <div class="kpi-category">{IKM_DATA['Udara']['category']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">KATEGORI</div>
                <div class="kpi-value">{IKM_DATA['Udara']['category']}</div>
                <div class="kpi-category">Indeks: {IKM_DATA['Udara']['value']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBAIK</div>
                <div class="kpi-value">Prasarana</div>
                <div class="kpi-category">82.85</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBURUK</div>
                <div class="kpi-value">Sarana</div>
                <div class="kpi-category">81.13</div>
            </div>
            """, unsafe_allow_html=True)
        
        # 2. BAR CHART NILAI ASPEK
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Analisis Kepuasan per Aspek - Moda Udara</h4>', unsafe_allow_html=True)
        
        aspek_udara = {"Prasarana": 82.85, "Sarana": 82.29, "Manajemen": 81.13}
        fig_aspect = go.Figure(data=[go.Bar(
            x=list(aspek_udara.keys()),
            y=list(aspek_udara.values()),
            marker_color=['#0E4A5A', '#F4B400', '#0E4A5A'],
            text=[f"{v:.2f}" for v in aspek_udara.values()],
            textposition='outside'
        )])
        fig_aspect.update_layout(
            height=300,
            yaxis_title="Indeks Kepuasan",
            yaxis_range=[78, 86],
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_aspect, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 3. TABEL INDIKATOR (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Instrumen dan Indikator Kepuasan - Moda Udara</h4>', unsafe_allow_html=True)
        
        indicator_data_udara = [
            {"No": 1, "Aspek": "Prasarana", "Indikator": "Proses penanganan check-in penumpang dan bagasi", "Skor": 81.87},
            {"No": 2, "Aspek": "Prasarana", "Indikator": "Kecepatan layanan pemeriksaan keamanan (security check)", "Skor": 83.69},
            {"No": 3, "Aspek": "Prasarana", "Indikator": "Kebersihan dan kenyamanan fasilitas terminal", "Skor": 84.88},
            {"No": 4, "Aspek": "Prasarana", "Indikator": "Keamanan selama di terminal", "Skor": 84.93},
            {"No": 5, "Aspek": "Prasarana", "Indikator": "Aksesibilitas transportasi dari/ke bandara", "Skor": 79.22},
            {"No": 6, "Aspek": "Prasarana", "Indikator": "Kesesuaian fasilitas bandara dengan standar", "Skor": 83.30},
            {"No": 7, "Aspek": "Prasarana", "Indikator": "Kemudahan integrasi antar moda transportasi", "Skor": 82.07},
            {"No": 8, "Aspek": "Sarana", "Indikator": "Ketepatan waktu & penanganan delay", "Skor": 79.06},
            {"No": 9, "Aspek": "Sarana", "Indikator": "Ketersediaan dan akurasi informasi penerbangan", "Skor": 81.63},
            {"No": 10, "Aspek": "Sarana", "Indikator": "Pelayanan petugas di gate dan selama penerbangan", "Skor": 83.36},
            {"No": 11, "Aspek": "Sarana", "Indikator": "Kebersihan dan kenyamanan pesawat", "Skor": 84.98},
            {"No": 12, "Aspek": "Sarana", "Indikator": "Penanganan bagasi", "Skor": 82.41},
            {"No": 13, "Aspek": "Manajemen", "Indikator": "Kemudahan mendapatkan tiket saat lebaran", "Skor": 80.94},
            {"No": 14, "Aspek": "Manajemen", "Indikator": "Keterjangkauan tarif tiket pesawat", "Skor": 76.80},
            {"No": 15, "Aspek": "Manajemen", "Indikator": "Sosialisasi keselamatan", "Skor": 82.07},
            {"No": 16, "Aspek": "Manajemen", "Indikator": "Kemudahan informasi jadwal & gangguan", "Skor": 82.02},
            {"No": 17, "Aspek": "Manajemen", "Indikator": "Pelayanan petugas posko lebaran", "Skor": 81.03},
            {"No": 18, "Aspek": "Manajemen", "Indikator": "Kepuasan umum penyelenggaraan angkutan udara", "Skor": 83.89},
        ]
        
        df_indicator_udara = pd.DataFrame(indicator_data_udara)
        
        styled_indicator_udara = (
            df_indicator_udara
            .style
            .background_gradient(
                subset=['Skor'],
                cmap='YlOrBr'
            )
            .format({'Skor': '{:.2f}'})
        )
        st.dataframe(styled_indicator_udara, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 4. PIE CHART MODA KE BANDARA
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Moda Menuju Bandara</h4>', unsafe_allow_html=True)
            
            moda_ke_bandara = {
                "Taksi Mobil Online": 53.0, "Mobil Pribadi": 23.5, "KA Bandara": 9.1,
                "Bus": 7.3, "Mobil Travel": 2.7, "Motor Pribadi": 2.3, "Ojek Motor Online": 1.1,
                "Shuttle Perusahaan": 0.2
            }
            
            fig_ke_bandara = go.Figure(data=[go.Pie(
                labels=[f"{k}" for k, v in moda_ke_bandara.items()],  # HANYA NAMA, TANPA PERSEN
                values=list(moda_ke_bandara.values()),
                marker=dict(colors=['#0E4A5A', '#1F6F8B', '#8EC1D6', '#F4B400', '#FFD166', '#E6E6E6', '#A8D4E6', '#C9E5F0']),
                textinfo='percent',  # HANYA PERSENTASE DI DALAM
                textposition='inside',
                textfont=dict(size=10),
                pull=[0.05 if v > 30 else 0 for v in moda_ke_bandara.values()],
                sort=False,
                hovertemplate='<b>%{label}</b><br>Persentase: %{percent}<br>Frekuensi: %{value}<extra></extra>'
            )])
            fig_ke_bandara.update_layout(
                height=380,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=10, r=120, t=10, b=10),  # margin kanan besar untuk legend
                showlegend=True,
                legend=dict(
                    orientation="v",
                    yanchor="top",
                    y=1,
                    xanchor="left",
                    x=1.02,  # legend di kanan chart
                    font=dict(size=9),
                    bgcolor='rgba(255,255,255,0.8)',
                    bordercolor='rgba(26,95,122,0.3)',
                    borderwidth=1
                )
            )
            st.plotly_chart(fig_ke_bandara, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Kelas Penerbangan</h4>', unsafe_allow_html=True)
            
            kelas_penerbangan = {
                "Kelas Ekonomi/Reguler": 97.7, "Kelas Bisnis": 2.3
            }
            
            fig_kelas = go.Figure(data=[go.Pie(
                labels=[f"{k}" for k, v in kelas_penerbangan.items()],
                values=list(kelas_penerbangan.values()),
                marker=dict(colors=['#0E4A5A', '#F4B400']),
                textinfo='percent',
                textposition='inside',
                textfont=dict(size=12),
                pull=[0.05 if v > 80 else 0 for v in kelas_penerbangan.values()],
                sort=False,
                hovertemplate='<b>%{label}</b><br>Persentase: %{percent}<br>Frekuensi: %{value}<extra></extra>'
            )])
            fig_kelas.update_layout(
                height=380,
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=10, r=120, t=10, b=10),
                showlegend=True,
                legend=dict(
                    orientation="v",
                    yanchor="top",
                    y=1,
                    xanchor="left",
                    x=1.02,
                    font=dict(size=11),
                    bgcolor='rgba(255,255,255,0.8)',
                    bordercolor='rgba(26,95,122,0.3)',
                    borderwidth=1
                )
            )
            st.plotly_chart(fig_kelas, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
                
        # 5. ASAL BANDARA & TUJUAN BANDARA (BAR CHART)
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Asal Bandara</h4>', unsafe_allow_html=True)
            
            # DATA ASAL BANDARA LENGKAP (SESUAI DATA BARU ANDA)
            asal_bandara_data = {
                "Soekarno Hatta": 116,
                "Mutiara": 70,
                "Mopah": 45,
                "Hasanuddin": 24,
                "Juanda": 23,
                "I Gusti Ngurah Rai": 16,
                "Hang Nadim": 15,
                "Labuan Bajo": 10,
                "Internasional Kuala Lumpur": 10,
                "Sultan Aji Muhammad Sulaiman Sepinggan": 9,
                "Lombok": 9,
                "Sam Ratulangi": 8,
                "Changi International Airport": 7,
                "Aji Pranoto": 7,
                "Eltari Kupang": 7,
                "Internasional Yogyakarta": 5,
                "Jenderal Ahmad Yani": 5,
                "International Minangkabau": 5,
                "Kualanamu": 4,
                "Komodo": 4,
                "Internasional Sultan Mahmud Badaruddin": 4,
                "Husein Sastranegara": 3,
                "Internasional Sultan Syarif Kasim": 3,
                "Adi Soemarmo": 2,
                "Tokyo International Airport (Haneda Airport)": 2,
                "Penang": 2,
                "Palu": 2,
                "Halim Perdanakusuma": 2,
                "Bandar Udara Internasional H.A.S. Hanandjoeddin": 1,
                "Banyuwangi": 1,
                "Samarinda": 1,
                "supadio": 1,
                "Supadio": 1,
                "Abdulrachman Saleh": 1,
                "Sanggata": 1,
                "Fatmawati Bengkulu": 1,
                "Don Mueang": 1,
                "frans seda": 1,
                "Bandar Udara Internasional Hong Kong": 1,
                "LOP": 1,
                "Sentani": 1,
                "Pekanbaru": 1,
                "Bandar Udara Sangia Nibandera": 1,
                "sulta babullah": 1,
                "Ternate": 1,
                "Iskandar": 1
            }
            
            # Hitung total dan persentase
            total_asal = sum(asal_bandara_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_asal = sorted(asal_bandara_data.items(), key=lambda x: x[1], reverse=True)
            labels_asal = [item[0] for item in sorted_asal]
            values_asal = [item[1] for item in sorted_asal]
            percentages_asal = [(v / total_asal) * 100 for v in values_asal]
            
            # Buat bar chart horizontal dengan warna BIRU
            fig_asal_bandara = go.Figure(data=[go.Bar(
                x=percentages_asal,
                y=labels_asal,
                orientation='h',
                marker_color='#0E4A5A',
                text=[f"{p:.1f}%" for p in percentages_asal],
                textposition='outside',
                textfont=dict(size=9)
            )])
            fig_asal_bandara.update_layout(
                height=550,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=9)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_asal) + 5]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=250, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_asal_bandara, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Tujuan Bandara</h4>', unsafe_allow_html=True)
            
            # DATA TUJUAN BANDARA LENGKAP (SESUAI DATA BARU ANDA)
            tujuan_bandara_data = {
                "Yogyakarta": 69,
                "Sultan Hasanuddin": 68,
                "Kualanamu": 66,
                "Juanda": 44,
                "Komodo": 33,
                "Soekarno-Hatta": 29,
                "Radin Inten": 18,
                "Lombok": 12,
                "I Gusti Ngurah Rai": 12,
                "Sam Ratulangi": 11,
                "Hang Nadim": 11,
                "silangit": 8,
                "Jendral Ahmad Yani": 5,
                "Dortheys Hiyo Eluay": 5,
                "Sultan Aji Muhammad Sulaiman Sepinggan Balikpapan": 4,
                "El Tari": 3,
                "Syamsudin Noor": 3,
                "Aji Pengeran Tumenggung Pranoto (AAP) Samarinda": 3,
                "Sultan Iskandar Muda": 2,
                "Supadio International Airport": 2,
                "Kalimarau": 2,
                "Minangkabau": 2,
                "Sultan Babullah": 2,
                "Sultan Syarif Kasim II": 2,
                "Abdul Rachman Saleh": 2,
                "Sultan Mahmud Badaruddin II": 2,
                "Adi Soemarmo": 2,
                "Zainuddin Abdul Madjid": 2,
                "Husein Sastranegara": 1,
                "Medan": 1,
                "Sentani": 1,
                "Dewandaru": 1,
                "Atang Sendjaja": 1,
                "Domine Eduard Osok": 1,
                "Fransiskus Xaverius Seda (MOF)": 1,
                "Sorowako": 1,
                "sultan thaha saifuddin": 1,
                "Silangit": 1,
                "changi singapura": 1,
                "Halim Perdana Kusuma": 1,
                "Kediri": 1
            }
            
            # Hitung total dan persentase
            total_tujuan = sum(tujuan_bandara_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_tujuan = sorted(tujuan_bandara_data.items(), key=lambda x: x[1], reverse=True)
            labels_tujuan = [item[0] for item in sorted_tujuan]
            values_tujuan = [item[1] for item in sorted_tujuan]
            percentages_tujuan = [(v / total_tujuan) * 100 for v in values_tujuan]
            
            # Buat bar chart horizontal dengan warna KUNING
            fig_tujuan_bandara = go.Figure(data=[go.Bar(
                x=percentages_tujuan,
                y=labels_tujuan,
                orientation='h',
                marker_color='#F4B400',
                text=[f"{p:.1f}%" for p in percentages_tujuan],
                textposition='outside',
                textfont=dict(size=9)
            )])
            fig_tujuan_bandara.update_layout(
                height=550,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=9)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_tujuan) + 5]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=280, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_tujuan_bandara, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        # 6. PETA PERGERAKAN BANDARA
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Peta Pergerakan Bandara - Moda Udara</h4>', unsafe_allow_html=True)
        
        # KOORDINAT BANDARA LENGKAP
        airport_coords = {
            "Soekarno Hatta": {"lat": -6.1256, "lon": 106.6559},
            "Kualanamu": {"lat": 3.6426, "lon": 98.8854},
            "Yogyakarta": {"lat": -7.7884, "lon": 110.4324},
            "Juanda": {"lat": -7.3798, "lon": 112.7867},
            "Sultan Hasanuddin": {"lat": -5.0616, "lon": 119.5534},
            "Mutiara": {"lat": -0.9025, "lon": 119.8900},
            "Hang Nadim": {"lat": 1.1200, "lon": 104.1180},
            "I Gusti Ngurah Rai": {"lat": -8.7489, "lon": 115.1667},
            "Komodo": {"lat": -8.4865, "lon": 119.8890},
            "Lombok": {"lat": -8.7573, "lon": 116.2767},
            "Sam Ratulangi": {"lat": 1.5458, "lon": 124.9194},
            "Radin Inten": {"lat": -5.2428, "lon": 105.1783},
            "Mopah": {"lat": -8.5859, "lon": 140.4011},
            "Sultan Aji Muhammad Sulaiman Sepinggan": {"lat": -1.2691, "lon": 116.8942},
            "Jendral Ahmad Yani": {"lat": -6.9770, "lon": 110.3750},
            "Halim Perdanakusuma": {"lat": -6.2664, "lon": 106.8910},
            "Supadio": {"lat": -0.1505, "lon": 109.4039},
            "Husein Sastranegara": {"lat": -6.9012, "lon": 107.5758},
            "Adi Soemarmo": {"lat": -7.5161, "lon": 110.7561},
            "Changi International Airport": {"lat": 1.3644, "lon": 103.9915},
            "Internasional Kuala Lumpur": {"lat": 2.7456, "lon": 101.7099},
            "Penang": {"lat": 5.2971, "lon": 100.2814},
            "Silangit": {"lat": 2.2578, "lon": 98.9897},
            "Labuan Bajo": {"lat": -8.4965, "lon": 119.8890},
            "Eltari Kupang": {"lat": -10.1711, "lon": 123.6709},
            "Aji Pranoto": {"lat": -0.5036, "lon": 117.1561},
            "Internasional Yogyakarta": {"lat": -7.7884, "lon": 110.4324},
            "Sultan Iskandar Muda": {"lat": 5.5231, "lon": 95.4199},
            "Syamsudin Noor": {"lat": -3.4429, "lon": 114.7625},
            "Supadio International Airport": {"lat": -0.1505, "lon": 109.4039},
            "Sultan Babullah": {"lat": 0.8349, "lon": 127.3813},
            "Sultan Syarif Kasim II": {"lat": 0.4605, "lon": 101.4445},
            "Sultan Mahmud Badaruddin II": {"lat": -2.8983, "lon": 104.6971},
            "International Minangkabau": {"lat": -0.8746, "lon": 100.3522},
            "Zainuddin Abdul Madjid": {"lat": -8.5774, "lon": 116.2873},
            "Dortheys Hiyo Eluay": {"lat": -2.5765, "lon": 140.5142},
            "El Tari": {"lat": -10.1711, "lon": 123.6709},
            "Aji Pengeran Tumenggung Pranoto (AAP) Samarinda": {"lat": -0.5036, "lon": 117.1561},
            "Kalimarau": {"lat": 1.5939, "lon": 114.9746},
            "Abdul Rachman Saleh": {"lat": -7.9788, "lon": 112.6187},
            "Halim Perdana Kusuma": {"lat": -6.2664, "lon": 106.8910},
            "Fransiskus Xaverius Seda (MOF)": {"lat": -8.6356, "lon": 122.2410},
            "Sentani": {"lat": -2.5765, "lon": 140.5142},
            "Ternate": {"lat": 0.8349, "lon": 127.3813},
            "Bandar Udara Sangia Nibandera": {"lat": -4.0872, "lon": 122.4252},
            "Sorowako": {"lat": -2.5333, "lon": 121.3667},
            "Kediri": {"lat": -7.8160, "lon": 112.0110},
            "Pekanbaru": {"lat": 0.4605, "lon": 101.4445},
            "Palembang": {"lat": -2.9761, "lon": 104.7754},
            "Banyuwangi": {"lat": -8.2180, "lon": 114.3760},
            "Samarinda": {"lat": -0.5036, "lon": 117.1561},
            "Sanggata": {"lat": 0.5093, "lon": 117.4576},
            "Fatmawati Bengkulu": {"lat": -3.8634, "lon": 102.3308},
            "Don Mueang": {"lat": 13.9125, "lon": 100.6067},
            "Bandar Udara Internasional H.A.S. Hanandjoeddin": {"lat": -2.7451, "lon": 107.7542},
            "frans seda": {"lat": -8.6356, "lon": 122.2410},
            "Bandar Udara Internasional Hong Kong": {"lat": 22.3080, "lon": 113.9185},
            "LOP": {"lat": -8.7573, "lon": 116.2767},
            "sulta babullah": {"lat": 0.8349, "lon": 127.3813},
            "Iskandar": {"lat": -2.5765, "lon": 140.5142},
            "Atang Sendjaja": {"lat": -6.2664, "lon": 106.8910},
            "Dewandaru": {"lat": -6.2664, "lon": 106.8910},
            "Domine Eduard Osok": {"lat": -0.8922, "lon": 131.2878},
            "Minangkabau": {"lat": -0.8746, "lon": 100.3522},
            "changi singapura": {"lat": 1.3644, "lon": 103.9915},
            "sultan thaha saifuddin": {"lat": -1.6463, "lon": 103.6426},
            "Silangit": {"lat": 2.2578, "lon": 98.9897},
        }
        
        # SEMUA RUTE PENERBANGAN (133 RUTE LENGKAP SESUAI DATA BARU ANDA)
        routes_udara = [
            ("Mutiara", "Sultan Hasanuddin", 46), ("Kualanamu", "Soekarno Hatta", 32),
            ("Radin Inten", "Soekarno Hatta", 18), ("Juanda", "Mopah", 16),
            ("I Gusti Ngurah Rai", "Komodo", 13), ("Soekarno Hatta", "Yogyakarta", 11),
            ("Internasional Kuala Lumpur", "Yogyakarta", 8), ("Soekarno Hatta", "silangit", 8),
            ("Mutiara", "Sam Ratulangi", 8), ("Hang Nadim", "Yogyakarta", 8),
            ("Juanda", "Mutiara", 8), ("Hasanuddin", "Juanda", 8), ("Hang Nadim", "Soekarno Hatta", 8),
            ("Labuan Bajo", "Soekarno-Hatta", 7), ("Juanda", "Komodo", 7), ("Hang Nadim", "Kualanamu", 7),
            ("Eltari Kupang", "Komodo", 7), ("Aji Pranoto", "Yogyakarta", 6),
            ("Sultan Aji Muhammad Sulaiman Sepinggan", "Yogyakarta", 6), ("Changi International Airport", "Yogyakarta", 6),
            ("Lombok", "Soekarno Hatta", 6), ("Kualanamu", "Mopah", 6), ("Mopah", "Soekarno-Hatta", 5),
            ("Soekarno Hatta", "Sultan Hasanuddin", 5), ("Mutiara", "Soekarno-Hatta", 5),
            ("Mopah", "Sultan Hasanuddin", 5), ("Dortheys Hiyo Eluay", "Mopah", 5),
            ("Juanda", "Lombok", 4), ("Komodo", "Soekarno Hatta", 4),
            ("Internasional Sultan Mahmud Badaruddin", "Yogyakarta", 4), ("Juanda", "Soekarno Hatta", 4),
            ("Hasanuddin", "I Gusti Ngurah Rai", 3), ("Juanda", "Kualanamu", 3),
            ("I Gusti Ngurah Rai", "Yogyakarta", 3), ("Internasional Sultan Syarif Kasim", "Yogyakarta", 3),
            ("Lombok", "Soekarno-Hatta", 3), ("I Gusti Ngurah Rai", "Lombok", 3),
            ("Kualanamu", "Sultan Aji Muhammad Sulaiman Sepinggan", 3), ("Hasanuddin", "Soekarno-Hatta", 3),
            ("Jenderal Ahmad Yani", "Kualanamu", 3), ("El Tari", "Hasanuddin", 3),
            ("Hasanuddin", "Sultan Babullah", 2), ("Juanda", "Sultan Hasanuddin", 2),
            ("Palu", "Sultan Hasanuddin", 2), ("Adi Soemarmo", "Soekarno Hatta", 2),
            ("Abdul Rachman Saleh", "Soekarno Hatta", 2), ("International Minangkabau", "Komodo", 2),
            ("Husein Sastranegara", "Kualanamu", 2), ("Hasanuddin", "Jendral Ahmad Yani", 2),
            ("Soekarno Hatta", "Sultan Syarif Kasim II", 2), ("Hasanuddin", "Sam Ratulangi", 2),
            ("Juanda", "Sultan Aji Muhammad Sulaiman Sepinggan Balikpapan", 2),
            ("Sam Ratulangi", "Yogyakarta", 2), ("Internasional Kuala Lumpur", "Kualanamu", 2),
            ("Soekarno Hatta", "Syamsudin Noor", 2), ("International Minangkabau", "Kualanamu", 2),
            ("Sam Ratulangi", "Sultan Hasanuddin", 2), ("Soekarno Hatta", "Sultan Iskandar Muda", 2),
            ("Adi Soemarmo", "Kualanamu", 2), ("Soekarno Hatta", "Supadio International Airport", 2),
            ("Aji Pengeran Tumenggung Pranoto (AAP) Samarinda", "Juanda", 2),
            ("I Gusti Ngurah Rai", "Soekarno Hatta", 2), ("Halim Perdanakusuma", "Juanda", 2),
            ("Tokyo International Airport (Haneda Airport)", "Yogyakarta", 2), ("Juanda", "Sam Ratulangi", 2),
            # Rute frekuensi 1 (semua dimasukkan)
            ("Banyuwangi", "Zainuddin Abdul Madjid", 1), ("Internasional Yogyakarta", "Sultan Hasanuddin", 1),
            ("Internasional Yogyakarta", "Kalimarau", 1), ("Mopah", "Zainuddin Abdul Madjid", 1),
            ("Don Mueang", "Kualanamu", 1), ("Jendral Ahmad Yani", "Sam Ratulangi", 1),
            ("Sanggata", "Yogyakarta", 1), ("Aji Pengeran Tumenggung Pranoto (AAP) Samarinda", "Samarinda", 1),
            ("Yogyakarta", "supadio", 1), ("Supadio", "Yogyakarta", 1), ("Medan", "Penang", 1),
            ("Kualanamu", "Yogyakarta", 1), ("Kualanamu", "Soekarno-Hatta", 1),
            ("Jendral Ahmad Yani", "Mopah", 1), ("Kualanamu", "Penang", 1),
            ("Mutiara", "Sultan Mahmud Badaruddin II", 1), ("I Gusti Ngurah Rai", "frans seda", 1),
            ("Komodo", "Lombok", 1), ("Atang Sendjaja", "Mopah", 1),
            ("Hang Nadim", "Internasional Yogyakarta", 1), ("Mopah", "Sentani", 1),
            ("Mutiara", "Yogyakarta", 1), ("Domine Eduard Osok", "Mopah", 1),
            ("Dewandaru", "Mopah", 1), ("Minangkabau", "Mopah", 1),
            ("Jenderal Ahmad Yani", "Sultan Aji Muhammad Sulaiman Sepinggan Balikpapan", 1),
            ("I Gusti Ngurah Rai", "Labuan Bajo", 1), ("Bandar Udara Internasional H.A.S. Hanandjoeddin", "Yogyakarta", 1),
            ("Mopah", "Sultan Mahmud Badaruddin II", 1), ("International Minangkabau", "Yogyakarta", 1),
            ("Bandar Udara Internasional Hong Kong", "Yogyakarta", 1), ("Lombok", "Yogyakarta", 1),
            ("Komodo", "Labuan Bajo", 1), ("Abdulrachman Saleh", "Yogyakarta", 1),
            ("Hang Nadim", "Soekarno-Hatta", 1), ("Internasional Yogyakarta", "Soekarno-Hatta", 1),
            ("Juanda", "Sentani", 1), ("Jendral Ahmad Yani", "Soekarno Hatta", 1),
            ("Jenderal Ahmad Yani", "Sultan Hasanuddin", 1), ("Sam Ratulangi", "Soekarno-Hatta", 1),
            ("Sultan Hasanuddin", "Ternate", 1), ("Hasanuddin", "Sultan Aji Muhammad Sulaiman Sepinggan Balikpapan", 1),
            ("Lombok", "Pekanbaru", 1), ("I Gusti Ngurah Rai", "Mutiara", 1), ("Iskandar", "Juanda", 1),
            ("Aji Pranoto", "Juanda", 1), ("Changi International Airport", "Komodo", 1),
            ("Juanda", "Syamsudin Noor", 1), ("Fransiskus Xaverius Seda (MOF)", "Kualanamu", 1),
            ("Komodo", "Sultan Hasanuddin", 1), ("Soekarno Hatta", "changi singapura", 1),
            ("Hang Nadim", "Juanda", 1), ("Kediri", "Lombok", 1), ("Lombok", "Sultan Hasanuddin", 1),
            ("Silangit", "Soekarno Hatta", 1), ("Soekarno Hatta", "sultan thaha saifuddin", 1),
            ("Sultan Hasanuddin", "sulta babullah", 1), ("Halim Perdana Kusuma", "Soekarno Hatta", 1),
            ("Minangkabau", "Soekarno Hatta", 1), ("Bandar Udara Sangia Nibandera", "Sorowako", 1),
            ("LOP", "Soekarno-Hatta", 1), ("Husein Sastranegara", "Labuan Bajo", 1),
            ("Juanda", "Kalimarau", 1), ("Kualanamu", "Sam Ratulangi", 1),
            ("Husein Sastranegara", "I Gusti Ngurah Rai", 1), ("Internasional Yogyakarta", "Kualanamu", 1),
            ("Fatmawati Bengkulu", "Kualanamu", 1), ("Juanda", "Soekarno-Hatta", 1)
        ]
        
        max_count_udara = max([r[2] for r in routes_udara]) if routes_udara else 1
        col_map, col_legend = st.columns([3, 1])
        with col_map:
            m_udara = folium.Map(location=[-2, 118], zoom_start=5)
            
            # Marker bandara
            for airport, info in airport_coords.items():
                folium.CircleMarker(
                    location=[info["lat"], info["lon"]],
                    radius=3,
                    color='#0E4A5A',
                    fill=True,
                    fill_color='#0E4A5A',
                    fill_opacity=0.5,
                    popup=airport,
                    weight=1
                ).add_to(m_udara)
            
            # Garis rute (SEMUA 133 RUTE)
            for i, (from_apt, to_apt, count) in enumerate(routes_udara):
                if from_apt in airport_coords and to_apt in airport_coords:
                    from_coord = [airport_coords[from_apt]["lat"], airport_coords[from_apt]["lon"]]
                    to_coord = [airport_coords[to_apt]["lat"], airport_coords[to_apt]["lon"]]
                    weight = 0.5 + (count / max_count_udara) * 4
                    color = "#0E4A5A" if count < 18 else "#F4B400" 
                    
                    folium.PolyLine(
                        locations=[from_coord, to_coord],
                        color=color,
                        weight=weight,
                        opacity=0.5,
                        tooltip=f"{from_apt} → {to_apt}: {count}"
                    ).add_to(m_udara)
            
            folium_static(m_udara, width=950, height=450)
            st.markdown('</div>', unsafe_allow_html=True)
        with col_legend:
             st.markdown("""
            <div style="background: white; border-radius: 10px; padding: 12px; border: 1px solid #ddd; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                <b style="color: #0E4A5A;"> KETERANGAN</b>
                <hr style="margin: 8px 0;">
                <div style="margin-bottom: 12px;">
                    <span style="color: #F4B400; font-weight: bold;">🟡 TOP 3 RUTE TERBANYAK</span><br>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)                     
        # 7. TABEL KELUHAN (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Top Keluhan Responden - Moda Udara</h4>', unsafe_allow_html=True)
        
        keluhan_udara = pd.DataFrame({
            'Keluhan': [
                'Tiket (Harga mahal, tiket cepat habis sehingga sulit mendapatkan tiket)',
                'Penerbangan (Sering delay lama tanpa informasi jelas, penanganan bagasi lambat)',
                'Antrean (Check-in panjang, jarak ke gate jauh, mesin self check-in rusak)'
            ],
            'Persentase (%)': [37, 20, 15]
        })
        
        styled_keluhan_udara = (
            keluhan_udara
            .style
            .background_gradient(
                subset=['Persentase (%)'],
                cmap='YlOrBr'
            )
            .format({'Persentase (%)': '{:.0f}%'})
        )
        st.dataframe(styled_keluhan_udara, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        # ==================== KHUSUS MODA MOTOR PRIBADI ====================
    elif selected == "Motor Pribadi":
        
        # 1. KPI 4 KOTAK
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">IKM MOTOR PRIBADI</div>
                <div class="kpi-value">{IKM_DATA['Motor Pribadi']['value']:.2f}</div>
                <div class="kpi-category">{IKM_DATA['Motor Pribadi']['category']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">KATEGORI</div>
                <div class="kpi-value">{IKM_DATA['Motor Pribadi']['category']}</div>
                <div class="kpi-category">Indeks: {IKM_DATA['Motor Pribadi']['value']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBAIK</div>
                <div class="kpi-value">Umum</div>
                <div class="kpi-category">79.52</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBURUK</div>
                <div class="kpi-value">Manajemen Transportasi</div>
                <div class="kpi-category">76.90</div>
            </div>
            """, unsafe_allow_html=True)
        
        # 2. BAR CHART NILAI ASPEK
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Analisis Kepuasan per Aspek - Moda Motor Pribadi</h4>', unsafe_allow_html=True)
        
        aspek_motor = {"Umum": 79.52, "Manajemen Transportasi": 76.90}
        fig_aspect = go.Figure(data=[go.Bar(
            x=list(aspek_motor.keys()),
            y=list(aspek_motor.values()),
            marker_color=['#0E4A5A', '#F4B400'],
            text=[f"{v:.2f}" for v in aspek_motor.values()],
            textposition='outside'
        )])
        fig_aspect.update_layout(
            height=300,
            yaxis_title="Indeks Kepuasan",
            yaxis_range=[70, 85],
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_aspect, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 3. TABEL INDIKATOR (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Instrumen dan Indikator Kepuasan - Moda Motor Pribadi</h4>', unsafe_allow_html=True)
        
        indicator_data_motor = [
            {"No": 1, "Aspek": "Umum", "Indikator": "Ketersediaan SPBU, SPKLU, fasilitas penambahan air dan angin", "Skor": 82.14},
            {"No": 2, "Aspek": "Umum", "Indikator": "Ketersediaan dan kebersihan rest area", "Skor": 78.52},
            {"No": 3, "Aspek": "Umum", "Indikator": "Ketersediaan rambu, marka, petunjuk arah, APILL", "Skor": 80.39},
            {"No": 4, "Aspek": "Umum", "Indikator": "Kemudahan integrasi antar moda transportasi", "Skor": 77.05},
            {"No": 5, "Aspek": "Manajemen Transportasi", "Indikator": "Pengaturan lalu lintas contra flow, one way", "Skor": 77.86},
            {"No": 6, "Aspek": "Manajemen Transportasi", "Indikator": "Optimalisasi gerbang/pintu tol", "Skor": 70.15},
            {"No": 7, "Aspek": "Manajemen Transportasi", "Indikator": "Sosialisasi keselamatan", "Skor": 75.63},
            {"No": 8, "Aspek": "Manajemen Transportasi", "Indikator": "Kemudahan informasi rekayasa lalu lintas", "Skor": 78.38},
            {"No": 9, "Aspek": "Manajemen Transportasi", "Indikator": "Ketersediaan fasilitas Posko Lebaran", "Skor": 80.31},
            {"No": 10, "Aspek": "Manajemen Transportasi", "Indikator": "Respon petugas terhadap pengaduan", "Skor": 79.04},
        ]
        
        df_indicator_motor = pd.DataFrame(indicator_data_motor)
        
        styled_indicator_motor = (
            df_indicator_motor
            .style
            .background_gradient(
                subset=['Skor'],
                cmap='YlOrBr'
            )
            .format({'Skor': '{:.2f}'})
        )
        st.dataframe(styled_indicator_motor, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 4. PROVINSI ASAL & TUJUAN - BAR CHART
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Provinsi Asal Perjalanan</h4>', unsafe_allow_html=True)
            
            # DATA PROVINSI ASAL (HASIL PERHITUNGAN)
            provinsi_asal_data = {
                "Jawa Barat": 108,
                "DKI Jakarta": 82,
                "Jawa Timur": 82,
                "Sumatera Utara": 54,
                "Lampung": 62,
                "Jawa Tengah": 56,
                "Banten": 35,
                "DI Yogyakarta": 17,
                "Sumatera Barat": 21,
                "Bali": 15,
                "Sumatera Selatan": 24,
                "Riau": 6,
                "jambi":2,
                
                
            }
            
            # Hitung total dan persentase
            total_asal = sum(provinsi_asal_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_asal = sorted(provinsi_asal_data.items(), key=lambda x: x[1], reverse=True)
            labels_asal = [item[0] for item in sorted_asal]
            values_asal = [item[1] for item in sorted_asal]
            percentages_asal = [(v / total_asal) * 100 for v in values_asal]
            
            # Buat bar chart horizontal dengan warna BIRU
            fig_asal = go.Figure(data=[go.Bar(
                x=percentages_asal,
                y=labels_asal,
                orientation='h',
                marker_color='#0E4A5A',
                text=[f"{p:.1f}%" for p in percentages_asal],
                textposition='outside',
                textfont=dict(size=10)
            )])
            fig_asal.update_layout(
                height=500,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=10)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_asal) + 5]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=130, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_asal, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Provinsi Tujuan Perjalanan</h4>', unsafe_allow_html=True)
            
            # DATA PROVINSI TUJUAN (HASIL PERHITUNGAN)
            provinsi_tujuan_data = {
                "Jawa Barat": 75,
                "Jawa Tengah": 92,
                "Sumatera Utara": 57,
                "Lampung": 83,
                "Jawa Timur": 98,
                "DI Yogyakarta": 37,
                "Sumatera Selatan": 32,
                "DKI Jakarta": 28,
                "Banten": 7,
                "Sumatera Barat": 26,
                "Bali": 21,
                "Riau": 1,
                "Aceh": 2,
                "kepulauan Bangka Belitung":2
                
                
            }
            
            # Hitung total dan persentase
            total_tujuan = sum(provinsi_tujuan_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_tujuan = sorted(provinsi_tujuan_data.items(), key=lambda x: x[1], reverse=True)
            labels_tujuan = [item[0] for item in sorted_tujuan]
            values_tujuan = [item[1] for item in sorted_tujuan]
            percentages_tujuan = [(v / total_tujuan) * 100 for v in values_tujuan]
            
            # Buat bar chart horizontal dengan warna KUNING
            fig_tujuan = go.Figure(data=[go.Bar(
                x=percentages_tujuan,
                y=labels_tujuan,
                orientation='h',
                marker_color='#F4B400',
                text=[f"{p:.1f}%" for p in percentages_tujuan],
                textposition='outside',
                textfont=dict(size=10)
            )])
            fig_tujuan.update_layout(
                height=500,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=10)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_tujuan) + 5]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=130, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_tujuan, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        # 5. PETA PERGERAKAN MOTOR PRIBADI
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Peta Pergerakan - Moda Motor Pribadi</h4>', unsafe_allow_html=True)
        
        # KOORDINAT KOTA/KABUPATEN LENGKAP
        city_coords_motor = {
            "Jakarta": {"lat": -6.2088, "lon": 106.8456},
            "Bandung": {"lat": -6.9175, "lon": 107.6191},
            "Medan": {"lat": 3.5952, "lon": 98.6722},
            "Langkat": {"lat": 3.7175, "lon": 98.5000},
            "Bekasi": {"lat": -6.2340, "lon": 106.9930},
            "Indramayu": {"lat": -6.3260, "lon": 108.3200},
            "Brebes": {"lat": -6.8700, "lon": 109.0400},
            "Cilacap": {"lat": -7.7220, "lon": 109.0000},
            "Bandar Lampung": {"lat": -5.3971, "lon": 105.2664},
            "Tanggamus": {"lat": -5.3970, "lon": 104.7500},
            "Majalengka": {"lat": -6.8350, "lon": 108.2200},
            "Tasikmalaya": {"lat": -7.3270, "lon": 108.2140},
            "Cikarang": {"lat": -6.2560, "lon": 107.1520},
            "Yogyakarta": {"lat": -7.7956, "lon": 110.3695},
            "Karawang": {"lat": -6.3220, "lon": 107.3070},
            "Lubuk Pakam": {"lat": 3.5550, "lon": 98.8800},
            "Bogor": {"lat": -6.5970, "lon": 106.7910},
            "Purwokerto": {"lat": -7.4210, "lon": 109.2330},
            "Cirebon": {"lat": -6.7320, "lon": 108.5670},
            "Boyolali": {"lat": -7.5270, "lon": 110.5910},
            "Semarang": {"lat": -7.0051, "lon": 110.4381},
            "Banjarnegara": {"lat": -7.4000, "lon": 109.6830},
            "Kuningan": {"lat": -6.9790, "lon": 108.4830},
            "Pemalang": {"lat": -6.8880, "lon": 109.3840},
            "Purbalingga": {"lat": -7.3890, "lon": 109.3640},
            "Tegal": {"lat": -6.8700, "lon": 109.1400},
            "Pekalongan": {"lat": -6.8880, "lon": 109.6720},
            "Siantar": {"lat": 2.9580, "lon": 99.0590},
            "Stabat": {"lat": 3.7510, "lon": 98.4600},
            "Palembang": {"lat": -2.9761, "lon": 104.7754},
            "Way Kanan": {"lat": -4.6100, "lon": 104.5000},
            "Pasuruan": {"lat": -7.6450, "lon": 112.9070},
            "Surabaya": {"lat": -7.2575, "lon": 112.7521},
            "Lamongan": {"lat": -7.1111, "lon": 112.4200},
            "Ponorogo": {"lat": -7.8680, "lon": 111.4630},
            "Tangerang": {"lat": -6.1780, "lon": 106.6300},
            "Lampung Barat": {"lat": -5.2000, "lon": 104.2000},
            "Gunungkidul": {"lat": -7.9680, "lon": 110.6000},
            "Wonosari": {"lat": -7.9680, "lon": 110.6000},
            "Lampung Selatan": {"lat": -5.6000, "lon": 105.3500},
            "Lampung Tengah": {"lat": -5.0000, "lon": 105.0000},
            "Denpasar": {"lat": -8.6705, "lon": 115.2126},
            "Banyuwangi": {"lat": -8.2180, "lon": 114.3760},
            "Lampung Timur": {"lat": -5.1000, "lon": 105.5000},
            "Lampung Utara": {"lat": -4.8000, "lon": 104.7000},
            "Garut": {"lat": -7.2150, "lon": 107.9020},
            "Subang": {"lat": -6.5710, "lon": 107.7580},
            "Depok": {"lat": -6.4025, "lon": 106.7942},
            "Sidoarjo": {"lat": -7.4530, "lon": 112.7170},
            "Solo": {"lat": -7.5580, "lon": 110.8330},
            "Prabumulih": {"lat": -3.4333, "lon": 104.2333},
            "Kebumen": {"lat": -7.6720, "lon": 109.6550},
            "Metro": {"lat": -5.1131, "lon": 105.3067},
            "Pesawaran": {"lat": -5.4298, "lon": 105.1794},
            "Cikampek": {"lat": -6.4180, "lon": 107.4560},
            "Kendal": {"lat": -6.9200, "lon": 110.2020},
            "Klaten": {"lat": -7.7020, "lon": 110.6060},
            "Madiun": {"lat": -7.6230, "lon": 111.5260},
            "Jombang": {"lat": -7.5460, "lon": 112.2330},
            "Gresik": {"lat": -7.1560, "lon": 112.6560},
            "Probolinggo": {"lat": -7.7540, "lon": 113.2150},
            "Sampang": {"lat": -7.1880, "lon": 113.2390},
            "Malang": {"lat": -7.9839, "lon": 112.6214},
            "Lumajang": {"lat": -8.1330, "lon": 113.2210},
            "Mojokerto": {"lat": -7.4670, "lon": 112.4330},
            "Kediri": {"lat": -7.8160, "lon": 112.0110},
            "Tuban": {"lat": -6.8940, "lon": 112.0640},
            "Ngawi": {"lat": -7.4040, "lon": 111.4460},
            "Sragen": {"lat": -7.4320, "lon": 111.0190},
            "Madura": {"lat": -7.0000, "lon": 113.5000},
            "Ciamis": {"lat": -7.3270, "lon": 108.2140},
            "Slawi": {"lat": -6.9830, "lon": 109.1330},
            "Betung": {"lat": -2.7833, "lon": 104.7333},
            "Pesisir Barat": {"lat": -5.2000, "lon": 104.2000},
            "Banjar": {"lat": -7.3740, "lon": 108.5340},
            "Rantauprapat": {"lat": 2.0000, "lon": 99.8333},
            "Karo": {"lat": 3.1167, "lon": 98.3000},
            "Asahan": {"lat": 2.8000, "lon": 99.7000},
            "Tanjung Pura": {"lat": 3.8833, "lon": 98.5167},
            "Tebing Tinggi": {"lat": 3.3333, "lon": 99.1667},
            "Binjai": {"lat": 3.6000, "lon": 98.4833},
            "Deli Serdang": {"lat": 3.5500, "lon": 98.6833},
            "Pangkalan Brandan": {"lat": 4.0333, "lon": 98.2833},
            "Serdang Bedagai": {"lat": 3.3667, "lon": 98.9667},
            "Sicincin": {"lat": -0.6000, "lon": 100.4000},
            "Bukittinggi": {"lat": -0.3056, "lon": 100.3692},
            "Padang": {"lat": -0.9471, "lon": 100.4172},
            "Solok": {"lat": -0.8000, "lon": 100.6500},
            "Payakumbuh": {"lat": -0.2167, "lon": 100.6333},
            "Lima Puluh Kota": {"lat": -0.2500, "lon": 100.8000},
            "Kisaran": {"lat": 2.9830, "lon": 99.6170},
            "Pacitan": {"lat": -8.1840, "lon": 111.1000},
            "Wonogiri": {"lat": -7.8170, "lon": 110.9180},
            "Batang": {"lat": -6.9000, "lon": 109.7330},
            "Kartasura": {"lat": -7.5500, "lon": 110.7500},
            "Rembang": {"lat": -6.7167, "lon": 111.3500},
            "Trawas": {"lat": -7.6000, "lon": 112.6000},
            "Mungkid": {"lat": -7.5000, "lon": 110.2000},
            "Oku Timur": {"lat": -3.8000, "lon": 104.8000},
            "Jambi": {"lat": -1.6101, "lon": 103.6131},
            "Pematang Siantar": {"lat": 2.9580, "lon": 99.0590},
            "Kuningan": {"lat": -6.9790, "lon": 108.4830},
            "Pasar Minggu": {"lat": -6.2833, "lon": 106.8333},
            "Tarutung": {"lat": 2.0000, "lon": 98.9667},
            "Bondowoso": {"lat": -7.9167, "lon": 113.8167},
            "Pandaan": {"lat": -7.6500, "lon": 112.6833},
            "Ngawi": {"lat": -7.4040, "lon": 111.4460},
            "Nganjuk": {"lat": -7.6030, "lon": 111.8980},
            "Bojonegoro": {"lat": -7.1540, "lon": 111.8760},
            "Sragen": {"lat": -7.4320, "lon": 111.0190},
            "Salatiga": {"lat": -7.3300, "lon": 110.5000},
            "Batusangkar": {"lat": -0.4167, "lon": 100.4500},
            "Kampar": {"lat": 0.2333, "lon": 101.1500},
            "Rantau Parapat": {"lat": 2.7000, "lon": 98.9000},
            "Tapanuli Utara": {"lat": 2.0000, "lon": 99.0000},
            "Tanjung Raja": {"lat": -3.9167, "lon": 104.7500},
            "Tugumulyo": {"lat": -2.4000, "lon": 104.8500},
            "Karangendah": {"lat": -6.7000, "lon": 108.4000},
            "Kayuagung": {"lat": -3.3833, "lon": 104.8333},
            "Belitang": {"lat": -3.3333, "lon": 104.8667},
            "Banyuasin": {"lat": -2.8000, "lon": 104.5000},
            "Bangka": {"lat": -2.0000, "lon": 105.5000},
            "Lahat": {"lat": -3.7833, "lon": 103.5333},
            "Indralaya": {"lat": -3.2167, "lon": 104.6500},
            "Sei Rampah": {"lat": 3.4500, "lon": 98.9333},
            "Humbang Hasundutan": {"lat": 2.2000, "lon": 98.8000},
            "Sukoharjo": {"lat": -7.6833, "lon": 110.8333},
            "Situbondo": {"lat": -7.6830, "lon": 114.0500},
            "Sleman": {"lat": -7.6833, "lon": 110.3333},
            "Jepara": {"lat": -6.6000, "lon": 110.6667},
            "Tanah Datar": {"lat": -0.4500, "lon": 100.5833},
            "Galang Pakam": {"lat": 3.4333, "lon": 98.8667},
            "Mesuji": {"lat": -4.0667, "lon": 105.4000},
            "Kudus": {"lat": -6.8050, "lon": 110.8400},
            "Padang Panjang": {"lat": -0.4500, "lon": 100.4000},
            "Alahan Panjang": {"lat": -0.6833, "lon": 100.6500},
            "Pasaman Parat": {"lat": 0.2500, "lon": 99.7500},
            "Solok": {"lat": -0.8000, "lon": 100.6500},
            "Batu Bara": {"lat": 3.1667, "lon": 99.5333},
            "Siamtar": {"lat": 2.9580, "lon": 99.0590},
            "Pamekasan": {"lat": -7.1500, "lon": 113.4667},
            "Tabanan": {"lat": -8.5500, "lon": 115.1333},
        }
        
        # SEMUA RUTE MOTOR PRIBADI (298 RUTE LENGKAP SESUAI DATA ANDA)
        routes_motor_all = [
            ("Langkat", "Medan", 16), ("Gunungkidul", "Yogyakarta", 13), ("Bandung", "Jakarta", 11),
            ("Medan", "Serdang Bedagai", 10), ("Boyolali", "Semarang", 8), ("Lubuk Pakam", "Medan", 8),
            ("Brebes", "Jakarta", 7), ("Bandar Lampung", "Tanggamus", 6), ("Jakarta", "Sumedang", 6),
            ("Banyuwangi", "Denpasar", 6), ("Cilacap", "Jakarta", 6), ("Medan", "Siantar", 6),
            ("Bekasi", "Tasikmalaya", 5), ("Bandar Lampung", "Lampung Selatan", 5), ("Bekasi", "Majalengka", 5),
            ("Semarang", "Wonogiri", 5), ("Wonosari", "Yogyakarta", 5), ("Bekasi", "Cirebon", 5),
            ("Payakumbuh", "Solok, Padang, Bukittinggi", 5), ("Bandar Lampung", "Bogor", 5),
            ("Deli Serdang", "Medan", 4), ("Indramayu", "Jakarta", 4), ("Madiun", "Surabaya", 4),
            ("Bukittinggi", "Padang", 4), ("Cikarang", "Indramayu", 4), ("Palembang", "Prabumulih", 4),
            ("Jakarta", "Semarang", 4), ("Karo", "Medan", 4), ("Jombang", "Surabaya", 4),
            ("Bandung", "Bekasi", 4), ("Jakarta", "Purbalingga", 4), ("Bandar Lampung", "Pesawaran", 3),
            ("Gresik", "Surabaya", 3), ("Jakarta Barat", "Lampung Selatan", 3), ("Pasuruan", "Sidoarjo", 3),
            ("Pasuruan", "Surabaya", 3), ("Bekasi", "Garut", 3), ("Bogor", "Tasikmalaya", 3),
            ("Bandar Lampung", "Lampung Tengah", 3), ("Indramayu", "Karawang", 3), ("Cimahi", "Tangerang", 3),
            ("Jakarta", "Tegal", 3), ("Tangerang", "Way Kanan", 3), ("Medan", "Pangkalan Brandan", 3),
            ("Lamongan", "Surabaya", 3), ("Pringsewu", "Tangerang", 3), ("Klaten", "Semarang", 3),
            ("Jakarta", "Majalengka", 3), ("Karawang", "Pekalongan", 3), ("Bogor", "Purwokerto", 3),
            ("Bandar Lampung", "Metro", 3), ("Malang", "Pasuruan", 3), ("Bandung", "Purwokerto", 3),
            ("Medan", "Tebing Tinggi", 3), ("Depok", "Pemalang", 3), ("Bantul", "Gunungkidul", 3),
            ("Denpasar", "Lumajang", 3), ("Cirebon", "Karawang", 3), ("Bandar Lampung", "Depok", 3),
            ("Medan", "Stabat", 3), ("Lampung Barat", "Way Kanan", 2), ("Batang", "Boyolali", 2),
            ("Probolinggo", "Surabaya", 2), ("Bandar Lampung", "Way Kanan", 2), ("Bandar Lampung", "Lampung Barat", 2),
            ("Bandar Lampung", "Lampung Timur", 2), ("Bandar Lampung", "Lampung Utara", 2), ("Kediri", "Surabaya", 2),
            ("Bandar Lampung", "Pesisir Barat", 2), ("Jakarta Timur", "Metro", 2), ("Betung", "Jakarta Utara", 2),
            ("Lima Puluh Kota", "Solok, Padang, Bukittinggi", 2), ("Pacitan", "Yogyakarta", 2),
            ("Medan", "Tanjung Pura", 2), ("Tegal", "Wonogiri", 2), ("Depok", "Kebumen", 2),
            ("Jombang", "Sidoarjo", 2), ("Jakarta", "Kuningan", 2), ("Asahan", "Medan", 2),
            ("Indramayu", "Tangerang", 2), ("Jakarta", "Slawi", 2), ("Bekasi", "Lampung Selatan", 2),
            ("Jakarta", "Pasar Minggu", 2), ("Denpasar", "Surabaya", 2), ("Mojokerto", "Surabaya", 2),
            ("Lampung Selatan", "Tangerang", 2), ("Banjar", "Karawang", 2), ("Surabaya", "Tuban", 2),
            ("Jakarta Timur", "Lampung Tengah", 2), ("Medan", "Rantauprapat", 2), ("Madura", "Mojokerto", 2),
            ("Kuningan", "Tangerang", 2), ("Jakarta", "Pemalang", 2), ("Depok", "Tasikmalaya", 2),
            ("Jakarta", "Tasikmalaya", 2), ("Kendal", "Semarang", 2), ("Semarang", "Semarang", 2),
            ("Cilacap", "Tangerang", 2), ("Cirebon", "Karwang", 2), ("Indramayu", "Purwakarta", 2),
            ("Jakarta", "Yogyakarta", 2), ("Ciamis", "Jakarta", 2), ("Bogor", "Pemalang", 2),
            ("Palembang", "Way Kanan", 2), ("Sampang", "Surabaya", 2), ("Salatiga", "Yogyakarta", 2),
            ("Banjarnegara", "Jakarta", 2), ("Bandar Lampung", "Tangerang", 2), ("Cikampek", "Cirebon", 2),
            ("Semarang", "Sragen", 2), ("Bekasi", "Tegal", 2), ("Aceh Tamiang", "Medan", 2),
            ("Bogor", "Indramayu", 2), ("Binjai", "Medan", 2), ("Bogor", "Cirebon", 2),
            ("Bekasi", "Indramayu", 2),
            # Rute frekuensi 1 (semua dimasukkan)
            ("Lampung Utara", "Way Kanan", 1), ("Lampung Tengah", "Tanggamus", 1), ("Magelang", "Mungkid", 1),
            ("Bandar Lampung", "Oku Timur", 1), ("Indramayu", "Jambi", 1), ("Jakarta Timur", "Pematang Siantar", 1),
            ("Jakarta Utara", "Lampung", 1), ("Sidoarjo", "Surabaya", 1), ("Prabumulih", "Way Kanan", 1),
            ("Cikarang", "Majalengka", 1), ("Solo", "Tegal", 1), ("Kartasura", "Semarang", 1),
            ("Sumatera Selatan", "Way Kanan", 1), ("Bogor", "Wonogiri", 1), ("Jakarta Barat", "Kuningan", 1),
            ("Cikarang", "Tegal", 1), ("Sidoarjo", "Tuban", 1), ("Kaban Jahe", "Medan", 1),
            ("Jakarta", "Lamongan", 1), ("Kebumen", "Yogyakarta", 1), ("Cirebon", "Depok", 1),
            ("Bali", "Ngawi", 1), ("Lampung Timur", "Way Kanan", 1), ("Tangerang", "Tegal", 1),
            ("Kebumen", "Tangerang", 1), ("Karawang", "Subang", 1), ("Cikarang", "Kuningan", 1),
            ("Cikarang", "Subang", 1), ("Bekasi", "Brebes", 1), ("Medan", "Tarutung", 1),
            ("Jakarta", "Kebumen", 1), ("Depok", "Majalengka", 1), ("Mojokerto", "Pandaan", 1),
            ("Bali", "Kediri", 1), ("Bondowoso", "Pasuruan", 1), ("Kediri", "Pandaan", 1),
            ("Ngawi", "Yogyakarta", 1), ("Nganjuk", "Surabaya", 1), ("Bojonegoro", "Surabaya", 1),
            ("Ponorogo", "Ponorogo", 1), ("Ponorogo", "Surabaya", 1), ("Sragen", "Sragen", 1),
            ("Gresik", "Sragen", 1), ("Lampung Tengah", "Way Kanan", 1), ("Klaten", "Salatiga", 1),
            ("Batusangkar", "Solok", 1), ("Jombang", "Mojokerto", 1), ("Kampar", "Medan", 1),
            ("Medan", "Rantau Parapat", 1), ("Muara Dua", "Way Kanan", 1), ("Nganjuk", "Sidoarjo", 1),
            ("Medan", "Tapanuli Utara", 1), ("Purwakarta", "Tasikmalaya", 1), ("Palembang", "Tanjung Raja", 1),
            ("Gelumbang", "Palembang", 1), ("Bogor", "Way Kanan", 1), ("Bogor", "Cilacap", 1),
            ("Palembang", "Tugumulyo", 1), ("Jalur", "Karangendah", 1), ("Kayuagung", "Palembang", 1),
            ("Banyuasin", "Belitang", 1), ("Bangka", "Lahat", 1), ("Indralaya", "Palembang", 1),
            ("Lampung Barat", "Palembang", 1), ("Lampung", "Palembang", 1), ("Bogor", "Majalengka", 1),
            ("Medan", "Sei Rampah", 1), ("Brebes", "Cikarang", 1), ("Kendal", "Wonogiri", 1),
            ("Cikarang", "Cirebon", 1), ("Jombang", "Madura", 1), ("Boyolali", "Jakarta", 1),
            ("Lampung Selatan", "Tanggamus", 1), ("Krian", "Surabaya", 1), ("Karanganyar", "Pemalang", 1),
            ("Besitang", "Medan", 1), ("Pekalongan", "Sukoharjo", 1), ("Bandar Lampung", "Pringsewu", 1),
            ("Kediri", "Situbondo", 1), ("Surabaya", "Yogyakarta", 1), ("Deli Serdang", "Humbang Hasundutan", 1),
            ("Cirebon", "Wonogiri", 1), ("Binjai", "Deli Serdang", 1), ("Kediri", "Sidoarjo", 1),
            ("Cikarang", "Karanganyar", 1), ("Boyolali", "Salatiga", 1), ("Surabaya", "Trawas", 1),
            ("Brebes", "Karawang", 1), ("Serang", "Way Kanan", 1), ("Semarang", "Tangerang", 1),
            ("Lima Puluh Kota", "Sijunjung", 1), ("Indrapura", "Medan", 1), ("Bandung", "Tangerang", 1),
            ("Bandung", "Yogyakarta", 1), ("Gunungkidul", "Sleman", 1), ("Denpasar", "Jepara", 1),
            ("Solok", "Tanah Datar", 1), ("Denpasar", "Situbondo", 1), ("Galang Lubuk Pakam", "Medan", 1),
            ("Denpasar", "Probolinggo", 1), ("Jakarta", "Wonogiri", 1), ("Jakarta", "Purwakarta", 1),
            ("Padang", "Solok", 1), ("Riau", "Solok, Padang, Bukittinggi", 1), ("Bandar Lampung", "Jakarta Barat", 1),
            ("Karanganyar", "Semarang", 1), ("Sragen", "Tegal", 1), ("Bandung", "Subang", 1),
            ("Bondowoso", "Denpasar", 1), ("Denpasar", "Pasuruan", 1), ("Bandar Lampung", "Mesuji", 1),
            ("Pringsewu", "Tangerang Selatan", 1), ("Garut", "Jakarta", 1), ("Kudus", "Wonogiri", 1),
            ("Jakarta Selatan", "Lampung Tengah", 1), ("Madiun", "Ngawi", 1), ("Pekalongan", "Sragen", 1),
            ("Padang Panjang", "Sicincin", 1), ("Purwokerto", "Wonogiri", 1), ("Kisaran", "Medan", 1),
            ("Bogor", "Jakarta", 1), ("Cimahi", "Jakarta", 1), ("Boyolali", "Gunungkidul", 1),
            ("Bandung", "Banjar", 1), ("Boyolali", "Depok", 1), ("Kendal", "Yogyakarta", 1),
            ("Pekanbaru", "Solok", 1), ("Mesan", "Serdang Bedagai", 1), ("Bandung", "Kuningan", 1),
            ("Bandung", "Tasikmalaya", 1), ("Klaten", "Tegal", 1), ("Cimahi", "Depok", 1),
            ("Boyolali", "Jepara", 1), ("Lampung Timur", "Tangerang Selatan", 1), ("Karawang", "Sragen", 1),
            ("Jakarta Barat", "Lampung", 1), ("Ngawi", "Surabaya", 1), ("Lima Puluh Kota", "Medan", 1),
            ("Pemalang", "Solo", 1), ("Klaten", "Pekalongan", 1), ("Asahan", "Deli Serdang", 1),
            ("Bukittinggi", "Solok", 1), ("Boyolali", "Kendal", 1), ("Pasaman Parat", "Solok", 1),
            ("Alahan Panjang", "Solok", 1), ("Payakumbuh", "Solok", 1), ("Martapura", "Palembang", 1),
            ("Alahan Panjang", "Payakumbuh", 1), ("Batu Bara", "Medan", 1), ("Magelang", "Pandaan", 1),
            ("Belitang", "Palembang", 1), ("Kayuagung", "Prabumulih", 1), ("Bangka", "Tangerang", 1),
            ("Palembang", "Tanjung Lubuk", 1), ("Muaraenim", "Palembang", 1), ("Muarakuang", "Palembang", 1),
            ("Medan", "Siamtar", 1), ("Gresik", "Pamekasan", 1), ("Bekasi", "Wonogiri", 1),
            ("Pasuruan", "Tuban", 1), ("Surabaya", "Surabaya", 1), ("Pasuruan", "Situbondo", 1),
            ("Rembang", "Surabaya", 1), ("Malang", "Probolinggo", 1), ("Denpasar", "Madiun", 1),
            ("Semarang", "Tabanan", 1), ("Wonogiri", "Yogyakarta", 1), ("Bandung", "Depok", 1),
            ("Bekasi", "Cilacap", 1), ("Kebumen", "Ngawi", 1), ("Ciamis", "Karawang", 1),
            ("Pemalang", "Wonogiri", 1), ("Malang", "Surabaya", 1), ("Lumajang", "Pasuruan", 1),
            ("Mojokerto", "Pasuruan", 1), ("Pasuruan", "Pasuruan", 1), ("Pasuruan", "Purwokerto", 1),
            ("Batang", "Solo", 1), ("Banyumas", "Pasuruan", 1), ("Gresik", "Pasuruan", 1),
            ("Banyuwangi", "Pasuruan", 1), ("Tabanan", "Tabanan", 1)
        ]
        
        max_count_motor = max([r[2] for r in routes_motor_all]) if routes_motor_all else 1
        col_map, col_legend = st.columns([3, 1])
        with col_map:
            m_motor = folium.Map(location=[-2, 118], zoom_start=5)
            
            # Marker kota
            for city, info in city_coords_motor.items():
                folium.CircleMarker(
                    location=[info["lat"], info["lon"]],
                    radius=3,
                    color='#0E4A5A',
                    fill=True,
                    fill_color='#0E4A5A',
                    fill_opacity=0.5,
                    popup=city,
                    weight=1
                ).add_to(m_motor)
            
            # Garis rute (SEMUA 298 RUTE)
            for from_city, to_city, count in routes_motor_all:
                if from_city in city_coords_motor and to_city in city_coords_motor:
                    from_coord = [city_coords_motor[from_city]["lat"], city_coords_motor[from_city]["lon"]]
                    to_coord = [city_coords_motor[to_city]["lat"], city_coords_motor[to_city]["lon"]]
                    weight = 0.5 + (count / max_count_motor) * 3
                    color = "#0E4A5A" if count < 11 else "#F4B400" 
                    
                    folium.PolyLine(
                        locations=[from_coord, to_coord],
                        color=color,
                        weight=weight,
                        opacity=0.4,
                        tooltip=f"{from_city} → {to_city}: {count}"
                    ).add_to(m_motor)
            
            folium_static(m_motor, width=950, height=450)
            st.markdown('</div>', unsafe_allow_html=True)
        with col_legend:
             st.markdown("""
            <div style="background: white; border-radius: 10px; padding: 12px; border: 1px solid #ddd; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                <b style="color: #0E4A5A;"> KETERANGAN</b>
                <hr style="margin: 8px 0;">
                <div style="margin-bottom: 12px;">
                    <span style="color: #F4B400; font-weight: bold;">🟡 TOP 3 RUTE TERBANYAK</span><br>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True) 
        # 6. TABEL KELUHAN (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Top Keluhan Responden - Moda Motor Pribadi</h4>', unsafe_allow_html=True)
        
        keluhan_motor = pd.DataFrame({
            'Keluhan': [
                'Jalan Rusak (Jalan berlubang/bergelombang, lampu jalan minim di banyak jalan arteri)',
                'Kemacetan (Terjadi kemacetan di beberapa titik jalan arteri)',
                'Antrean SPBU (Terjadi antrean panjang di beberapa SPBU)'
            ],
            'Persentase (%)': [68, 15, 5]
        })
        
        styled_keluhan_motor = (
            keluhan_motor
            .style
            .background_gradient(
                subset=['Persentase (%)'],
                cmap='YlOrBr'
            )
            .format({'Persentase (%)': '{:.0f}%'})
        )
        st.dataframe(styled_keluhan_motor, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        # ==================== KHUSUS MODA MOBIL PRIBADI ====================
    elif selected == "Mobil Pribadi":
        
        # 1. KPI 4 KOTAK
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">IKM MOBIL PRIBADI</div>
                <div class="kpi-value">{IKM_DATA['Mobil Pribadi']['value']:.2f}</div>
                <div class="kpi-category">{IKM_DATA['Mobil Pribadi']['category']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">KATEGORI</div>
                <div class="kpi-value">{IKM_DATA['Mobil Pribadi']['category']}</div>
                <div class="kpi-category">Indeks: {IKM_DATA['Mobil Pribadi']['value']:.2f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBAIK</div>
                <div class="kpi-value">Umum</div>
                <div class="kpi-category">79.93</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ASPEK TERBURUK</div>
                <div class="kpi-value">Manajemen Transportasi</div>
                <div class="kpi-category">78.14</div>
            </div>
            """, unsafe_allow_html=True)
        
        # 2. BAR CHART NILAI ASPEK
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Analisis Kepuasan per Aspek - Moda Mobil Pribadi</h4>', unsafe_allow_html=True)
        
        aspek_mobil = {"Umum": 79.93, "Manajemen Transportasi": 78.14}
        fig_aspect = go.Figure(data=[go.Bar(
            x=list(aspek_mobil.keys()),
            y=list(aspek_mobil.values()),
            marker_color=['#0E4A5A', '#F4B400'],
            text=[f"{v:.2f}" for v in aspek_mobil.values()],
            textposition='outside'
        )])
        fig_aspect.update_layout(
            height=300,
            yaxis_title="Indeks Kepuasan",
            yaxis_range=[75, 85],
            paper_bgcolor='rgba(255, 255, 255, 0.2)',
            plot_bgcolor='rgba(255, 255, 255, 0.2)',
            margin=dict(l=10, r=10, t=10, b=10)
        )
        st.plotly_chart(fig_aspect, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 3. TABEL INDIKATOR (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Instrumen dan Indikator Kepuasan - Moda Mobil Pribadi</h4>', unsafe_allow_html=True)
        
        indicator_data_mobil = [
            {"No": 1, "Aspek": "Umum", "Indikator": "Ketersediaan SPBU, SPKLU, fasilitas penambahan air dan angin", "Skor": 82.68},
            {"No": 2, "Aspek": "Umum", "Indikator": "Ketersediaan dan kebersihan rest area", "Skor": 78.32},
            {"No": 3, "Aspek": "Umum", "Indikator": "Ketersediaan rambu, marka, petunjuk arah, APILL", "Skor": 80.57},
            {"No": 4, "Aspek": "Umum", "Indikator": "Kemudahan integrasi antar moda transportasi", "Skor": 78.13},
            {"No": 5, "Aspek": "Manajemen Transportasi", "Indikator": "Pengaturan lalu lintas contra flow, one way", "Skor": 78.49},
            {"No": 6, "Aspek": "Manajemen Transportasi", "Indikator": "Optimalisasi gerbang/pintu tol", "Skor": 80.34},
            {"No": 7, "Aspek": "Manajemen Transportasi", "Indikator": "Sosialisasi keselamatan", "Skor": 76.92},
            {"No": 8, "Aspek": "Manajemen Transportasi", "Indikator": "Kemudahan informasi rekayasa lalu lintas", "Skor": 76.05},
            {"No": 9, "Aspek": "Manajemen Transportasi", "Indikator": "Ketersediaan fasilitas Posko Lebaran", "Skor": 79.73},
            {"No": 10, "Aspek": "Manajemen Transportasi", "Indikator": "Respon petugas terhadap pengaduan", "Skor": 77.32},
        ]
        
        df_indicator_mobil = pd.DataFrame(indicator_data_mobil)
        
        styled_indicator_mobil = (
            df_indicator_mobil
            .style
            .background_gradient(
                subset=['Skor'],
                cmap='YlOrBr'
            )
            .format({'Skor': '{:.2f}'})
        )
        st.dataframe(styled_indicator_mobil, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # 4. PROVINSI ASAL & TUJUAN - BAR CHART (MOBIL PRIBADI)
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Provinsi Asal Perjalanan</h4>', unsafe_allow_html=True)
            
            # DATA PROVINSI ASAL (HASIL PERHITUNGAN)
            provinsi_asal_mobil_data = {
                "Jawa Timur": 163,
                "DKI Jakarta": 48,
                "Jawa Barat": 53,
                "Banten": 53,
                "Jawa Tengah": 44,
                "Sumatera Utara": 25,
                "Sumatera Barat": 10,
                "Lampung": 12,
                "DI Yogyakarta": 9,
                "Riau": 5,
                "Bali": 3,
                "Jambi": 5,
                "Kalimantan Tengah": 3,
                "Sulawesi Utara": 2,
                "Kalimantan Timur": 2,
                "Nusa Tenggara Barat": 2,
                "Aceh": 2,
                "Kalimantan Selatan": 1,
                "Sulawesi Selatan": 1,
                "Bengkulu":1

            }
            
            # Hitung total dan persentase
            total_asal = sum(provinsi_asal_mobil_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_asal = sorted(provinsi_asal_mobil_data.items(), key=lambda x: x[1], reverse=True)
            labels_asal = [item[0] for item in sorted_asal]
            values_asal = [item[1] for item in sorted_asal]
            percentages_asal = [(v / total_asal) * 100 for v in values_asal]
            
            # Buat bar chart horizontal dengan warna BIRU
            fig_asal = go.Figure(data=[go.Bar(
                x=percentages_asal,
                y=labels_asal,
                orientation='h',
                marker_color='#0E4A5A',
                text=[f"{p:.1f}%" for p in percentages_asal],
                textposition='outside',
                textfont=dict(size=10)
            )])
            fig_asal.update_layout(
                height=550,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=10)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_asal) + 5]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=130, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_asal, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Provinsi Tujuan Perjalanan</h4>', unsafe_allow_html=True)
            
            # DATA PROVINSI TUJUAN (HASIL PERHITUNGAN)
            provinsi_tujuan_mobil_data = {
                "Jawa Timur": 215,
                "Jawa Tengah": 132,
                "DI Yogyakarta": 55,
                "Jawa Barat": 57,
                "Sumatera Utara": 13,
                "Sumatera Barat": 16,
                "Lampung": 19,
                "DKI Jakarta": 29,
                "Banten": 6,
                "Bali": 6,
                "Aceh": 2,
                "Riau": 6,
                "Kalimantan Timur": 1,
                "Nusa Tenggara Barat": 1
            }
            
            # Hitung total dan persentase
            total_tujuan = sum(provinsi_tujuan_mobil_data.values())
            
            # Urutkan dari tertinggi ke terendah
            sorted_tujuan = sorted(provinsi_tujuan_mobil_data.items(), key=lambda x: x[1], reverse=True)
            labels_tujuan = [item[0] for item in sorted_tujuan]
            values_tujuan = [item[1] for item in sorted_tujuan]
            percentages_tujuan = [(v / total_tujuan) * 100 for v in values_tujuan]
            
            # Buat bar chart horizontal dengan warna KUNING
            fig_tujuan = go.Figure(data=[go.Bar(
                x=percentages_tujuan,
                y=labels_tujuan,
                orientation='h',
                marker_color='#F4B400',
                text=[f"{p:.1f}%" for p in percentages_tujuan],
                textposition='outside',
                textfont=dict(size=10)
            )])
            fig_tujuan.update_layout(
                height=550,
                xaxis_title="Persentase (%)",
                yaxis=dict(showgrid=False, showline=False, tickfont=dict(size=10)),
                xaxis=dict(showgrid=False, showline=True, range=[0, max(percentages_tujuan) + 5]),
                paper_bgcolor='rgba(255, 255, 255, 0.2)',
                plot_bgcolor='rgba(255, 255, 255, 0.2)',
                margin=dict(l=130, r=30, t=20, b=20)
            )
            st.plotly_chart(fig_tujuan, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        # 5. PETA PERGERAKAN MOBIL PRIBADI
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Peta Pergerakan - Moda Mobil Pribadi</h4>', unsafe_allow_html=True)
        
        # KOORDINAT KOTA/KABUPATEN LENGKAP
        city_coords_mobil = {
            "Jakarta": {"lat": -6.2088, "lon": 106.8456},
            "Bandung": {"lat": -6.9175, "lon": 107.6191},
            "Yogyakarta": {"lat": -7.7956, "lon": 110.3695},
            "Bekasi": {"lat": -6.2340, "lon": 106.9930},
            "Gunungkidul": {"lat": -7.9680, "lon": 110.6000},
            "Surabaya": {"lat": -7.2575, "lon": 112.7521},
            "Malang": {"lat": -7.9839, "lon": 112.6214},
            "Lamongan": {"lat": -7.1111, "lon": 112.4200},
            "Kediri": {"lat": -7.8160, "lon": 112.0110},
            "Garut": {"lat": -7.2150, "lon": 107.9020},
            "Sidoarjo": {"lat": -7.4530, "lon": 112.7170},
            "Medan": {"lat": 3.5952, "lon": 98.6722},
            "Lubuk Pakam": {"lat": 3.5550, "lon": 98.8800},
            "Tangerang": {"lat": -6.1780, "lon": 106.6300},
            "Madiun": {"lat": -7.6230, "lon": 111.5260},
            "Ponorogo": {"lat": -7.8680, "lon": 111.4630},
            "Bojonegoro": {"lat": -7.1540, "lon": 111.8760},
            "Kisaran": {"lat": 2.9830, "lon": 99.6170},
            "Siantar": {"lat": 2.9580, "lon": 99.0590},
            "Cirebon": {"lat": -6.7320, "lon": 108.5670},
            "Semarang": {"lat": -7.0051, "lon": 110.4381},
            "Tegal": {"lat": -6.8700, "lon": 109.1400},
            "Lampung": {"lat": -5.3971, "lon": 105.2664},
            "Purbalingga": {"lat": -7.3890, "lon": 109.3640},
            "Wonogiri": {"lat": -7.8170, "lon": 110.9180},
            "Temanggung": {"lat": -7.3160, "lon": 110.0500},
            "Kudus": {"lat": -6.8050, "lon": 110.8400},
            "Klaten": {"lat": -7.7020, "lon": 110.6060},
            "Jember": {"lat": -8.1840, "lon": 113.6680},
            "Bogor": {"lat": -6.5970, "lon": 106.7910},
            "Solo": {"lat": -7.5580, "lon": 110.8330},
            "Magelang": {"lat": -7.4800, "lon": 110.2170},
            "Jombang": {"lat": -7.5460, "lon": 112.2330},
            "Ngawi": {"lat": -7.4040, "lon": 111.4460},
            "Tulungagung": {"lat": -8.0650, "lon": 111.9100},
            "Gresik": {"lat": -7.1560, "lon": 112.6560},
            "Pasuruan": {"lat": -7.6450, "lon": 112.9070},
            "Padang": {"lat": -0.9471, "lon": 100.4172},
            "Bukittinggi": {"lat": -0.3056, "lon": 100.3692},
            "Depok": {"lat": -6.4025, "lon": 106.7942},
            "Pekalongan": {"lat": -6.8880, "lon": 109.6720},
            "Karawang": {"lat": -6.3220, "lon": 107.3070},
            "Denpasar": {"lat": -8.6705, "lon": 115.2126},
            "Banyuwangi": {"lat": -8.2180, "lon": 114.3760},
            "Probolinggo": {"lat": -7.7540, "lon": 113.2150},
            "Situbondo": {"lat": -7.6830, "lon": 114.0500},
            "Tuban": {"lat": -6.8940, "lon": 112.0640},
            "Magetan": {"lat": -7.6550, "lon": 111.3330},
            "Pamekasan": {"lat": -7.1550, "lon": 113.4740},
            "Blitar": {"lat": -8.0990, "lon": 112.1650},
            "Lumajang": {"lat": -8.1330, "lon": 113.2210},
            "Batu": {"lat": -7.8720, "lon": 112.5300},
            "Sragen": {"lat": -7.4320, "lon": 111.0190},
            "Kulon Progo": {"lat": -7.7500, "lon": 110.1500},
            "Boyolali": {"lat": -7.5270, "lon": 110.5910},
            "Kota Medan": {"lat": 3.5952, "lon": 98.6722},
            "Padang Panjang": {"lat": -0.4667, "lon": 100.4000},
            "Payakumbuh": {"lat": -0.2167, "lon": 100.6333},
            "Solok": {"lat": -0.8000, "lon": 100.6500},
            "Riau": {"lat": 0.2933, "lon": 101.7068},
            "Indramayu": {"lat": -6.3260, "lon": 108.3200},
            "Sumedang": {"lat": -6.8586, "lon": 107.9164},
            "Sukabumi": {"lat": -6.9180, "lon": 106.9270},
            "Pati": {"lat": -6.7500, "lon": 111.0333},
            "Cilacap": {"lat": -7.7220, "lon": 109.0000},
            "Brebes": {"lat": -6.8700, "lon": 109.0400},
            "Wonosobo": {"lat": -7.3667, "lon": 109.9000},
            "Blora": {"lat": -6.9680, "lon": 111.4180},
            "Purworejo": {"lat": -7.7210, "lon": 110.0170},
            "Bantul": {"lat": -7.8833, "lon": 110.3333},
            "Bumiayu": {"lat": -7.2500, "lon": 109.0833},
            "Banyumas": {"lat": -7.5142, "lon": 109.2944},
            "Cilegon": {"lat": -6.0167, "lon": 106.0167},
            "Serang": {"lat": -6.1200, "lon": 106.1500},
            "Pemalang": {"lat": -6.8880, "lon": 109.3840},
            "Nganjuk": {"lat": -7.6030, "lon": 111.8980},
            "Jepara": {"lat": -6.6000, "lon": 110.6667},
            "Karanganyar": {"lat": -7.6000, "lon": 111.0000},
            "Salatiga": {"lat": -7.3300, "lon": 110.5000},
            "Sukoharjo": {"lat": -7.6833, "lon": 110.8333},
            "Kendal": {"lat": -6.9200, "lon": 110.2020},
            "Temanggung": {"lat": -7.3160, "lon": 110.0500},
            "Banjarnegara": {"lat": -7.4000, "lon": 109.6830},
            "Pekanbaru": {"lat": 0.5071, "lon": 101.4478},
            "Jambi": {"lat": -1.6101, "lon": 103.6131},
            "Palembang": {"lat": -2.9761, "lon": 104.7754},
            "Manado": {"lat": 1.4748, "lon": 124.8421},
            "Kotamobagu": {"lat": 0.7319, "lon": 124.3047},
            "Maros": {"lat": -5.0000, "lon": 119.5000},
            "Palangka Raya": {"lat": -2.2265, "lon": 113.9425},
            "Barito Selatan": {"lat": -2.0000, "lon": 114.5000},
            "Balikpapan": {"lat": -1.2691, "lon": 116.8942},
            "Samarinda": {"lat": -0.5022, "lon": 117.1536},
            "Bengkulu Selatan": {"lat": -4.3500, "lon": 103.0000},
            "Sampit": {"lat": -2.5330, "lon": 112.9500},
            "Rokan Hulu": {"lat": 0.9000, "lon": 100.5000},
            "Muara Tebo": {"lat": -1.5000, "lon": 102.5000},
            "Oku Timur": {"lat": -3.8000, "lon": 104.8000},
            "Pagar Alam": {"lat": -4.0167, "lon": 103.2500},
            "Tapanuli utara": {"lat": 2.0000, "lon": 99.0000},
            "Tapanuli selatan": {"lat": 1.5000, "lon": 99.0000},
            "Mandailing Natal": {"lat": 0.8000, "lon": 99.5000},
            "Aceh": {"lat": 4.6951, "lon": 96.7494},
            "Sumenep": {"lat": -7.0000, "lon": 113.8667},
            "Pali": {"lat": -3.0000, "lon": 104.0000},
            "Metro": {"lat": -5.1131, "lon": 105.3067},
            "Banten": {"lat": -6.1200, "lon": 106.1500},
            "Ciamis": {"lat": -7.3270, "lon": 108.2140},
            "Bireun": {"lat": 5.0833, "lon": 96.7000},
            "Tigaraksa": {"lat": -6.2667, "lon": 106.4667},
            "Rungkut": {"lat": -7.3167, "lon": 112.7667},
            "Dharmasraya": {"lat": -1.1000, "lon": 101.5000},
            "Demak": {"lat": -6.9000, "lon": 110.6333},
            "Mataram": {"lat": -8.5833, "lon": 116.1167},
            "Lombok": {"lat": -8.5690, "lon": 116.3238},
            "Pesawaran": {"lat": -5.4298, "lon": 105.1794},
            "Way Kanan": {"lat": -4.6100, "lon": 104.5000},
            "Bangkalan": {"lat": -7.0450, "lon": 112.7350},
            "Cianjur": {"lat": -6.8200, "lon": 107.1400},
            "Purwakarta": {"lat": -6.5470, "lon": 107.4380},
            "Subang": {"lat": -6.5710, "lon": 107.7580},
            "Cimahi": {"lat": -6.8720, "lon": 107.5360},
            "Sorowako": {"lat": -2.5333, "lon": 121.3667},
            "Kuningan": {"lat": -6.9790, "lon": 108.4830},
            "Kalijati": {"lat": -6.5333, "lon": 107.6667},
            "Pesisir Selatan": {"lat": -1.5000, "lon": 100.5000},
            "Kab Solok": {"lat": -0.8000, "lon": 100.6500},
            "Teluk kuantan": {"lat": -0.5000, "lon": 101.5000},
            "Banjar baru": {"lat": -3.4167, "lon": 114.8333},
            "Kota Kutoarjo": {"lat": -7.7170, "lon": 109.9170},
            "Ciawi": {"lat": -6.6500, "lon": 106.8500},
            "Ngantang": {"lat": -7.7000, "lon": 112.3500},
            "Pengasih": {"lat": -7.8333, "lon": 110.1667},
            "Sentul": {"lat": -6.6000, "lon": 106.8667},
            "Weleri": {"lat": -6.9667, "lon": 110.0833},
            "Kertosono": {"lat": -7.5500, "lon": 112.0833},
            "Sleman": {"lat": -7.6833, "lon": 110.3333},
            "Sarangan": {"lat": -7.6667, "lon": 111.4000},
            "Surakarta": {"lat": -7.5580, "lon": 110.8330},
            "Gempol": {"lat": -7.6167, "lon": 112.7000},
            "Bangil": {"lat": -7.6000, "lon": 112.8000},
            "Temboro": {"lat": -7.5500, "lon": 111.5667},
            "Paliyan": {"lat": -8.0000, "lon": 110.5000},
            "Jembrana": {"lat": -8.3333, "lon": 114.6333},
            "Mungkid": {"lat": -7.5667, "lon": 110.2167},
        }
        
        # SEMUA RUTE MOBIL PRIBADI (LENGKAP SESUAI DATA ANDA - 200+ RUTE)
        routes_mobil_all = [
            ("Malang", "Surabaya", 13), ("Lampung", "Lampung", 11), ("Kediri", "Surabaya", 9),
            ("Jakarta", "Yogyakarta", 9), ("Bandung", "Jakarta", 9), ("Bukittinggi", "Padang", 6),
            ("Sidoarjo", "Surabaya", 6), ("Lamongan", "Surabaya", 5), ("Galang Pakam", "Kota Medan", 5),
            ("GARUT", "Jakarta", 5), ("Jombang", "Sidoarjo", 5), ("Jombang", "Surabaya", 5),
            ("Madiun", "Surabaya", 5), ("Tangerang", "Yogyakarta", 5), ("Mojokerto", "Surabaya", 4),
            ("Jakarta", "bogor", 4), ("Gresik", "Surabaya", 4), ("Surabaya", "Tulungagung", 4),
            ("Bekasi", "Surabaya", 4), ("Gunungkidul", "Jakarta", 4), ("Bogor", "Jakarta", 4),
            ("Bekasi", "Gunungkidul", 4), ("Tangerang", "Tegal", 4), ("Bandung", "Gunungkidul", 4),
            ("Jakarta", "Surabaya", 3), ("Purbalingga", "Tangerang", 3), ("Tangerang", "Wonogiri", 3),
            ("Kudus", "Tangerang", 3), ("Ponorogo", "Surabaya", 3), ("Jakarta", "Malang", 3),
            ("Kisaran", "Medan", 3), ("Bekasi", "Kediri", 3), ("Medan", "Siantar", 3),
            ("Jakarta", "Lampung", 3), ("Ngawi", "Surabaya", 3), ("Garut", "Jakarta", 3),
            ("Nganjuk", "Sidoarjo", 3), ("Bukittinggi", "Solok", 3), ("Jember", "Tuban", 3),
            ("KLATEN", "Tangerang", 3), ("Semarang", "Surabaya", 3), ("Solo", "Surabaya", 3),
            ("Boyolali", "Temanggung", 3), ("Bandung", "Tangerang", 3), ("Cirebon", "Depok", 2),
            ("Boyolali", "Semarang", 2), ("Magetan", "Surabaya", 2), ("Bekasi", "Subang", 2),
            ("Semarang", "Tangerang", 2), ("Garut", "Tangerang", 2), ("Depok", "Semarang", 2),
            ("Kota Medan", "Lubuk Pakam", 2), ("Jakarta", "Ponorogo", 2), ("Bogor", "Pekalongan", 2),
            ("CIREBON", "Jakarta", 2), ("Jakarta", "Magelang", 2), ("Jember", "Surabaya", 2),
            ("Bogor", "Gunungkidul", 2), ("Bojonegoro", "Surabaya", 2), ("Madiun", "Sidoarjo", 2),
            ("Gunungkidul", "Tangerang", 2), ("Tangerang", "Temanggung", 2), ("Bogor", "Ngawi", 2),
            ("Bekasi", "Kulon Progo", 2), ("Pasuruan", "probolinggo", 2), ("Jakarta", "TEGAL", 2),
            ("Batu", "Surabaya", 2), ("Tangerang", "Wonosobo", 2), ("Semarang", "Sragen", 2),
            ("Kota cane", "Medan", 2), ("Jember", "Malang", 2), ("magetan", "situbondo", 2),
            ("Lampung", "Tangerang", 2), ("Jombang", "Mojokerto", 2), ("Bekasi", "Klaten", 2),
            ("Medan", "Panyabungan", 2), ("Bandung", "Bekasi", 2), ("Pamekasan", "Surabaya", 2),
            ("Boyolali", "Jakarta", 2), ("Surabaya", "Tangerang", 2), ("Denpasar", "Surabaya", 2),
            ("Banyuwangi", "Surabaya", 2), ("Jakarta", "PEMALANG", 2), ("Gresik", "Tuban", 2),
            ("Bogor", "Tegal", 2), ("Kota Medan", "Kota Tebing Tinggi", 2), ("Kulon Progo", "Solo", 2),
            ("Banyuwangi", "Jakarta", 2), ("Kediri", "Tangerang", 2), ("Klaten", "Semarang", 2),
            ("Bekasi", "Yogyakarta", 2), ("Padang", "Solok", 2), ("Banyuwangi", "Denpasar", 2),
            ("Surabaya", "Yogyakarta", 2), ("Lamongan", "Sidoarjo", 1), ("Depok", "Medan", 1),
            ("Bengkulu Selatan", "Surabaya", 1), ("Bekasi", "Muara tebo", 1), ("Sampit", "Tapanuli selatan", 1),
            ("Tangerang", "Tuban", 1), ("Solo", "Tangerang", 1), ("Manado", "Maros", 1),
            ("Bandung", "Subang", 1), ("Barito Selatan", "Palangka Raya", 1), ("Sidoarjo", "Sidoarjo", 1),
            ("Kotamobagu", "Manado", 1), ("Tangerang", "Trenggalek", 1), ("Kudus", "Malang", 1),
            ("Jambi", "Jember", 1), ("Banyuwangi", "Sumenep", 1), ("Malang", "Sidoarjo", 1),
            ("Bojonegoro", "Lumajang", 1), ("Bekasi", "Solo", 1), ("Cilegon", "Sumedang", 1),
            ("Bekasi", "Purworejo", 1), ("Berebes", "Depok", 1), ("Bumi ayu", "Depok", 1),
            ("Jakarta", "Pemalang", 1), ("Magelang", "Mungkid", 1), ("Jambi", "Semarang", 1),
            ("Bangko", "Semarang", 1), ("Magelang", "Yogyakarta", 1), ("Pekanbaru", "Solo", 1),
            ("Jakarta", "Muara Tebo", 1), ("Jakarta", "Purwokerto", 1), ("Jakarta", "Palembang", 1),
            ("Lampung", "Pagar Alam", 1), ("Kab. Sukabumi", "Padang", 1), ("Malang", "Tangerang", 1),
            ("Blora", "Surabaya", 1), ("Bekasi", "Jember", 1), ("Balikpapan", "Kabupaten Tanah Grogot", 1),
            ("Cilegon", "Nganjuk", 1), ("Cirebon", "Jakarta", 1), ("Bekasi", "Tegal", 1),
            ("Jakarta", "Pati", 1), ("Depok", "Wonogiri", 1), ("Padang", "Tugumulyo", 1),
            ("Pandaan", "Surabaya", 1), ("Probolinggo", "nganjuk", 1),
            ("Lamongan", "Solo", 1), ("Cikarang", "Oku Timur", 1), ("Lamongan", "Malang", 1),
            ("Lumajang", "Surabaya", 1), ("Gresik", "Kediri", 1), ("Cipondoh", "Gunungkidul", 1),
            ("Binjai", "Medan", 1), ("Cilacap", "Tangerang", 1), ("Semarang", "Wonogiri", 1),
            ("Denpasar", "Ngawi", 1), ("Gempol", "Surabaya", 1), ("Malang", "Yogyakarta", 1),
            ("Tangerang", "Tasikmalaya", 1), ("Bogor", "Lampung", 1), ("Indramayu", "Jakarta", 1),
            ("Bekasi", "Rokan Hulu", 1), ("Banyuwangi", "Palembang", 1), ("Jakarta", "Tapanuli utara", 1),
            ("Payakumbuh", "Serang", 1), ("Magelang", "Tangerang", 1), ("Jakarta", "Pali", 1),
            ("Bogor", "Metro", 1), ("Banten", "Metro", 1), ("Bogor", "Semarang", 1),
            ("Situbondo", "Surabaya", 1), ("Majalengka", "Tangerang", 1), ("Lumajang", "Solo", 1),
            ("Situbondo", "Yogyakarta", 1), ("Bogor", "Cirebon", 1), ("Banten", "Magelang", 1),
            ("Bogor", "Malang", 1), ("Jakarta", "Nganjuk", 1), ("Jakarta", "Pasuruan", 1),
            ("Blora", "Tangerang", 1), ("Boyolali", "Depok", 1), ("Kota Medan", "Kota Siantar", 1),
            ("Pasuruan", "Tuban", 1), ("Malang", "Pasuruan", 1), ("Bangil", "Surabaya", 1),
            ("Bondowoso", "Surabaya", 1), ("Jombang", "Pasuruan", 1), ("Jakarta", "Lumajang", 1),
            ("Bondowoso", "Jombang", 1), ("Lumajang", "Madiun", 1), ("Gunungkidul", "Sidoarjo", 1),
            ("Kota Medan", "Kota Pekanbaru", 1), ("Baleharjo, Wonosari", "Jakarta", 1), ("Aceh", "Kota Medan", 1),
            ("Kab. Belilas", "Kota Medan", 1), ("Aceh", "Sergei", 1), ("Gunungkidul", "Pasuruan", 1),
            ("Gunungkidul", "Padang", 1), ("Duri", "Medan", 1), ("Bogor", "Surabaya", 1),
            ("Aceh", "Medan", 1), ("Medan", "Sibolga", 1), ("Medan", "Tapanuli Selatan", 1),
            ("Gunungkidul", "Palembang", 1), ("Banten", "Lampung", 1), ("Kab Serang", "Tasikmalaya", 1),
            ("Pasuruan", "Situbondo", 1), ("Gresik", "Situbondo", 1), ("Kediri", "Madiun", 1),
            ("Kota Medan", "Lubuk pakam", 1), ("Pasuruan", "Surabaya", 1), ("Banten", "Bumiayu", 1),
            ("Bantul", "Cimahi", 1), ("Magelang", "Surabaya", 1), ("Kota Medan", "Paya Itik Pakam", 1),
            ("Lubuk pakam", "Medan", 1), ("Medan", "Sergei", 1), ("Gunungkidul", "Kota Kediri", 1),
            ("Wonosobo", "Yogyakarta", 1), ("Gunungkidul", "Semarang", 1), ("Bekasi", "Kuningan", 1),
            ("Kulon Progo", "Situbondo", 1), ("Jakarta", "Kalijati", 1), ("Mojokerto", "Sidoarjo", 1),
            ("Mataram", "Sidoarjo", 1), ("Tangerang", "Tangerang", 1), ("Tangerang", "Temanggung dan Magelang", 1),
            ("Bireun", "Medan", 1), ("Ciamis", "Tangerang", 1), ("Gunungkidul", "Medan", 1),
            ("Medan", "Tebing tinggi", 1), ("Cilacap", "Gunungkidul", 1), ("Kulon Progo", "Semarang", 1),
            ("Blitar", "Surabaya", 1), ("Probolinggo", "Surabaya", 1), ("Pasuruan", "Probolinggo", 1),
            ("Bukittinggi", "Surabaya", 1), ("Banyuwangi", "Pasuruan", 1), ("Bantul", "Bekasi", 1),
            ("Pati", "Sidoarjo", 1), ("Jember", "Pasuruan", 1), ("Solo", "pasuruan", 1),
            ("Pasuruan", "bangil", 1), ("Jember", "boyolali", 1), ("Bogor", "Probolinggo", 1),
            ("Jakarta", "Tangerang", 1), ("Cilegon", "Yogyakarta", 1), ("Kulon Progo", "Magetan", 1),
            ("Purwokerto", "Yogyakarta", 1), ("Semarang", "Yogyakarta", 1), ("Banjarnegara", "Kulon Progo", 1),
            ("Klaten", "Pekalongan", 1), ("Bogor", "Kuningan", 1), ("Ponorogo", "Tangerang", 1),
            ("Madiun", "Purworejo", 1), ("Cirebon", "Surabaya", 1), ("Salatiga", "Sragen", 1),
            ("Semarang", "Sukoharjo", 1), ("Jakarta", "Sukabumi", 1), ("Jakarta", "MAGELANG", 1),
            ("Blitar", "Tangerang", 1), ("Madiun", "Serang", 1), ("Depok", "Surabaya", 1),
            ("Bekasi", "Solok", 1), ("Magelang", "Semarang", 1), ("Yogyakarta", "majalengka", 1),
            ("Kulon Progo", "bumiayu", 1), ("Denpasar", "Malang", 1), ("Jember", "Jembrana", 1),
            ("Denpasar", "Magelang", 1), ("bantul", "purwokerto", 1), ("Rungkut", "Surabaya", 1),
            ("Jakarta", "magelang", 1), ("Padang", "Payakumbuh", 1), ("Surabaya", "solo", 1),
            ("Bandung", "Surabaya", 1), ("Malang", "Wonosobo", 1), ("Boyolali", "Kudus", 1),
            ("Malang", "Ngantang", 1), ("gresik", "tuban", 1), ("Karanganyar", "Semarang", 1),
            ("Padang", "Sragen", 1), ("Lampung", "Malang", 1), ("Banjarnegara", "Lampung", 1),
            ("Bandung", "Kulon Progo", 1), ("Bandung", "Depok", 1), ("Jakarta", "Semarang", 1),
            ("Surabaya", "kabupaten tulung agung", 1), ("Ciawi", "Jakarta", 1), ("Karanganyar", "Kudus", 1),
            ("Magelang", "Pati", 1), ("Bukittinggi", "Pesisir Selatan", 1), ("Jakarta", "Sentul", 1),
            ("Weleri", "Yogyakarta", 1), ("Karawang", "Klaten", 1), ("Jakarta", "cirebon", 1),
            ("Lumajang", "Sidoarjo", 1), ("Jepara", "Solo", 1), ("Padang", "teluk kuantan", 1),
            ("Klaten", "Lampung", 1), ("Kab Solok", "Padang", 1), ("Kulon Progo", "lamongan", 1),
            ("Klaten", "Pemalang", 1), ("Kediri", "Lamongan", 1), ("Kertosono", "Surabaya", 1),
            ("Sleman", "Surabaya", 1), ("Pati", "Wonosobo", 1), ("Jombang", "Malang", 1),
            ("Jepara", "Wonogiri", 1), ("Jakarta", "Tegal", 1), ("Jakarta", "pengasih", 1),
            ("Jepara", "Yogyakarta", 1), ("Kudus", "Solo", 1), ("Malang", "gresik", 1),
            ("Kota Blitar", "Surabaya", 1), ("Boyolali", "Pekalongan", 1), ("Bekasi", "Denpasar", 1),
            ("Klaten", "Kudus", 1), ("Blitar", "Kulon Progo", 1), ("BOGOR", "Jakarta", 1),
            ("Batusangkar", "Padang", 1), ("Banjar baru", "Madiun", 1), ("Bogor", "Kota Kutoarjo", 1),
            ("Madura", "Tasikmalaya", 1), ("Balikpapan", "Samarinda", 1), ("Lampung", "Pesawaran", 1),
            ("Lampung", "Way Kanan", 1), ("Bukittinggi", "Pekanbaru", 1), ("Gresik", "Madiun", 1),
            ("Gunungkidul", "Situbondo", 1), ("Semarang", "Solo", 1), ("Nganjuk", "Surabaya", 1),
            ("Banyuwangi", "Yogyakarta", 1), ("Semarang", "boyolali", 1), ("Jakarta", "Jombang", 1),
            ("Bangkalan", "Madiun", 1), ("Sidoarjo", "Temboro", 1), ("Bandung", "Jember", 1),
            ("Brebes", "Solo", 1), ("Banyumas", "Serang", 1), ("Malang", "Pamekasan", 1),
            ("Kab Serang", "Yogyakarta", 1), ("Banyumas", "Tigaraksa", 1), ("Jakarta", "Solo", 1),
            ("Brebes", "Tangerang", 1), ("Jakarta", "Lamongan", 1), ("Jakarta", "Pagaralam", 1),
            ("Kota Kediri", "Malang", 1), ("Mandailing Natal", "Medan", 1), ("Depok", "Madura", 1),
            ("Klaten", "Yogyakarta", 1), ("Kendal", "Semarang", 1), ("Yogyakarta", "kota Sampit", 1),
            ("Kediri", "Malang", 1), ("palembang", "sarangan", 1), ("Magetan", "Malang", 1),
            ("Bandung", "Yogyakarta", 1), ("Dharmasraya", "Payakumbuh", 1), ("Mataram", "Yogyakarta", 1),
            ("Pekalongan", "Sragen", 1), ("Bogor", "PEKALONGAN", 1), ("Salatiga", "Sukoharjo", 1),
            ("Bogor", "NGAWI", 1), ("Demak", "Klaten", 1), ("Boyolali", "Jepara", 1),
            ("Pekanbaru", "Pekanbaru", 1), ("Boyolali", "Salatiga", 1), ("Batang", "sragen", 1),
            ("Karanganyar", "Ungaran", 1), ("Bandung", "Paliyan", 1), ("Jambi", "Padang", 1),
            ("Sragen", "Surabaya", 1), ("Padang", "Pesisir selatan", 1), ("Bekasi", "Cirebon", 1),
            ("Lumajang", "Yogyakarta", 1), ("Sidoarjo", "Yogyakarta", 1), ("Gresik", "Jombang", 1),
            ("Madura", "Ponorogo", 1), ("Banyuwangi", "Cianjur", 1), ("Pekalongan", "Surabaya", 1),
            ("Brebes/Tegal", "Surabaya", 1), ("Malang", "Surakarta", 1), ("Surabaya", "Tuban", 1),
            ("Madiun", "Malang", 1), ("Denpasar", "Karawang", 1), ("Jember", "Solo", 1),
            ("Lombok", "Ngawi", 1), ("Bekasi", "Tangerang", 1), ("Klaten", "Temanggung", 1),
            ("Bukittinggi", "Riau", 1), ("Lampung", "Pekanbaru", 1)
        ]
        
        max_count_mobil = max([r[2] for r in routes_mobil_all]) if routes_mobil_all else 1
        col_map, col_legend = st.columns([3, 1])
        with col_map:
            m_mobil = folium.Map(location=[-2, 118], zoom_start=5)
            
            # Marker kota
            for city, info in city_coords_mobil.items():
                folium.CircleMarker(
                    location=[info["lat"], info["lon"]],
                    radius=3,
                    color='#0E4A5A',
                    fill=True,
                    fill_color='#0E4A5A',
                    fill_opacity=0.5,
                    popup=city,
                    weight=1
                ).add_to(m_mobil)
            
            # Garis rute (SEMUA RUTE)
            for from_city, to_city, count in routes_mobil_all:
                if from_city in city_coords_mobil and to_city in city_coords_mobil:
                    from_coord = [city_coords_mobil[from_city]["lat"], city_coords_mobil[from_city]["lon"]]
                    to_coord = [city_coords_mobil[to_city]["lat"], city_coords_mobil[to_city]["lon"]]
                    weight = 0.5 + (count / max_count_mobil) * 3
                    color = "#0E4A5A" if count < 9 else "#F4B400" 
                    
                    folium.PolyLine(
                        locations=[from_coord, to_coord],
                        color=color,
                        weight=weight,
                        opacity=0.4,
                        tooltip=f"{from_city} → {to_city}: {count}"
                    ).add_to(m_mobil)
            
            folium_static(m_mobil, width=950, height=450)
            st.markdown('</div>', unsafe_allow_html=True)
        with col_legend:
             st.markdown("""
            <div style="background: white; border-radius: 10px; padding: 12px; border: 1px solid #ddd; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                <b style="color: #0E4A5A;"> KETERANGAN</b>
                <hr style="margin: 8px 0;">
                <div style="margin-bottom: 12px;">
                    <span style="color: #F4B400; font-weight: bold;">🟡 TOP 3 RUTE TERBANYAK</span><br>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)       
        # 6. TABEL KELUHAN (WARNA KUNING)
        st.markdown('<div class="white-card"><h4 style="color: #0E4A5A;">Top Keluhan Responden - Moda Mobil Pribadi</h4>', unsafe_allow_html=True)
        
        keluhan_mobil = pd.DataFrame({
            'Keluhan': [
                'Kemacetan (Terjadi kemacetan di beberapa titik jalan tol dan arteri)',
                'Jalan Rusak (Jalan berlubang/bergelombang, lampu jalan minim di banyak ruas tol dan arteri)',
                'Rest Area (Toilet kotor/bau, kurang air, tempat parkir penuh, antrean SPBU, harga makanan mahal)'
            ],
            'Persentase (%)': [42, 29, 19]
        })
        
        styled_keluhan_mobil = (
            keluhan_mobil
            .style
            .background_gradient(
                subset=['Persentase (%)'],
                cmap='YlOrBr'
            )
            .format({'Persentase (%)': '{:.0f}%'})
        )
        st.dataframe(styled_keluhan_mobil, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ==================== MAIN ====================

def main():
    # HILANGKAN PADDING STREAMLIT
    st.markdown("""
    <style>
        .block-container {
            padding-top: 0rem;
            padding-left: 0rem;
            padding-right: 0rem;
        }
        header {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)
    
    # BANNER - PAKAI st.image TAPI DENGAN PADDING YANG SUDAH DIHILANGKAN
    st.image("assets/mudik-lebaran.png", use_container_width=True)
    
    col1, col2, col3, col4, col5 = st.columns([2, 1.5, 1.5, 1.5, 2])
    
    with col2:
        btn1 = st.button("UMUM", use_container_width=True)
    with col3:
        btn2 = st.button("PROFIL RESPONDEN", use_container_width=True)
    with col4:
        btn3 = st.button("PER MODA", use_container_width=True)
    
    if 'tab' not in st.session_state:
        st.session_state.tab = 1
    
    if btn1:
        st.session_state.tab = 1
    if btn2:
        st.session_state.tab = 2
    if btn3:
        st.session_state.tab = 3
    
    if st.session_state.tab == 1:
        tab_umum()
    elif st.session_state.tab == 2:
        tab_profil()
    else:
        tab_permoda()
if __name__ == "__main__":
    main()