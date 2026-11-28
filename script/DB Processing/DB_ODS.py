import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL,text,Date,String,Integer,Numeric,DateTime
import pandas as pd

# 1. Load the environment variables from the .env file
load_dotenv()

# 2. Retrieve individual database credentials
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
schema_name = "staging"
new_schema="ods"


stg_df = pd.read_sql(text(f"SELECT * FROM staging.stg_orders"), engine)
print(stg_df.head())
print(stg_df.dtypes)
date_columns = ['Order_Date', 'Ship_Date']

stg_df[date_columns] = stg_df[date_columns].apply(
    lambda col: pd.to_datetime(
        col,
    format='%d-%m-%Y',
    ).dt.date
)
stg_df['load_dt'] = pd.Timestamp.now()
print(stg_df.head())
print(stg_df.dtypes)


odsdb_df = pd.DataFrame( {
    "Row_ID": stg_df["Row_ID"],
    "Order_ID": stg_df["Order_ID"],
    "Order_Date": stg_df["Order_Date"],
    "Ship_Date": stg_df["Ship_Date"],
    "Ship_Mode": stg_df["Ship_Mode"],
    "Customer_ID": stg_df["Customer_ID"],
    "Customer_Name": stg_df["Customer_Name"],
    "Customer_Segment": stg_df["Customer_Segment"],
    "Country": stg_df["Country"],
    "City": stg_df["City"],
    "State": stg_df["State"],
    "Region": stg_df["Region"],
    "Product_ID": stg_df["Product_ID"],
    "Category": stg_df["Category"],
    "Sub_Category": stg_df["Sub_Category"],
    "Product_Name": stg_df["Product_Name"],
    "Sales": stg_df["Sales"],
    "Quantity": stg_df["Quantity"],
    "Discount": stg_df["Discount"],
    "Profit": stg_df["Profit"],
    "Shipping_Cost": stg_df["Shipping_Cost"],
    "Order_Priority": stg_df["Order_Priority"],
    "Market": stg_df["Market"],
    "load_dt": stg_df["load_dt"]
}
)

odsdb_df.to_sql(
    name='ods_orders',
    con=engine,
    schema='ods',
    if_exists="replace",
    index=False,
    )

# --- Step 2: Load branches ---
odsdb_managers_df = pd.read_sql(text(f"SELECT * FROM staging.stg_managers"), engine)
odsdb_managers_df['load_dt'] = pd.Timestamp.now()

print(odsdb_managers_df.head())

odsdb_managers_df.to_sql(
    name='ods_managers',
    con=engine,
    schema='ods',
    if_exists="replace",
    index=False,
    )

# --- Step 3: Load branches ---
odsdb_return_df = pd.read_sql(text(f"SELECT * FROM staging.stg_return"), engine)
odsdb_return_df['load_dt'] = pd.Timestamp.now()

print(odsdb_return_df.head())

odsdb_return_df.to_sql(
    name='ods_return',
    con=engine,
    schema='ods',
    if_exists="replace",
    index=False,
    )
