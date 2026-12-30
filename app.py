
import streamlit as st
import pandas as pd

from utils.data_processing import load_data, check_data

# Cau hinh trang web
st.set_page_config(
    page_title="AI Inventory Forecasting",
    page_icon="📦",
    layout="wide"
)


# CSS giao dien
st.markdown("""
<style>

/* ===== TONG THE ===== */
.stApp {
    background: #F1F5F9;
    color: #1E293B;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

/* ===== THANH MENU BEN TRAI ===== */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102A43 0%, #173F65 100%);
    border-right: 1px solid #244D70;
}

[data-testid="stSidebar"] * {
    color: #EAF3FA !important;
}

[data-testid="stSidebar"] a:hover {
    background-color: #245580;
    border-radius: 8px;
}

/* ===== TIEU DE ===== */
h1 {
    color: #123456 !important;
    font-weight: 800 !important;
    letter-spacing: -0.5px;
}

h2 {
    color: #173F65 !important;
    font-weight: 750 !important;
}

h3 {
    color: #24577D !important;
    font-weight: 700 !important;
}

/* ===== NOI DUNG ===== */
p, label {
    color: #475569;
}

/* ===== KPI CARDS ===== */
.kpi-card {
    padding: 22px 24px;
    border-radius: 14px;
    min-height: 118px;
    border: 1px solid transparent;
    box-shadow: 0 4px 12px rgba(15, 40, 70, 0.08);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.kpi-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 18px rgba(15, 40, 70, 0.12);
}

/* KPI xanh duong */
.kpi-blue {
    background: linear-gradient(135deg, #E2EEFF, #C9DEFA);
    border-color: #A9C9F2;
    border-left: 5px solid #2878C8;
}

/* KPI xanh ngoc */
.kpi-green {
    background: linear-gradient(135deg, #DDF6F0, #BDE9DD);
    border-color: #9BDACB;
    border-left: 5px solid #15977D;
}

/* KPI cam */
.kpi-orange {
    background: linear-gradient(135deg, #FFF0D8, #FCE0B3);
    border-color: #F1CD91;
    border-left: 5px solid #D99028;
}

/* KPI tim */
.kpi-purple {
    background: linear-gradient(135deg, #EEE8FF, #DCD0FA);
    border-color: #C8B8F0;
    border-left: 5px solid #8061C5;
}

/* KPI hong */
.kpi-pink {
    background: linear-gradient(135deg, #FCE7EE, #F5CEDB);
    border-color: #EDB8CB;
    border-left: 5px solid #C65D83;
}

/* Ten KPI */
.kpi-label {
    color: #40566F;
    font-size: 14px;
    font-weight: 650;
    margin-bottom: 14px;
}

/* Gia tri KPI */
.kpi-value {
    color: #123456;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -0.5px;
}

/* ===== NUT BAM ===== */
.stButton > button {
    background: linear-gradient(135deg, #1769AA, #2589D5);
    color: white !important;
    border: none;
    border-radius: 9px;
    padding: 9px 18px;
    font-weight: 650;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: #12558E;
    color: white !important;
    box-shadow: 0 4px 10px rgba(23, 105, 170, 0.25);
}

/* ===== KHU VUC TAI FILE ===== */
[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 1px dashed #7FAED6;
    border-radius: 13px;
    padding: 16px;
}

/* ===== BANG DU LIEU ===== */
[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border: 1px solid #D8E3EF;
    border-radius: 12px;
    overflow: hidden;
}

/* ===== O NHAP LIEU ===== */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input {
    border-radius: 8px;
    border-color: #CBD8E6;
}

/* ===== THONG BAO ===== */
[data-testid="stAlert"] {
    border-radius: 10px;
}

/* ===== DUONG PHAN CACH ===== */
hr {
    border-color: #D7E2EE;
}

/* ===== THANH TABS ===== */
.stTabs [data-baseweb="tab"] {
    color: #34536F;
    font-weight: 650;
}

.stTabs [aria-selected="true"] {
    color: #1672B8 !important;
}

/* ===== BIEN DO VA KHOANG TRONG ===== */
[data-testid="stVerticalBlock"] {
    gap: 1rem;
}

</style>
""", unsafe_allow_html=True)

# Tieu de
st.title("📦 AI Inventory Forecasting")
st.subheader(
    "Hệ thống dự báo nhu cầu và hỗ trợ bổ sung hàng tồn kho"
)

st.write(
    "Ứng dụng sử dụng Machine Learning để dự báo nhu cầu "
    "và hỗ trợ doanh nghiệp đưa ra quyết định bổ sung hàng tồn kho."
)

st.divider()

# Tai du lieu
st.header("1. Tải dữ liệu")

uploaded_file = st.file_uploader(
    "Chọn file dữ liệu CSV",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        # Doc du lieu
        df = load_data(uploaded_file)

        st.success("Đọc dữ liệu thành công!")

        # Kiem tra du lieu
        result = check_data(df)

        st.header("2. Tổng quan dữ liệu")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(f"""
                <div class="kpi-card kpi-blue">
                    <div class="kpi-label">Tổng số dòng</div>
                    <div class="kpi-value">{result['So dong']:,}</div>
                </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
                <div class="kpi-card kpi-green">
                    <div class="kpi-label">Tổng số cột</div>
                    <div class="kpi-value">{result['So cot']}</div>
                </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
                <div class="kpi-card kpi-orange">
                    <div class="kpi-label">Số SKU</div>
                    <div class="kpi-value">{result['So SKU']}</div>
                </div>
            """, unsafe_allow_html=True)

        st.header("3. Kiểm tra chất lượng dữ liệu")

        col4, col5 = st.columns(2)

        with col4:
            st.markdown(f"""
                <div class="kpi-card kpi-purple">
                    <div class="kpi-label">Giá trị bị thiếu</div>
                    <div class="kpi-value">{result['So gia tri thieu']}</div>
                </div>
            """, unsafe_allow_html=True)

        with col5:
            st.markdown(f"""
                <div class="kpi-card kpi-pink">
                    <div class="kpi-label">Dòng trùng lặp</div>
                    <div class="kpi-value">{result['So dong trung lap']}</div>
                </div>
            """, unsafe_allow_html=True)

        st.header("4. Bảng dữ liệu")

        st.dataframe(
            df.head(100),
            use_container_width=True
        )

        st.header("5. Kiểu dữ liệu các cột")

        st.dataframe(
            pd.DataFrame({
                "Tên cột": df.columns,
                "Kiểu dữ liệu": df.dtypes.astype(str).values
            }),
            use_container_width=True
        )

    except Exception as e:
        st.error(f"Không thể đọc dữ liệu: {e}")

else:
    st.info(
        "Vui lòng tải file supply_chain_dataset1.csv để bắt đầu."
    )
