import pandas as pd
import os

# Duong dan du lieu
SOURCE_FILE = "data/supply_chain_dataset1.csv"
DATA_FILE = "data/inventory_data.csv"


# Doc du lieu ton kho
def load_inventory_data():

    # Neu da co file ton kho rieng
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)

    # Neu chua co, lay du lieu tu file goc
    elif os.path.exists(SOURCE_FILE):
        df = pd.read_csv(SOURCE_FILE)

        df["Date"] = pd.to_datetime(
            df["Date"],
            errors="coerce"
        )

        df = df.dropna(subset=["Date"])

        # Lay ban ghi moi nhat cua tung SKU tai tung kho
        df = df.sort_values("Date")

        df = df.drop_duplicates(
            subset=["SKU_ID", "Warehouse_ID"],
            keep="last"
        ).copy()

        return df.reset_index(drop=True)

    else:
        return pd.DataFrame()

    return df

# Luu du lieu ton kho
def save_inventory_data(df):

    # Tao thu muc data neu chua ton tai
    os.makedirs("data", exist_ok=True)

    # Luu du lieu vao file CSV
    df.to_csv(
        DATA_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    return True

# Them san pham moi vao kho
def add_inventory_item(
    df,
    sku_id,
    warehouse_id,
    inventory_level,
    unit_cost,
    lead_time,
    reorder_point
):

    # Kiem tra SKU va kho da ton tai
    duplicate = False

    if not df.empty:
        duplicate = (
            (df["SKU_ID"].astype(str) == str(sku_id))
            & (df["Warehouse_ID"].astype(str) == str(warehouse_id))
        ).any()

    if duplicate:
        return False, "SKU này đã tồn tại trong kho."

    # Tao ban ghi san pham moi
    new_item = {
        "Date": pd.Timestamp.today().normalize(),
        "SKU_ID": sku_id,
        "Warehouse_ID": warehouse_id,
        "Units_Sold": 0,
        "Inventory_Level": inventory_level,
        "Supplier_Lead_Time_Days": lead_time,
        "Reorder_Point": reorder_point,
        "Order_Quantity": 0,
        "Unit_Cost": unit_cost
    }

    # Them vao bang du lieu
    new_df = pd.concat(
        [df, pd.DataFrame([new_item])],
        ignore_index=True
    )

    save_inventory_data(new_df)

    return True, new_df

# Cap nhat thong tin san pham
def update_inventory_item(
    df,
    sku_id,
    warehouse_id,
    inventory_level,
    unit_cost,
    lead_time,
    reorder_point
):

    df = df.copy()
    
    # Tim san pham can cap nhat
    mask = (
        (df["SKU_ID"].astype(str) == str(sku_id))
        & (df["Warehouse_ID"].astype(str) == str(warehouse_id))
    )

    if not mask.any():
        return False, "Không tìm thấy sản phẩm cần cập nhật."

    # Tim ban ghi moi nhat
    latest_index = df.loc[mask, "Date"].idxmax()

    # Cap nhat ban ghi moi nhat
    df.loc[latest_index, "Inventory_Level"] = inventory_level
    df.loc[latest_index, "Unit_Cost"] = unit_cost
    df.loc[latest_index, "Supplier_Lead_Time_Days"] = lead_time
    df.loc[latest_index, "Reorder_Point"] = reorder_point

    # Cap nhat ngay thay doi
    df.loc[latest_index, "Date"] = pd.Timestamp.today().strftime("%Y-%m-%d")

    save_inventory_data(df)

    return True, df

# Xoa san pham khoi danh sach
def delete_inventory_item(df, sku_id, warehouse_id):

    # Tim san pham can xoa
    mask = (
        (df["SKU_ID"].astype(str) == str(sku_id))
        & (df["Warehouse_ID"].astype(str) == str(warehouse_id))
    )

    if not mask.any():
        return False, "Không tìm thấy sản phẩm cần xóa."

    # Xoa san pham
    new_df = df.loc[~mask].copy()

    save_inventory_data(new_df)

    return True, new_df

# Luu lich su giao dich kho
def save_transaction(sku_id, warehouse_id, transaction_type, quantity):
    transaction_file = "data/inventory_transactions.csv"

    os.makedirs("data", exist_ok=True)

    transaction = {
        "Transaction_Date": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
        "SKU_ID": sku_id,
        "Warehouse_ID": warehouse_id,
        "Transaction_Type": transaction_type,
        "Quantity": quantity
    }

    transaction_df = pd.DataFrame([transaction])

    transaction_df.to_csv(
        transaction_file,
        mode="a",
        header=not os.path.exists(transaction_file),
        index=False,
        encoding="utf-8-sig"
    )


# Doc lich su giao dich kho
def load_transaction_data():
    transaction_file = "data/inventory_transactions.csv"

    if os.path.exists(transaction_file):
        return pd.read_csv(transaction_file)

    return pd.DataFrame(
        columns=[
            "Transaction_Date",
            "SKU_ID",
            "Warehouse_ID",
            "Transaction_Type",
            "Quantity"
        ]
    )

# Nhap hang vao kho
def receive_stock(df, sku_id, warehouse_id, quantity):

    df = df.copy()

    if quantity <= 0:
        return False, "Số lượng nhập phải lớn hơn 0."

    mask = (
        (df["SKU_ID"].astype(str) == str(sku_id))
        & (df["Warehouse_ID"].astype(str) == str(warehouse_id))
    )

    if not mask.any():
        return False, "Không tìm thấy sản phẩm trong kho."

    latest_index = df.loc[mask, "Date"].idxmax()

    current_stock = df.loc[latest_index, "Inventory_Level"]

    if pd.isna(current_stock) or current_stock < 0:
        return False, "Dữ liệu tồn kho hiện tại không hợp lệ."

    df.loc[latest_index, "Inventory_Level"] = current_stock + quantity
    df.loc[latest_index, "Date"] = pd.Timestamp.today().strftime("%Y-%m-%d")

    save_inventory_data(df)

    save_transaction(
        sku_id,
        warehouse_id,
        "Nhập hàng",
        quantity
    )

    return True, df


# Xuat hang khoi kho
def issue_stock(df, sku_id, warehouse_id, quantity):

    df = df.copy()

    if quantity <= 0:
        return False, "Số lượng xuất phải lớn hơn 0."

    mask = (
        (df["SKU_ID"].astype(str) == str(sku_id))
        & (df["Warehouse_ID"].astype(str) == str(warehouse_id))
    )

    if not mask.any():
        return False, "Không tìm thấy sản phẩm trong kho."

    latest_index = df.loc[mask, "Date"].idxmax()

    current_stock = df.loc[latest_index, "Inventory_Level"]

    if pd.isna(current_stock) or current_stock < 0:
        return False, "Dữ liệu tồn kho hiện tại không hợp lệ."

    if quantity > current_stock:
        return False, "Số lượng xuất vượt quá tồn kho hiện tại."

    df.loc[latest_index, "Inventory_Level"] -= quantity
    df.loc[latest_index, "Date"] = pd.Timestamp.today().strftime("%Y-%m-%d")

    save_inventory_data(df)

    save_transaction(
        sku_id,
        warehouse_id,
        "Xuất hàng",
        quantity
    )

    return True, df