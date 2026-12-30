import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from utils.inventory import (
    load_inventory_data,
    save_inventory_data,
    add_inventory_item,
    update_inventory_item,
    delete_inventory_item,
    receive_stock,
    issue_stock,
    load_transaction_data
)


# Cau hinh trang
st.set_page_config(
    page_title="Quản lý kho hàng",
    page_icon="📦",
    layout="wide"
)

# CSS GIAO DIEN TONG THE
st.markdown("""
<style>

/* Nen trang */
.stApp {
    background-color: #F1F5F9;
}

/* Khu vuc noi dung */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

/* Sidebar xanh navy */
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #102A43 0%,
        #173F65 100%
    );
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    color: #F1F5F9 !important;
}

/* Tieu de */
h1, h2, h3 {
    color: #173F65 !important;
    font-weight: 750 !important;
}

/* Noi dung */
.stMarkdown p,
.stText,
label {
    color: #334155;
}

/* Nut bam */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(135deg, #2563EB, #1D4ED8);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #174A7E;
    color: white;
}

/* Bang du lieu */
[data-testid="stDataFrame"] {
    border: 1px solid #DCE3EC;
    border-radius: 10px;
}

/* O nhap lieu */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    border-radius: 8px;
}

/* Thong bao */
[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Duong phan cach */
hr {
    border-color: #D5DFEA;
}

</style>
""", unsafe_allow_html=True)

# Tieu de trang
st.title("📦 QUẢN LÝ KHO HÀNG")

st.write(
    "Quản lý sản phẩm, theo dõi tồn kho và thực hiện "
    "các nghiệp vụ nhập kho, xuất kho."
)

st.divider()


# Doc du lieu ton kho
if "inventory_data" not in st.session_state:
    st.session_state.inventory_data = load_inventory_data()

df = st.session_state.inventory_data

if "issue_success" in st.session_state:
    st.success(st.session_state.issue_success)
    del st.session_state.issue_success

if "receive_success" in st.session_state:
    st.success(st.session_state.receive_success)
    del st.session_state.receive_success

if "add_success" in st.session_state:
    st.success(st.session_state.add_success)
    del st.session_state.add_success

if "edit_success" in st.session_state:
    st.success(st.session_state.edit_success)
    del st.session_state.edit_success

if "delete_success" in st.session_state:
    st.success(st.session_state.delete_success)
    del st.session_state.delete_success
# Tong quan kho hang
st.subheader("📊 Tổng quan kho hàng")

if not df.empty:
    total_sku = df["SKU_ID"].nunique()
    total_stock = df["Inventory_Level"].sum()
    total_warehouse = df["Warehouse_ID"].nunique()
    total_value = (
        df["Inventory_Level"] * df["Unit_Cost"]
    ).sum()
else:
    total_sku = 0
    total_stock = 0
    total_warehouse = 0
    total_value = 0

# Hien thi KPI
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(
        """
        <div style="background-color:#EAF3FF;
                    padding:20px;
                    border-radius:12px;
                    border-left:5px solid #2878D0;
                    min-height:120px;">
            <div style="font-size:15px;color:#45617D;">
                📦 TỔNG SỐ SKU
            </div>
            <div style="font-size:30px;font-weight:bold;color:#174A7E;">
                {:,}
            </div>
            <div style="font-size:12px;color:#64748B;">
                Sản phẩm đang quản lý
            </div>
        </div>
        """.format(total_sku),
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        """
        <div style="background-color:#E8F7F1;
                    padding:20px;
                    border-radius:12px;
                    border-left:5px solid #16A085;
                    min-height:120px;">
            <div style="font-size:15px;color:#45617D;">
                🏷️ TỔNG TỒN KHO
            </div>
            <div style="font-size:30px;font-weight:bold;color:#087F5B;">
                {:,.0f}
            </div>
            <div style="font-size:12px;color:#64748B;">
                Tổng số lượng hàng hóa
            </div>
        </div>
        """.format(total_stock),
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        """
        <div style="background-color:#FFF5E8;
                    padding:20px;
                    border-radius:12px;
                    border-left:5px solid #F39C12;
                    min-height:120px;">
            <div style="font-size:15px;color:#45617D;">
                🏭 SỐ KHO HÀNG
            </div>
            <div style="font-size:30px;font-weight:bold;color:#B96B08;">
                {:,}
            </div>
            <div style="font-size:12px;color:#64748B;">
                Kho đang quản lý
            </div>
        </div>
        """.format(total_warehouse),
        unsafe_allow_html=True
    )

