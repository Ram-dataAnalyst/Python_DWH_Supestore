import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL,text
import pandas as pd
# 1. Load the environment variables from the .env file
load_dotenv()

# 2. Retrieve individual database credentials
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

database_url = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)

engine = create_engine(database_url)

#orders_df = pd.read_sql(text("SELECT * FROM staging.stg_orders"), engine)
#print(orders_df.head())

tables_name=["staging.stg_orders","staging.stg_managers","staging.stg_return"]
for table_name in tables_name:
    print(f"Loading data from {table_name} table\n")
    df=pd.read_sql(text(f"SELECT * FROM {table_name}"), engine)
    print(df.head())


df_ods = pd.read_sql(text(f"SELECT * FROM ods.ods_orders"), engine)
print(df_ods.head())
print(df_ods.info())