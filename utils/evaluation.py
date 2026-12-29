
import numpy as np
import pandas as pd


def calculate_inventory_metrics(df):
    # Tinh tong nhu cau
    total_demand = df["Units_Sold"].sum()

    # Tinh tong so luong hang khong dap ung duoc
    total_shortage = df["Shortage"].sum()

    # Tinh ty le thieu hang
    shortage_rate = (
        total_shortage / total_demand * 100
        if total_demand > 0
        else 0
    )

    # Tinh ton kho trung binh
    average_inventory = df["Inventory_Level"].mean()

    return {
        "Shortage_Rate": shortage_rate,
        "Average_Inventory": average_inventory
    }


def simulate_fixed_policy(df, test_start_date):
    results = []

    # Tach du lieu huan luyen va kiem tra
    train_data = df[df["Date"] < test_start_date].copy()
    test_data = df[df["Date"] >= test_start_date].copy()

    if train_data.empty or test_data.empty:
        raise ValueError("Khong du du lieu de mo phong.")

    # Tinh so luong dat hang trung vi chung tu du lieu huan luyen
    valid_orders = train_data.loc[
        train_data["Order_Quantity"] > 0,
        "Order_Quantity"
    ]

    if valid_orders.empty:
        raise ValueError("Khong tim thay Order_Quantity hop le.")

    global_order_quantity = float(valid_orders.median())

    # Mo phong rieng cho tung SKU va kho
    for (sku, warehouse), group in test_data.groupby(
        ["SKU_ID", "Warehouse_ID"]
    ):
        group = group.sort_values("Date").copy()

        history = train_data[
            (train_data["SKU_ID"] == sku)
            & (train_data["Warehouse_ID"] == warehouse)
        ]

        if history.empty:
            continue

        # ROP co dinh tinh tu du lieu huan luyen
        reorder_point = float(history["Reorder_Point"].median())

        # So luong dat hang co dinh
        valid_group_orders = history.loc[
            history["Order_Quantity"] > 0,
            "Order_Quantity"
        ]

        if not valid_group_orders.empty:
            order_quantity = float(valid_group_orders.median())
        else:
            order_quantity = global_order_quantity

        # Thoi gian giao hang
        lead_time = max(
            int(history["Supplier_Lead_Time_Days"].median()),
            1
        )

        # Ton kho dau ky: ban ghi cuoi cung truoc giai doan kiem tra
        inventory = float(
            history.sort_values("Date")["Inventory_Level"].iloc[-1]
        )

        pending_orders = []

        for _, row in group.iterrows():
            date = row["Date"]
            demand = float(row["Units_Sold"])

            # Nhan hang khi den han
            arrived_orders = [
                order for order in pending_orders
                if order["arrival_date"] <= date
            ]

            for order in arrived_orders:
                inventory += order["quantity"]

            pending_orders = [
                order for order in pending_orders
                if order["arrival_date"] > date
            ]

            # Dap ung nhu cau
            shortage = max(demand - inventory, 0)
            inventory = max(inventory - demand, 0)

            # Tinh ton kho vi tri
            inventory_position = inventory + sum(
                order["quantity"]
                for order in pending_orders
            )

            # Dat hang theo ROP co dinh
            if (
                inventory_position <= reorder_point
                and order_quantity > 0
            ):
                pending_orders.append({
                    "quantity": order_quantity,
                    "arrival_date": date + pd.Timedelta(
                        days=lead_time
                    )
                })

            results.append({
                "Date": date,
                "SKU_ID": sku,
                "Warehouse_ID": warehouse,
                "Units_Sold": demand,
                "Inventory_Level": inventory,
                "Shortage": shortage
            })

    return pd.DataFrame(results)


def simulate_ai_policy(
    df,
    forecast_results,
    test_start_date,
    service_factor=1.65
):
    results = []

    # Du lieu huan luyen
    train_data = df[df["Date"] < test_start_date].copy()

    if train_data.empty or forecast_results.empty:
        raise ValueError("Khong du du lieu de mo phong AI.")

    # So luong dat hang trung vi chung
    valid_orders = train_data.loc[
        train_data["Order_Quantity"] > 0,
        "Order_Quantity"
    ]

    if valid_orders.empty:
        raise ValueError("Khong tim thay Order_Quantity hop le.")

    global_order_quantity = float(valid_orders.median())

    # Mo phong theo tung SKU va kho
    for (sku, warehouse), group in forecast_results.groupby(
        ["SKU_ID", "Warehouse_ID"]
    ):
        group = group.sort_values("Date").copy()

        history = train_data[
            (train_data["SKU_ID"] == sku)
            & (train_data["Warehouse_ID"] == warehouse)
        ]

        if history.empty:
            continue

        # So luong dat hang co dinh, giong Baseline
        valid_group_orders = history.loc[
            history["Order_Quantity"] > 0,
            "Order_Quantity"
        ]

        if not valid_group_orders.empty:
            order_quantity = float(valid_group_orders.median())
        else:
            order_quantity = global_order_quantity

        # Thoi gian giao hang
        lead_time = max(
            int(history["Supplier_Lead_Time_Days"].median()),
            1
        )

        # Do lech chuan nhu cau trong giai doan huan luyen
        demand_std = history["Units_Sold"].std()

        if pd.isna(demand_std):
            demand_std = 0

        # Ton kho an toan
        safety_stock = (
            service_factor * demand_std * np.sqrt(lead_time)
        )

        # Ton kho dau ky
        inventory = float(
            history.sort_values("Date")["Inventory_Level"].iloc[-1]
        )

        pending_orders = []

        for _, row in group.iterrows():
            date = row["Date"]
            demand = float(row["Units_Sold"])
            predicted_demand = max(
                float(row["Predicted_Demand"]),
                0
            )

            # Nhan hang khi den han
            arrived_orders = [
                order for order in pending_orders
                if order["arrival_date"] <= date
            ]

            for order in arrived_orders:
                inventory += order["quantity"]

            pending_orders = [
                order for order in pending_orders
                if order["arrival_date"] > date
            ]

            # Dap ung nhu cau thuc te
            shortage = max(demand - inventory, 0)
            inventory = max(inventory - demand, 0)

            # ROP dong dua tren du bao AI
            ai_reorder_point = (
                predicted_demand * lead_time + safety_stock
            )

            # Tinh ton kho vi tri
            inventory_position = inventory + sum(
                order["quantity"]
                for order in pending_orders
            )

            # Dat hang theo ROP cua AI
            if (
                inventory_position <= ai_reorder_point
                and order_quantity > 0
            ):
                pending_orders.append({
                    "quantity": order_quantity,
                    "arrival_date": date + pd.Timedelta(
                        days=lead_time
                    )
                })

            results.append({
                "Date": date,
                "SKU_ID": sku,
                "Warehouse_ID": warehouse,
                "Units_Sold": demand,
                "Inventory_Level": inventory,
                "Shortage": shortage
            })

    return pd.DataFrame(results)
