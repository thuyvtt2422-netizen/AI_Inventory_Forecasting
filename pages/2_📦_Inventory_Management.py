
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.markdown("""
<style>
/* INVENTORY KPI CARDS */
.inventory-kpi {
    padding: 22px 24px;
    border-radius: 14px;
    min-height: 115px;
    border: 1px solid;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.08);
}

.inventory-blue {
    background: #DCEBFA;
    border-color: #8DB9E8;
}

.inventory-green {
    background: #DDF2E7;
    border-color: #8BC9A8;
}

.inventory-orange {
    background: #FCEBD5;
    border-color: #E9B875;
}

.inventory-purple {
    background: #EDE5F7;
    border-color: #B99AD9;
}

.inventory-pink {
    background: #F9E2E8;
    border-color: #E5A3B5;
}

.inventory-kpi-label {
    color: #40536B;
    font-size: 14px;
    font-weight: 600;
    margin-bottom: 14px;
}

.inventory-kpi-value {
    color: #173F65;
    font-size: 32px;
    font-weight: 750;
}

/* ===== TONG THE GIAO DIEN ===== */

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
    color: #FFFFFF;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #174A7E;
    color: #FFFFFF;
    border: none;
}

/* Bang du lieu */
[data-testid="stDataFrame"] {
    border: 1px solid #DCE3EC;
    border-radius: 10px;
}

/* Khu vuc tai file */
[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border: 1px dashed #93B8DE;
    border-radius: 12px;
    padding: 12px;
}

/* Duong phan cach */
hr {
    border-color: #D5DFEA;
}

/* Thong bao */
[data-testid="stAlert"] {
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

from utils.data_processing import load_data

st.title("📦 Quản lý hàng tồn kho")
st.write(
    "Theo dõi lượng hàng tồn kho và hỗ trợ quyết định bổ sung hàng."
)

st.divider()

st.header("⬆️ Tải dữ liệu")

uploaded_file = st.file_uploader(
    "Chọn file supply_chain_dataset1.csv",
    type=["csv"]
)

if uploaded_file is not None:
    try:
        # Doc du lieu CSV
        df = pd.read_csv(uploaded_file)

        # Kiem tra cac cot bat buoc
        required_columns = [
            "Date",
            "SKU_ID",
            "Warehouse_ID",
            "Units_Sold",
            "Inventory_Level",
            "Supplier_Lead_Time_Days",
            "Reorder_Point",
            "Order_Quantity",
            "Unit_Cost"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:
            st.error(
                f"File dữ liệu thiếu các cột bắt buộc: {missing_columns}"
            )
            st.stop()

        # Chuan hoa ngay thang
        df["Date"] = pd.to_datetime(
            df["Date"],
            errors="coerce"
        )

        invalid_dates = df["Date"].isna().sum()

        if invalid_dates > 0:
            st.warning(
                f"Đã loại bỏ {invalid_dates} dòng có ngày không hợp lệ."
            )
            df = df.dropna(subset=["Date"]).copy()

        if df.empty:
            st.error("Không còn dữ liệu hợp lệ để phân tích.")
            st.stop()

        if df["Date"].nunique() < 8:
            st.error(
                "Dữ liệu cần có ít nhất 8 ngày để phân tích."
            )
            st.stop()

        st.success("Đọc dữ liệu thành công!")

        # Chuan hoa du lieu
        numeric_columns = [
            "Units_Sold",
            "Inventory_Level",
            "Supplier_Lead_Time_Days",
            "Reorder_Point",
            "Order_Quantity",
            "Unit_Cost"
        ]

        for col in numeric_columns:
            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

        # Kiem tra gia tri am
        if (df[numeric_columns].dropna() < 0).any().any():
            st.error(
                "Dữ liệu có giá trị âm. Vui lòng kiểm tra lại file CSV."
            )
            st.stop()

        # Loai bo du lieu thieu
        df = df.dropna(
            subset=required_columns
        ).copy()

        # Kiem tra du lieu trung lap
        duplicate_rows = df.duplicated(
            subset=["Date", "SKU_ID", "Warehouse_ID"]
        ).sum()

        if duplicate_rows > 0:
            st.warning(
                f"Đã phát hiện {duplicate_rows} dòng dữ liệu trùng lặp."
            )
            df = df.drop_duplicates(
                subset=["Date", "SKU_ID", "Warehouse_ID"],
                keep="last"
            ).copy()

        if df.empty:
            st.warning("Không có dữ liệu hợp lệ để phân tích.")
        else:
            # Lay ban ghi moi nhat cua moi SKU tai moi kho
            latest_data = (
                df.sort_values("Date")
                .groupby(
                    ["SKU_ID", "Warehouse_ID"],
                    as_index=False
                )
                .tail(1)
                .copy()
            )

            # 2. Tong quan ton kho
            st.header("2. Tổng quan hàng tồn kho")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown(f"""
                    <div class="inventory-kpi inventory-blue">
                        <div class="inventory-kpi-label">Tổng số SKU</div>
                        <div class="inventory-kpi-value">
                            {latest_data["SKU_ID"].nunique():,}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                    <div class="inventory-kpi inventory-green">
                        <div class="inventory-kpi-label">Tổng tồn kho</div>
                        <div class="inventory-kpi-value">
                            {latest_data["Inventory_Level"].sum():,.0f}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown(f"""
                    <div class="inventory-kpi inventory-orange">
                        <div class="inventory-kpi-label">Số kho</div>
                        <div class="inventory-kpi-value">
                            {latest_data["Warehouse_ID"].nunique():,}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            # 3. Tinh toan bo sung hang
            st.header("3. Phân tích và đề xuất bổ sung hàng")

            avg_demand = (
                df.groupby(["SKU_ID", "Warehouse_ID"])["Units_Sold"]
                .mean()
                .rename("Average_Daily_Demand")
                .reset_index()
            )

            inventory = latest_data.merge(
                avg_demand,
                on=["SKU_ID", "Warehouse_ID"],
                how="left"
            )

            # Tinh nhu cau hang nam
            annual_demand = (
                df.groupby(["SKU_ID", "Warehouse_ID"])
                .agg(
                    Total_Demand=("Units_Sold", "sum"),
                    Start_Date=("Date", "min"),
                    End_Date=("Date", "max")
                )
                .reset_index()
            )

            annual_demand["Period_Days"] = (
                annual_demand["End_Date"]
                - annual_demand["Start_Date"]
            ).dt.days + 1

            annual_demand["Annual_Demand"] = (
                annual_demand["Total_Demand"]
                / annual_demand["Period_Days"]
                * 365
            )

            inventory = inventory.merge(
                annual_demand,
                on=["SKU_ID", "Warehouse_ID"],
                how="left"
            )

            # Lay gia von trung binh cua tung SKU
            unit_cost = (
                df.groupby("SKU_ID")["Unit_Cost"]
                .mean()
                .reset_index(name="Average_Unit_Cost")
            )

            inventory = inventory.merge(
                unit_cost,
                on="SKU_ID",
                how="left"
            )

            # Gia dinh chi phi dat hang va chi phi luu kho
            ORDERING_COST = 100000
            HOLDING_RATE = 0.20

            inventory["Holding_Cost"] = (
                inventory["Average_Unit_Cost"] * HOLDING_RATE
            )

            # Tinh EOQ
            valid_eoq = (
                (inventory["Annual_Demand"] > 0)
                & (inventory["Holding_Cost"] > 0)
            )

            inventory["EOQ"] = 0.0

            inventory.loc[valid_eoq, "EOQ"] = np.sqrt(
                (
                    2
                    * inventory.loc[valid_eoq, "Annual_Demand"]
                    * ORDERING_COST
                )
                / inventory.loc[valid_eoq, "Holding_Cost"]
            )

            # Tinh do lech chuan nhu cau
            demand_std = (
                df.groupby(["SKU_ID", "Warehouse_ID"])["Units_Sold"]
                .std()
                .fillna(0)
                .reset_index(name="Demand_Std")
            )

            inventory = inventory.merge(
                demand_std,
                on=["SKU_ID", "Warehouse_ID"],
                how="left"
            )

            # Tinh ton kho an toan (Safety Stock)
            Z = 1.65

            inventory["Safety_Stock"] = (
                Z
                * inventory["Demand_Std"]
                * np.sqrt(
                    inventory["Supplier_Lead_Time_Days"].clip(lower=0)
                )
            )

            inventory["Safety_Stock"] = np.ceil(
                inventory["Safety_Stock"]
            )

            # Tinh diem dat hang lai (ROP)
            inventory["Calculated_ROP"] = np.ceil(
                inventory["Average_Daily_Demand"]
                * inventory["Supplier_Lead_Time_Days"]
                + inventory["Safety_Stock"]
            )

            # So sanh ton kho voi diem dat hang lai
            inventory["Replenishment_Status"] = np.where(
                inventory["Inventory_Level"]
                <= inventory["Calculated_ROP"],
                "Cần bổ sung hàng",
                "Tồn kho đủ"
            )

            # Kiem tra ket qua de xuat
            st.subheader("Kiểm tra đề xuất bổ sung hàng")

            st.write(
                "Số SKU - kho cần bổ sung:",
                len(inventory[
                    inventory["Replenishment_Status"] == "Cần bổ sung hàng"
                ])
            )

            st.write(
                "Số SKU - kho có tồn kho đủ:",
                len(inventory[
                    inventory["Replenishment_Status"] == "Tồn kho đủ"
                ])
            )

            # Tinh so luong hang de xuat dat
            inventory["Suggested_Order_Quantity"] = np.where(
                inventory["Replenishment_Status"] == "Cần bổ sung hàng",
                np.ceil(
                    np.maximum(
                        inventory["EOQ"],
                        inventory["Calculated_ROP"]
                        - inventory["Inventory_Level"]
                    )
                ),
                0
            )

            # Ngay dat hang de xuat
            inventory["Suggested_Order_Date"] = np.where(
                inventory["Replenishment_Status"] == "Cần bổ sung hàng",
                inventory["Date"],
                pd.NaT
            )

            inventory["Suggested_Order_Date"] = pd.to_datetime(
                inventory["Suggested_Order_Date"]
            )

            # Ngay nhan hang du kien
            inventory["Expected_Receipt_Date"] = (
                inventory["Suggested_Order_Date"]
                + pd.to_timedelta(
                    inventory["Supplier_Lead_Time_Days"],
                    unit="D"
                )
            )

            # Tinh ty le SKU - kho can bo sung
            total_inventory_items = len(inventory)

            items_need_replenishment = (
                inventory["Replenishment_Status"] == "Cần bổ sung hàng"
            ).sum()

            replenishment_rate = (
                items_need_replenishment / total_inventory_items * 100
                if total_inventory_items > 0
                else 0
            )

            col4, col5 = st.columns(2)

            with col4:
                st.markdown(f"""
                    <div class="inventory-kpi inventory-purple">
                        <div class="inventory-kpi-label">SKU - kho cần bổ sung</div>
                        <div class="inventory-kpi-value">{int(items_need_replenishment):,}</div>
                    </div>
                """, unsafe_allow_html=True)

            with col5:
                st.markdown(f"""
                    <div class="inventory-kpi inventory-pink">
                        <div class="inventory-kpi-label">Tổng lượng hàng đề xuất</div>
                        <div class="inventory-kpi-value">
                            {inventory['Suggested_Order_Quantity'].sum():,.0f}
                        </div>
                    </div>
                """, unsafe_allow_html=True)

            col6, col7, col8 = st.columns(3)

            with col6:
                st.markdown(f"""
                    <div class="inventory-kpi inventory-orange">
                        <div class="inventory-kpi-label">Tỷ lệ cần bổ sung</div>
                        <div class="inventory-kpi-value">{replenishment_rate:.2f}%</div>
                    </div>
                """, unsafe_allow_html=True)

            with col7:
                st.markdown(f"""
                    <div class="inventory-kpi inventory-blue">
                        <div class="inventory-kpi-label">Tổng số SKU - kho</div>
                        <div class="inventory-kpi-value">{total_inventory_items:,}</div>
                    </div>
                """, unsafe_allow_html=True)

            with col8:
                st.markdown(f"""
                    <div class="inventory-kpi inventory-green">
                        <div class="inventory-kpi-label">SKU - kho cần bổ sung</div>
                        <div class="inventory-kpi-value">{int(items_need_replenishment):,}</div>
                    </div>
                """, unsafe_allow_html=True)

            # 4. Bieu do ton kho
            st.header("4. Biểu đồ tồn kho")

            fig = px.bar(
                inventory.head(20),
                x="SKU_ID",
                y="Inventory_Level",
                color="Replenishment_Status",
                title="Mức tồn kho theo SKU",
                labels={
                    "SKU_ID": "Mã sản phẩm",
                    "Inventory_Level": "Số lượng tồn kho",
                    "Replenishment_Status": "Trạng thái"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Bieu do trang thai ton kho
            st.subheader("Tỷ lệ trạng thái hàng tồn kho")

            status_data = (
                inventory["Replenishment_Status"]
                .value_counts()
                .reset_index()
            )

            status_data.columns = [
                "Trạng thái",
                "Số lượng"
            ]

            fig_status = px.pie(
                status_data,
                names="Trạng thái",
                values="Số lượng",
                title="Phân bố trạng thái hàng tồn kho",
                hole=0.4
            )

            st.plotly_chart(
                fig_status,
                use_container_width=True
            )

            # 5. Bang de xuat
            st.header("5. Bảng đề xuất bổ sung hàng")

            display_columns = [
                "SKU_ID",
                "Warehouse_ID",
                "Date",
                "Inventory_Level",
                "Average_Daily_Demand",
                "Demand_Std",
                "Supplier_Lead_Time_Days",
                "Safety_Stock",
                "Calculated_ROP",
                "Annual_Demand",
                "Holding_Cost",
                "EOQ",
                "Suggested_Order_Quantity",
                "Suggested_Order_Date",
                "Expected_Receipt_Date",
                "Replenishment_Status"
            ]

            # Chi hien thi cac SKU - kho can bo sung
            replenishment_list = inventory[
                inventory["Replenishment_Status"] == "Cần bổ sung hàng"
            ].copy()

            if not replenishment_list.empty:
                st.dataframe(
                    replenishment_list[display_columns].round(2),
                    use_container_width=True
                )
            else:
                st.success(
                    "Hiện tại không có SKU - kho nào cần bổ sung hàng."
                )

            # Xuat danh sach hang can bo sung
            csv_data = replenishment_list[display_columns].to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="📥 Tải danh sách bổ sung hàng",
                data=csv_data,
                file_name="Danh_sach_bo_sung_hang.csv",
                mime="text/csv"
            )

            # Xuat ket qua phan tich
            csv_result = inventory[display_columns].round(2).to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="📥 Tải kết quả phân tích hàng tồn kho",
                data=csv_result,
                file_name="inventory_analysis.csv",
                mime="text/csv"
            )

    except Exception as e:
        st.error(f"Có lỗi xảy ra: {e}")

else:
    st.info(
        "Vui lòng tải file supply_chain_dataset1.csv để bắt đầu."
    )