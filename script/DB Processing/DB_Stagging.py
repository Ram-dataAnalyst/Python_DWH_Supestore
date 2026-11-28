import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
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

# 3. Use the variables (Example connection check)
print(f"Connecting to database '{DB_NAME}' at {DB_HOST}:{DB_PORT} as user '{DB_USER}'...")

#Source file folder
folder="D:\\Ram\\Superstore\\data\\output\\"

#table name allocated
table_file_dict = {
    "stg_orders" : folder + "Consolidated_Orders.csv",
    "stg_managers"     : folder + "Consolidated_Managers.csv",
    "stg_return"     : folder + "Consolidated_Return.csv"
}
print(table_file_dict) # test print table_file_dict
#main code begins
#─── 6. Loop & Load ─────────────────────────────────────────────────────────
#        Iterates 3 times (one per dictionary entry)
#        Each iteration: reads CSV → loads to MySQL staging table
try:
    for table, file in table_file_dict.items():
        df = pd.read_csv(file) # Read CSV into a pandas DataFrame (in-memory table)
        df.to_sql(table, con=engine, schema=schema_name, index=False, if_exists="replace") # Load DataFrame → MySQL staging table (replace if already exists)
        print(f"Rows loaded into table: {table}")
except Exception as e:
    print(e)