with col4:
    st.markdown(
        """
        <div style="background-color:#F0EDFF;
                    padding:20px;
                    border-radius:12px;
                    border-left:5px solid #8064D9;
                    min-height:120px;">
            <div style="font-size:15px;color:#45617D;">
                💰 GIÁ TRỊ TỒN KHO
            </div>
            <div style="font-size:25px;font-weight:bold;color:#6042B5;">
                {:,.0f}
            </div>
            <div style="font-size:12px;color:#64748B;">
                Giá trị hàng hóa (VNĐ)
            </div>
        </div>
        """.format(total_value),
        unsafe_allow_html=True
    )

st.divider()

# Danh sach san pham trong kho
st.subheader("📋 Danh sách sản phẩm tồn kho")

if not df.empty:

    display_df = df.copy()

    col1, col2 = st.columns(2)

    with col1:
        warehouse_options = ["Tất cả"] + sorted(
            display_df["Warehouse_ID"].astype(str).unique().tolist()
        )

        selected_warehouse = st.selectbox(
            "🏭 Lọc theo kho",
            warehouse_options
        )

    with col2:
        sku_options = ["Tất cả"] + sorted(
            display_df["SKU_ID"].astype(str).unique().tolist()
        )

        selected_sku = st.selectbox(
            "📦 Lọc theo sản phẩm",
            sku_options
        )

    if selected_warehouse != "Tất cả":
        display_df = display_df[
            display_df["Warehouse_ID"].astype(str) == selected_warehouse
        ]

    if selected_sku != "Tất cả":
        display_df = display_df[
            display_df["SKU_ID"].astype(str) == selected_sku
        ]

    display_df["Inventory_Value"] = (
        display_df["Inventory_Level"] * display_df["Unit_Cost"]
    )

    display_df["Stock_Status"] = display_df.apply(
        lambda row: (
            "Cần nhập hàng"
            if row["Inventory_Level"] <= row["Reorder_Point"]
            else "Đủ hàng"
        ),
        axis=1
    )

    st.caption(
        f"Đang hiển thị {len(display_df)} sản phẩm "
        f"trên tổng số {len(df)} sản phẩm."
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=450,
        column_config={
            "Date": st.column_config.DateColumn(
                "Ngày cập nhật",
                format="DD/MM/YYYY"
            ),
            "SKU_ID": "Mã sản phẩm",
            "Warehouse_ID": "Mã kho",
            "Inventory_Level": st.column_config.NumberColumn(
                "Số lượng tồn",
                format="%d"
            ),
            "Unit_Cost": st.column_config.NumberColumn(
                "Đơn giá",
                format="%,.0f VNĐ"
            ),
            "Inventory_Value": st.column_config.NumberColumn(
                "Giá trị tồn kho",
                format="%,.0f VNĐ"
            ),
            "Stock_Status": "Trạng thái tồn kho"
        }
    )

else:
    st.info("Chưa có dữ liệu sản phẩm trong kho.")

st.divider()

st.subheader("📊 Biểu đồ tồn kho theo sản phẩm")

if not df.empty:
    chart_df = (
        df.groupby("SKU_ID", as_index=False)["Inventory_Level"]
        .sum()
        .sort_values("Inventory_Level", ascending=False)
    )

    fig = px.bar(
        chart_df,
        x="SKU_ID",
        y="Inventory_Level",
        title="Số lượng tồn kho theo từng sản phẩm",
        labels={
            "SKU_ID": "Mã sản phẩm",
            "Inventory_Level": "Số lượng tồn"
        },
        text="Inventory_Level"
    )

    fig.update_traces(
        marker_color="#2878D0",
        marker_line_color="#174A7E",
        marker_line_width=1,
        textposition="outside",
        textfont=dict(
            color="#173F65",
            size=12
        )
    )

    fig.update_layout(
        xaxis_title="Mã sản phẩm",
        yaxis_title="Số lượng tồn",
        template="plotly_white",
        title_font=dict(
            color="#173F65",
            size=18
        ),
        font=dict(
            color="#334155",
            size=13
        ),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        xaxis=dict(
            showgrid=False
        ),
        yaxis=dict(
            gridcolor="#E2E8F0"
        ),
        margin=dict(
            t=65,
            b=50,
            l=50,
            r=30
        )
    )

    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Chưa có dữ liệu để hiển thị biểu đồ.")

st.divider()

st.subheader("⚠️ Cảnh báo tồn kho thấp")

