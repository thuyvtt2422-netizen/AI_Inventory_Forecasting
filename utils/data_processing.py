
import pandas as pd


def load_data(file):
    """Doc du lieu CSV"""
    df = pd.read_csv(file)

    # Chuyen cot Date sang dang ngay thang
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Sap xep theo ngay
    df = df.sort_values("Date").reset_index(drop=True)

    return df


def check_data(df):
    """Kiem tra tong quan du lieu"""
    result = {
        "So dong": len(df),
        "So cot": len(df.columns),
        "So SKU": df["SKU_ID"].nunique(),
        "So gia tri thieu": int(df.isnull().sum().sum()),
        "So dong trung lap": int(df.duplicated().sum())
    }

    return result


def prepare_data(df):
    """Chuan bi du lieu cho mo hinh du bao"""

    required_columns = [
        "Date",
        "SKU_ID",
        "Warehouse_ID",
        "Units_Sold"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Thieu cot du lieu: {column}")

    data = df.copy()

    # Loai bo cac dong thieu du lieu can thiet
    data = data.dropna(
        subset=required_columns
    )

    # Sap xep du lieu theo SKU, kho va ngay
    data = data.sort_values(
        ["SKU_ID", "Warehouse_ID", "Date"]
    ).reset_index(drop=True)

    # Tao cac dac trung tu du lieu lich su
    grouped = data.groupby(
        ["SKU_ID", "Warehouse_ID"],
        sort=False
    )["Units_Sold"]

    data["Demand_Lag_1"] = grouped.shift(1)
    data["Demand_Lag_7"] = grouped.shift(7)

    data["Demand_MA_7"] = (
        data.groupby(
            ["SKU_ID", "Warehouse_ID"]
        )["Units_Sold"]
        .transform(
            lambda x: x.shift(1).rolling(7).mean()
        )
    )

    # Loai bo cac dong chua du thong tin lich su
    data = data.dropna(
        subset=[
            "Demand_Lag_1",
            "Demand_Lag_7",
            "Demand_MA_7"
        ]
    ).reset_index(drop=True)

    # Kiem tra du lieu sau tien xu ly
    if data.empty:
        raise ValueError(
            "Không đủ dữ liệu lịch sử để tạo các biến đầu vào cho mô hình."
        )

    return data

