
import streamlit as st
import pandas as pd
import plotly.express as px

from utils.data_processing import load_data
from models.forecast_model import train_model
from utils.evaluation import (
    calculate_inventory_metrics,
    simulate_fixed_policy,
    simulate_ai_policy
)

st.title("📊 Dự báo nhu cầu hàng hóa")
st.write("Sử dụng mô hình hồi quy tuyến tính (Linear Regression) để dự báo nhu cầu hàng tồn kho.")

st.divider()

st.header("1. Tải dữ liệu")

uploaded_file = st.file_uploader(
    "Chọn file supply_chain_dataset1.csv",
    type=["csv"]
)

if uploaded_file is not None:
    try:
        # Doc du lieu CSV
        df = pd.read_csv(uploaded_file)

        # Kiem tra cac cot du lieu can thiet
        required_columns = [
            "Date",
            "SKU_ID",
            "Warehouse_ID",
            "Units_Sold",
            "Inventory_Level",
            "Supplier_Lead_Time_Days",
            "Reorder_Point",
            "Order_Quantity"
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

        # Loai bo ngay khong hop le
        invalid_dates = df["Date"].isna().sum()

        if invalid_dates > 0:
            st.warning(
                f"Đã loại bỏ {invalid_dates} dòng có ngày không hợp lệ."
            )
            df = df.dropna(subset=["Date"]).copy()

        if df.empty:
            st.error("Không còn dữ liệu hợp lệ để phân tích.")
            st.stop()


        df["Date"] = pd.to_datetime(
            df["Date"],
            errors="coerce"
        )

        # Loai bo ngay khong hop le
        invalid_dates = df["Date"].isna().sum()

        if invalid_dates > 0:
            st.warning(
                f"Đã loại bỏ {invalid_dates} dòng có ngày không hợp lệ."
            )
            df = df.dropna(subset=["Date"]).copy()
        if df.empty:
            st.error("Không còn dữ liệu hợp lệ để phân tích.")
            st.stop()

        st.success("Đọc dữ liệu thành công!")

        # Chuan hoa cac cot du lieu dang so
        numeric_columns = [
            "Units_Sold",
            "Inventory_Level",
            "Supplier_Lead_Time_Days",
            "Reorder_Point",
            "Order_Quantity"
        ]

        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # Loai bo cac dong co du lieu so khong hop le
        before_rows = len(df)

        df = df.dropna(
            subset=numeric_columns + ["Date", "SKU_ID", "Warehouse_ID"]
        ).copy()

        # Kiem tra gia tri am
        if (df[numeric_columns] < 0).any().any():
            st.error("Dữ liệu số có giá trị âm. Vui lòng kiểm tra lại file CSV.")
            st.stop()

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

        removed_rows = before_rows - len(df)

        st.write("Số dòng dữ liệu không hợp lệ đã loại bỏ:", removed_rows)

        if df.empty:
            st.error("Không còn dữ liệu hợp lệ để phân tích.")
            st.stop()




        # Kiem tra gia tri am
        if (df[numeric_columns] < 0).any().any():
            st.error("Dữ liệu số có giá trị âm. Vui lòng kiểm tra lại file CSV.")
            st.stop()

        st.write("Dữ liệu ban đầu:")
        st.dataframe(df.head(10), use_container_width=True)

        # Thong ke tong quan du lieu
        st.subheader("Thông tin tổng quan dữ liệu")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Tổng số dòng", f"{len(df):,}")

        with col2:
            st.metric("Số SKU", f"{df['SKU_ID'].nunique():,}")

        with col3:
            st.metric("Số kho", f"{df['Warehouse_ID'].nunique():,}")

        st.write(
            "Khoảng thời gian dữ liệu:",
            f"{df['Date'].min().strftime('%d/%m/%Y')} - "
            f"{df['Date'].max().strftime('%d/%m/%Y')}"
        )

        # Kiem tra so ngay du lieu
        total_days = df["Date"].nunique()

        st.metric("Số ngày dữ liệu", f"{total_days:,}")

        if total_days < 15:
            st.error(
                "Dữ liệu có quá ít ngày để huấn luyện và đánh giá mô hình. "
                "Vui lòng sử dụng dữ liệu từ 15 ngày trở lên."
            )
            st.stop()

        # Kiem tra so ngay du lieu cua tung SKU va kho
        group_days = (
            df.groupby(["SKU_ID", "Warehouse_ID"])["Date"]
            .nunique()
        )

        insufficient_groups = (group_days < 15).sum()
        
        st.write(
            "Số nhóm SKU - kho có dưới 15 ngày dữ liệu:",
            int(insufficient_groups)
        )

        if insufficient_groups > 0:
            st.warning(
                "Một số nhóm SKU - kho có ít hơn 15 ngày dữ liệu. "
                "Các nhóm này có thể không đủ dữ liệu để huấn luyện mô hình."
            )

        # Kiem tra ngay du lieu bi gian doan
        date_gaps = []

        for (sku, warehouse), group in df.groupby(
            ["SKU_ID", "Warehouse_ID"]
        ):
            dates = (
                group["Date"]
                .drop_duplicates()
                .sort_values()
            )

            missing_days = dates.diff().dt.days.gt(1).sum()

            if missing_days > 0:
                date_gaps.append({
                    "SKU_ID": sku,
                    "Warehouse_ID": warehouse,
                    "So khoang ngay bi gian doan": int(missing_days)
                })

        st.subheader("Kiểm tra tính liên tục của dữ liệu")

        if date_gaps:
                gap_df = pd.DataFrame(date_gaps)

                st.warning(
                    f"Phát hiện {len(gap_df)} nhóm SKU - kho có ngày dữ liệu bị gián đoạn."
                )

                st.dataframe(
                    gap_df,
                    use_container_width=True,
                    hide_index=True
                )
        else:
                st.success("Dữ liệu ngày liên tục trong tất cả nhóm SKU - kho.")

        if st.button("Bắt đầu huấn luyện mô hình"):
            with st.spinner("Đang huấn luyện mô hình Linear Regression..."):
                model, mae, results, test_start_date = train_model(df)

            # Mo phong quy tac dat hang co dinh
            fixed_results = simulate_fixed_policy(
                df,
                test_start_date
            )

            # Thu nghiem cac he so Safety Stock
            service_factors = [1.65, 2.05, 2.33]

            ai_sensitivity_results = {}

            for factor in service_factors:
                ai_test_results = simulate_ai_policy(
                    df,
                    results,
                    test_start_date,
                    service_factor=factor
                )

                ai_sensitivity_results[factor] = calculate_inventory_metrics(
                    ai_test_results
                )

            # Giu lai ket qua AI voi he so 2.33
            ai_results = simulate_ai_policy(
                df,
                results,
                test_start_date,
                service_factor=2.33
            )

            # Tinh cac chi so danh gia
            fixed_metrics = calculate_inventory_metrics(
                fixed_results
            )

            ai_metrics = calculate_inventory_metrics(
                ai_results
            )

            # Kiem tra so dong du lieu mo phong
            st.subheader("Kiểm tra dữ liệu mô phỏng")

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Số dòng quy tắc cố định",
                    f"{len(fixed_results):,}"
                )

            with col2:
                st.metric(
                    "Số dòng phương pháp AI",
                    f"{len(ai_results):,}"
                )

            # Kiem tra tinh dong nhat cua du lieu
            fixed_keys = set(
                zip(
                    fixed_results["Date"],
                    fixed_results["SKU_ID"],
                    fixed_results["Warehouse_ID"]
                )
            )

            ai_keys = set(
                zip(
                    ai_results["Date"],
                    ai_results["SKU_ID"],
                    ai_results["Warehouse_ID"]
                )
            )

            st.subheader("Kiểm tra tính đồng nhất dữ liệu")

            st.write(
                "Số nhóm ngày - SKU - kho giống nhau:",
                len(fixed_keys.intersection(ai_keys))
            )

            st.write(
                "Hai phương pháp có cùng dữ liệu:",
                fixed_keys == ai_keys
            )

            st.write(
                "Tổng nhu cầu thực tế của quy tắc cố định:",
                fixed_results["Units_Sold"].sum()
            )

            st.write(
                "Tổng nhu cầu thực tế của phương pháp AI:",
                ai_results["Units_Sold"].sum()
            )

            # Kiem tra tong nhu cau co bang nhau khong
            same_demand = (
                abs(
                    fixed_results["Units_Sold"].sum()
                    - ai_results["Units_Sold"].sum()
                ) < 1e-9
            )

            st.write(
                "Tổng nhu cầu thực tế của hai phương pháp bằng nhau:",
                same_demand
            )

            st.success("Huấn luyện mô hình thành công!")

            st.header("2. Kết quả đánh giá")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("MAE", f"{mae:.2f}")

            with col2:
                st.metric("Số dòng kiểm tra", f"{len(results):,}")

            st.header("3. So sánh nhu cầu thực tế và dự báo")

            chart_data = (
                results.groupby("Date")[
                    ["Units_Sold", "Predicted_Demand"]
                ]
                .mean()
                .reset_index()
                .sort_values("Date")
            )

            # Tinh sai so du bao
            results["Forecast_Error"] = (
                results["Units_Sold"] - results["Predicted_Demand"]
            )

            results["Absolute_Error"] = results["Forecast_Error"].abs()

            fig = px.line(
                chart_data,
                x="Date",
                y=["Units_Sold", "Predicted_Demand"],
                title="Nhu cầu thực tế và nhu cầu dự báo",
                labels={
                    "value": "Số lượng",
                    "Date": "Ngày",
                    "variable": "Loại dữ liệu"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

            # Bieu do sai so du bao theo ngay
            error_data = (
                results.groupby("Date")["Absolute_Error"]
                .mean()
                .reset_index()
            )

            error_chart = px.line(
                error_data,
                x="Date",
                y="Absolute_Error",
                title="Sai số dự báo trung bình theo ngày",
                labels={
                    "Date": "Ngày",
                    "Absolute_Error": "Sai số tuyệt đối trung bình"
                }
            )
            st.plotly_chart(
                error_chart,
                use_container_width=True
            )

            st.header("4. So sánh hiệu quả quản lý tồn kho")

            comparison_data = pd.DataFrame({
                "Phương pháp": [
                    "Quy tắc cố định",
                    "Phương pháp AI"
                ],
                "Tỷ lệ thiếu hàng (%)": [
                    fixed_metrics["Shortage_Rate"],
                    ai_metrics["Shortage_Rate"]
                ],
                "Tồn kho trung bình": [
                    fixed_metrics["Average_Inventory"],
                    ai_metrics["Average_Inventory"]
                ]
            })

            st.dataframe(
                comparison_data.round(2),
                use_container_width=True,
                hide_index=True
            )
            # Nhan xet ket qua so sanh
            st.subheader("Nhận xét kết quả")

            shortage_difference = (
                ai_metrics["Shortage_Rate"]
                - fixed_metrics["Shortage_Rate"]
            )

            inventory_difference = (
                ai_metrics["Average_Inventory"]
                - fixed_metrics["Average_Inventory"]
            )

            if shortage_difference < 0:
                st.write(
                    "Phương pháp AI có tỷ lệ thiếu hàng thấp hơn "
                    "so với quy tắc cố định."
                )
            elif shortage_difference > 0:
                st.write(
                    "Phương pháp AI có tỷ lệ thiếu hàng cao hơn "
                    "so với quy tắc cố định."
                )
            else:
                st.write("Hai phương pháp có tỷ lệ thiếu hàng bằng nhau.")

            if inventory_difference < 0:
                st.write(
                    "Phương pháp AI có lượng tồn kho trung bình thấp hơn "
                    "so với quy tắc cố định."
                )
            elif inventory_difference > 0:
                st.write(
                    "Phương pháp AI có lượng tồn kho trung bình cao hơn "
                    "so với quy tắc cố định."
                )
            else:
                st.write("Hai phương pháp có lượng tồn kho trung bình bằng nhau.")

            # Giai thich cac chi so danh gia
            st.caption(
                """
                **Giải thích các chỉ số:**
                - Tỷ lệ thiếu hàng (%): Tỷ lệ tổng số lượng nhu cầu không được đáp ứng
                  trên tổng nhu cầu thực tế trong giai đoạn mô phỏng.
                - Tồn kho trung bình: Lượng hàng tồn kho trung bình cuối mỗi ngày
                  trong giai đoạn mô phỏng.
                - MAE: Sai số tuyệt đối trung bình giữa nhu cầu thực tế và nhu cầu dự báo.
                """
            )

            st.subheader("Biểu đồ so sánh hiệu quả")

            shortage_chart = px.bar(
                comparison_data,
                x="Phương pháp",
                y="Tỷ lệ thiếu hàng (%)",
                color="Phương pháp",
                title="So sánh tỷ lệ thiếu hàng"
            )

            st.plotly_chart(
                shortage_chart,
                use_container_width=True
            )

            inventory_chart = px.bar(
                comparison_data,
                x="Phương pháp",
                y="Tồn kho trung bình",
                color="Phương pháp",
                title="So sánh tồn kho trung bình"
            )

            st.plotly_chart(
                inventory_chart,
                use_container_width=True
            )

            # Phan tich do nhay Safety Stock
            st.header("5. Phân tích độ nhạy Safety Stock")

            sensitivity_data = []

            for factor, metrics in ai_sensitivity_results.items():
                sensitivity_data.append({
                    "Hệ số Safety Stock": factor,
                    "Tỷ lệ thiếu hàng (%)": metrics["Shortage_Rate"],
                    "Tồn kho trung bình": metrics["Average_Inventory"]
                })

            sensitivity_df = pd.DataFrame(sensitivity_data)

            st.write(
                "So sánh kết quả quản lý tồn kho khi thay đổi hệ số Safety Stock."
            )

            st.dataframe(
                sensitivity_df.round(2),
                use_container_width=True,
                hide_index=True
            )

            st.header("6. Bảng kết quả dự báo")
            st.dataframe(results.tail(100), use_container_width=True)

            # Xuat ket qua du bao
            forecast_csv = results.to_csv(
                index=False
                ).encode("utf-8-sig")

            st.download_button(
                label="📥 Tải kết quả dự báo",
                data=forecast_csv,
                file_name="Ket_qua_du_bao.csv",
                mime="text/csv"
            )

    except Exception as e:
        st.error(f"Có lỗi xảy ra: {e}")

else:
    st.info("Vui lòng tải file supply_chain_dataset1.csv để bắt đầu dự báo.")
