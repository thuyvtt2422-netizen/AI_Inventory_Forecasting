
import numpy as np
import pandas as pd

from utils.data_processing import prepare_data


def train_model(df):
    # Chuan bi du lieu
    data = prepare_data(df)

    # Tao cac dac trung thoi gian
    data["Month"] = data["Date"].dt.month
    data["Day_of_Week"] = data["Date"].dt.dayofweek
    data["Day_of_Year"] = data["Date"].dt.dayofyear

    # Cac bien dau vao
    features = [
        "SKU_ID",
        "Warehouse_ID",
        "Region",
        "Supplier_ID",
        "Promotion_Flag",
        "Demand_Lag_1",
        "Demand_Lag_7",
        "Demand_MA_7",
        "Month",
        "Day_of_Week",
        "Day_of_Year"
    ]

    features = [
        col for col in features if col in data.columns
    ]

    # Chuyen bien phan loai thanh bien so
    X = pd.get_dummies(
        data[features],
        drop_first=False,
        dtype=float
    )

    y = data["Units_Sold"].astype(float)

    # Chia du lieu theo thoi gian
    split_date = data["Date"].quantile(0.8)

    train_mask = data["Date"] < split_date
    test_mask = data["Date"] >= split_date

    # Kiem tra du lieu huan luyen va kiem tra
    if not train_mask.any():
        raise ValueError(
            "Không có dữ liệu để huấn luyện mô hình."
        )
    if not test_mask.any():
        raise ValueError(
            "Không có dữ liệu để kiểm tra mô hình."
        )

    X_train = X.loc[train_mask].to_numpy(dtype=float)
    X_test = X.loc[test_mask].to_numpy(dtype=float)

    y_train = y.loc[train_mask].to_numpy(dtype=float)
    y_test = y.loc[test_mask].to_numpy(dtype=float)

    if len(X_train) == 0 or len(X_test) == 0:
        raise ValueError(
            "Khong du du lieu de huan luyen va kiem tra."
        )

    # Them cot hang so
    X_train = np.column_stack([
        np.ones(len(X_train)), X_train
    ])

    X_test = np.column_stack([
        np.ones(len(X_test)), X_test
    ])

    # Huan luyen mo hinh hoi quy tuyen tinh
    coefficients, _, _, _ = np.linalg.lstsq(
        X_train,
        y_train,
        rcond=None
    )

    # Du bao nhu cau
    predictions = X_test @ coefficients
    predictions = np.maximum(predictions, 0)

    # Kiem tra ket qua du bao
    if not np.isfinite(predictions).all():
        raise ValueError(
            "Mô hình tạo ra giá trị dự báo không hợp lệ. "
            "Vui lòng kiểm tra dữ liệu đầu vào."
        )

    # Tinh MAE
    mae = np.mean(np.abs(y_test - predictions))

    # Tao bang ket qua
    results = data.loc[
        test_mask,
        ["Date", "SKU_ID", "Warehouse_ID", "Units_Sold"]
    ].copy()

    results["Predicted_Demand"] = predictions

    # Luu ngay bat dau tap kiem tra
    test_start_date = data.loc[test_mask, "Date"].min()

    return coefficients, mae, results, test_start_date