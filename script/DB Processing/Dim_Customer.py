import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL,create_engine


load_dotenv()
# PostgreSQL connection
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

#DB Connection & engine creation
database_url = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)
engine = create_engine(database_url)
print("Connecting to database...")
#Base = declarative_base()
ods_schema="ods"
edw_schema="edw"

ods_df=pd.read_sql("select * from ods.ods_orders", engine)
print("ods_orders table loaded to dataframe")
ods_df['load_dt'] = pd.Timestamp.now()
unique_order_priority= (ods_df["Order_Priority"].dropna().drop_duplicates())
unique_ship_mode=(ods_df["Ship_Mode"].dropna().drop_duplicates())

print("Loading Customers Data...")
edw_dim_cus = pd.DataFrame( {
    "Customer_ID": ods_df["Customer_ID"],
    "Customer_Name": ods_df["Customer_Name"],
    "Customer_Segment": ods_df["Customer_Segment"],
    "load_dt": ods_df["load_dt"]
    }
)
edw_dim_cus.to_sql(
    name='dim_customer',
    con=engine,
    schema=edw_schema,
    if_exists="replace",
    index=False,
    )
print("Dim Customers table load Competed \nLoading Products Data...")

edw_dim_pro = pd.DataFrame( {
    "Product_ID": ods_df["Product_ID"],
    "Category": ods_df["Category"],
    "Sub_Category": ods_df["Sub_Category"],
    "Product_Name": ods_df["Product_Name"],
    "load_dt": ods_df["load_dt"]
    }
)
edw_dim_pro.to_sql(
    name='dim_products',
    con=engine,
    schema=edw_schema,
    if_exists="replace",
    index=False,
    )
print("Dim Products table load Competed \nLoading Geography Data...")

edw_dim_Geo = pd.DataFrame( {
    "Country": ods_df["Country"],
    "City": ods_df["City"],
    "State": ods_df["State"],
    "Region": ods_df["Region"],
    "Market": ods_df["Market"],
    "load_dt": ods_df["load_dt"]
}
)

edw_dim_Geo.to_sql(
    name='dim_geo',
    con=engine,
    schema=edw_schema,
    if_exists="replace",
    index=False,
    )
print("Dim Geography table load Competed \nLoading order_priority Data...")

edw_dim_order_priority = pd.DataFrame({
    "Order_Priority": unique_order_priority
})
edw_dim_order_priority["Priority_ID"] = range(
    1, len(edw_dim_order_priority) + 1
)
edw_dim_order_priority["load_dt"] = pd.Timestamp.now()
edw_dim_order_priority = edw_dim_order_priority[
    ["Priority_ID", "Order_Priority", "load_dt"]
]
edw_dim_order_priority.to_sql(
    name='dim_order_priority',
    con=engine,
    schema=edw_schema,
    if_exists="replace",
    index=False,
    )
print("Dim order_priority table load Competed \nLoading  Ship_mode Data...")

edw_dim_ship_mode = pd.DataFrame({
    "Ship_mode": unique_ship_mode
})
edw_dim_ship_mode["Id"] = range(
    1, len(edw_dim_ship_mode) + 1
)
edw_dim_ship_mode["load_dt"] = pd.Timestamp.now()
edw_dim_ship_mode = edw_dim_ship_mode[
    ["Id", "Ship_mode", "load_dt"]
]
edw_dim_ship_mode.to_sql(
    name='dim_ship_mode',
    con=engine,
    schema=edw_schema,
    if_exists="replace",
    index=False,
    )
print("Dim order_priority table load Competed \nLoading  Dim Managers Data...")
#ods_managers
ods_df_man=pd.read_sql("select * from ods.ods_managers", engine)
ods_df_man['load_dt'] = pd.Timestamp.now()
ods_df_man.to_sql(name='dim_managers',
    con=engine,
    schema=edw_schema,
    if_exists="replace",
    index=False,)
print("Dim Dim Managers table load Competed \nLoading Returns Data...")
#return orders
ods_df_return=pd.read_sql("select * from ods.ods_return", engine)
ods_df_man['load_dt'] = pd.Timestamp.now()
ods_df_man.to_sql(name='dim_returns',
    con=engine,
    schema=edw_schema,
    if_exists="replace",
    index=False,)

print("Dim Dim Returns table load Competed \nLoading fact table Data...")
#Fact tables creations
#ods_df
fact_df_orders=pd.DataFrame({
    "Row_ID": ods_df["Row_ID"],
    "Order_ID": ods_df["Order_ID"],
    "Order_Date": ods_df["Order_Date"],
    "Ship_Date": ods_df["Ship_Date"],
    "Order_Priority": ods_df["Order_Priority"],
    "Ship_Mode": ods_df["Ship_Mode"],
    "Customer_ID": ods_df["Customer_ID"],
    "City": ods_df["City"],
    "Sales": ods_df["Sales"],
    "Quantity": ods_df["Quantity"],
    "Discount": ods_df["Discount"],
    "Profit": ods_df["Profit"],
    "Shipping_Cost": ods_df["Shipping_Cost"],
    "load_dt": ods_df["load_dt"]
}
)

fact_df_orders.to_sql(
    name='fact_orders',
    con=engine,
    schema=edw_schema,
    if_exists="replace",
    index=False,
    )
print("Fact table data loaded Successfully")
print("All Fact & Dimension tables created successfully")