if not df.empty:
    warning_df = df[
        df["Inventory_Level"] <= df["Reorder_Point"]
    ].copy()

    if not warning_df.empty:
        st.warning(
            f"Có {len(warning_df)} sản phẩm đang có tồn kho "
            "thấp hơn hoặc bằng điểm đặt hàng lại."
        )

        st.dataframe(
            warning_df[
                [
                    "SKU_ID",
                    "Warehouse_ID",
                    "Inventory_Level",
                    "Reorder_Point"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success(
            "Tất cả sản phẩm hiện có tồn kho trên điểm đặt hàng lại."
        )
else:
    st.info("Chưa có dữ liệu để kiểm tra.")

st.divider()

st.subheader("📜 Lịch sử giao dịch nhập - xuất kho")

transaction_df = load_transaction_data()

if not transaction_df.empty:
    transaction_df = transaction_df.sort_values(
        "Transaction_Date",
        ascending=False
    )

    st.dataframe(
        transaction_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Transaction_Date": "Thời gian giao dịch",
            "SKU_ID": "Mã sản phẩm",
            "Warehouse_ID": "Mã kho",
            "Transaction_Type": "Loại giao dịch",
            "Quantity": st.column_config.NumberColumn(
                "Số lượng",
                format="%d"
            )
        }
    )
else:
    st.info("Chưa có lịch sử giao dịch nhập - xuất kho.")

# Them san pham moi
st.subheader("➕ Thêm sản phẩm mới")

st.caption("Nhập thông tin sản phẩm và thiết lập thông số quản lý tồn kho.")

with st.form("add_inventory_form"):

    col1, col2 = st.columns(2)

    with col1:
        new_sku = st.text_input("Mã sản phẩm (SKU)")

        new_warehouse = st.text_input("Mã kho")

        new_inventory = st.number_input(
            "Số lượng tồn ban đầu",
            min_value=0,
            step=1
        )

    with col2:
        new_cost = st.number_input(
            "Đơn giá (VNĐ)",
            min_value=0.0,
            step=1000.0
        )

        new_lead_time = st.number_input(
            "Thời gian cung ứng (ngày)",
            min_value=1,
            step=1
        )

        new_rop = st.number_input(
            "Điểm đặt hàng lại (ROP)",
            min_value=0,
            step=1
        )

    add_button = st.form_submit_button(
        "➕ Thêm sản phẩm",
        use_container_width=True
    )

    if add_button:

        if not new_sku.strip() or not new_warehouse.strip():
            st.error("Vui lòng nhập mã sản phẩm và mã kho.")

        else:
            success, result = add_inventory_item(
                df,
                new_sku.strip(),
                new_warehouse.strip(),
                new_inventory,
                new_cost,
                new_lead_time,
                new_rop
            )

            if success:
                st.session_state.inventory_data = result
                st.session_state.add_success = "Đã thêm sản phẩm thành công!"
                st.rerun()

            else:
                st.error(result)

# Chinh sua san pham
st.divider()
st.subheader("✏️ Chỉnh sửa sản phẩm")

st.caption("Cập nhật thông tin và thông số tồn kho của sản phẩm đã có.")    

if not df.empty:

    selected_sku = st.selectbox(
        "Chọn mã sản phẩm",
        sorted(df["SKU_ID"].astype(str).unique()),
        key="edit_sku"
    )

    selected_warehouse = st.selectbox(
        "Chọn kho hàng",
        sorted(
            df.loc[
                df["SKU_ID"].astype(str) == selected_sku,
                "Warehouse_ID"
            ].astype(str).unique()
        ),
        key="edit_warehouse"
    )

    selected_item = df[
        (df["SKU_ID"].astype(str) == selected_sku)
        & (df["Warehouse_ID"].astype(str) == selected_warehouse)
    ].sort_values("Date").iloc[-1]

    with st.form("edit_inventory_form"):

        col1, col2 = st.columns(2)

        with col1:
            edit_inventory = st.number_input(
                "Số lượng tồn mới",
                min_value=0,
                value=int(selected_item["Inventory_Level"]),
                step=1,
                format="%d"
            )

            edit_cost = st.number_input(
                "Đơn giá mới (VNĐ)",
                min_value=0.0,
                value=float(selected_item["Unit_Cost"]),
                step=1000.0
            )

        with col2:
            edit_lead_time = st.number_input(
                "Thời gian cung ứng mới (ngày)",
                min_value=1,
                value=int(selected_item["Supplier_Lead_Time_Days"]),
                step=1
            )

            edit_rop = st.number_input(
                "Điểm đặt hàng lại mới",
                min_value=0,
                value=int(selected_item["Reorder_Point"]),
                step=1,
                format="%d"
            )

        edit_button = st.form_submit_button(
            "💾 Lưu thay đổi",
            use_container_width=True
        )

        if edit_button:

            success, result = update_inventory_item(
                df,
                selected_sku,
                selected_warehouse,
                edit_inventory,
                edit_cost,
                edit_lead_time,
                edit_rop
            )

            if success:
                st.session_state.inventory_data = result
                st.session_state.edit_success = "Đã cập nhật sản phẩm thành công!"
                st.rerun()

            else:
                st.error(result)

else:
    st.info("Chưa có sản phẩm để chỉnh sửa.")

# Xoa san pham
st.divider()
st.subheader("🗑️ Xóa sản phẩm khỏi kho")

st.caption("Xóa sản phẩm khỏi danh sách quản lý tồn kho.")

if not df.empty:

    delete_sku = st.selectbox(
        "Chọn sản phẩm cần xóa",
        sorted(df["SKU_ID"].astype(str).unique()),
        key="delete_sku"
    )

    delete_warehouse = st.selectbox(
        "Chọn kho cần xóa sản phẩm",
        sorted(
            df.loc[
                df["SKU_ID"].astype(str) == delete_sku,
                "Warehouse_ID"
            ].astype(str).unique()
        ),
        key="delete_warehouse"
    )

    if st.button("🗑️ Xóa sản phẩm", use_container_width=True):

        success, result = delete_inventory_item(
            df,
            delete_sku,
            delete_warehouse
        )

        if success:
            st.session_state.inventory_data = result
            st.session_state.delete_success = "Đã xóa sản phẩm khỏi kho!"
            st.rerun()

        else:
            st.error(result)

else:
    st.info("Không có sản phẩm để xóa.")

st.divider()

# Nhap hang vao kho
st.subheader("📥 Nhập hàng vào kho")

st.caption("Ghi nhận số lượng hàng hóa được nhập bổ sung vào kho.")

if not df.empty:

    receive_sku = st.selectbox(
        "Chọn sản phẩm nhập kho",
        sorted(df["SKU_ID"].astype(str).unique()),
        key="receive_sku"
    )

    receive_warehouse = st.selectbox(
        "Chọn kho nhập hàng",
        sorted(
            df.loc[
                df["SKU_ID"].astype(str) == receive_sku,
                "Warehouse_ID"
            ].astype(str).unique()
        ),
        key="receive_warehouse"
    )

    receive_quantity = st.number_input(
        "Số lượng hàng nhập",
        min_value=1,
        step=1,
        key="receive_quantity"
    )

    if st.button("📥 Xác nhận nhập kho", use_container_width=True):

        success, result = receive_stock(
            df,
            receive_sku,
            receive_warehouse,
            receive_quantity
        )

        if success:
            st.session_state.inventory_data = result
            st.session_state.receive_success = "Nhập kho thành công!"
            st.rerun()

        else:
            st.error(result)

else:
    st.info("Chưa có sản phẩm để nhập kho.")

st.divider()

# Xuat hang khoi kho
st.subheader("📤 Xuất hàng khỏi kho")

st.caption("Ghi nhận số lượng hàng hóa được xuất khỏi kho và cập nhật tồn kho.")

if not df.empty:

    issue_sku = st.selectbox(
        "Chọn sản phẩm xuất kho",
        sorted(df["SKU_ID"].astype(str).unique()),
        key="issue_sku"
    )

    issue_warehouse = st.selectbox(
        "Chọn kho xuất hàng",
        sorted(
            df.loc[
                df["SKU_ID"].astype(str) == issue_sku,
                "Warehouse_ID"
            ].astype(str).unique()
        ),
        key="issue_warehouse"
    )

    issue_quantity = st.number_input(
        "Số lượng hàng xuất",
        min_value=1,
        step=1,
        key="issue_quantity"
    )

    if st.button("📤 Xác nhận xuất kho", use_container_width=True):

        success, result = issue_stock(
            df,
            issue_sku,
            issue_warehouse,
            issue_quantity
        )

        if success:
            st.session_state.inventory_data = result
            st.session_state.issue_success = "Xuất kho thành công!"
            st.rerun()

        else:
            st.error(result)

else:
    st.info("Chưa có sản phẩm để xuất kho.")

st.divider()