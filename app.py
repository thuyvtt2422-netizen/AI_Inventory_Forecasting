
import streamlit as st
import pandas as pd

from utils.data_processing import load_data, check_data

# Cau hinh trang web
st.set_page_config(
    page_title="AI Inventory Forecasting",
    page_icon="📦",
    layout="wide"
)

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
            st.metric("Tổng số dòng", f"{result['So dong']:,}")

        with col2:
            st.metric("Tổng số cột", result["So cot"])

        with col3:
            st.metric("Số SKU", result["So SKU"])

        st.header("3. Kiểm tra chất lượng dữ liệu")

        col4, col5 = st.columns(2)

        with col4:
            st.metric(
                "Giá trị bị thiếu",
                result["So gia tri thieu"]
            )

        with col5:
            st.metric(
                "Dòng trùng lặp",
                result["So dong trung lap"]
            )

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
