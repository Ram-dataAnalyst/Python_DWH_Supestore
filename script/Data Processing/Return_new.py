
import pandas as pd
from pathlib import Path
import random
import csv

# --------------------------------------------------

# CONFIGURATION
# --------------------------------------------------
INPUT_FILE = Path(
    r"D:\Ram\Superstore\data\processing\synthetic_output\Superstore_Consolidated.csv"
)

OUTPUT_FILE = Path(
    r"D:\Ram\Superstore\data\processing\synthetic_output\Superstore_Consolidated_With_Returns.csv"
)
OUTPUT_FILE1 = Path(
    r"D:\Ram\Superstore\data\output\Consolidated_Return.csv"
)
RETURN_PERCENTAGE = 0.12
RANDOM_SEED = 42  # Change this to get a different random selection

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
df = pd.read_csv(INPUT_FILE, low_memory=False,usecols=["Order_ID"])
print(df.head())

if "Order_ID" not in df.columns:
    raise ValueError("Order_ID column not found in the input file.")

# --------------------------------------------------
# PICK RANDOM UNIQUE ORDER IDs
# --------------------------------------------------
unique_orders = df["Order_ID"].dropna().drop_duplicates()
total_orders = len(unique_orders)
print(f"Total orders: {total_orders}")
if total_orders == 0:
    raise ValueError("No valid Order_IDs found.")

orders_to_return = round(total_orders * RETURN_PERCENTAGE)
print(f"Total orders to return: {orders_to_return}")
random.seed(RANDOM_SEED)

selected_orders = set(random.sample(list(unique_orders),orders_to_return))
print(f"Total Selected orders: {len(selected_orders)}")
#
return_dict = {order: "Yes" for order in selected_orders}

print(return_dict)
print(len(return_dict))

with open(OUTPUT_FILE, 'w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(['Order_Id', 'Return'])  # Header
    writer.writerows(return_dict.items())

with open(OUTPUT_FILE1, 'w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(['Order_Id', 'Return'])  # Header
    writer.writerows(return_dict.items())
#print(f"Selected orders: {selected_orders}")
# --------------------------------------------------
# ADD RETURN COLUMN
# --------------------------------------------------
"""
df["return"] = df["Order_ID"].isin(selected_orders).map({
    True: "Yes",
    False: "No"
})

#print(df.head())
filtered_df = df[df["return"] == "Yes"]
print(len(filtered_df))

result = pd.DataFrame({
    "Order_ID": selected_orders,
     "return": "Yes"
})
print(result.head())

# --------------------------------------------------
# SAVE OUTPUT
# --------------------------------------------------
result.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig",mode="w")
result.to_csv(OUTPUT_FILE1, index=False, encoding="utf-8-sig",mode="w")
"""
# --------------------------------------------------
# SUMMARY
# --------------------------------------------------
print("\nRETURN SELECTION COMPLETED")
print("--------------------------------")
print(f"Total records          : {len(df):,}")
print(f"Total unique orders    : {total_orders:,}")
print(f"Selected return orders : {orders_to_return:,}")
print(f"Return percentage      : {orders_to_return / total_orders:.2%}")
print(f"Return count           : {len(return_dict)}")
print(f"Output saved to        : {OUTPUT_FILE}")
print(f"Output saved to        : {OUTPUT_FILE1}")
