import pandas as pd
from pathlib import Path
import shutil


FILEPATH=Path("/data/processing")
new_file_path=Path("/data/processing/json_files")
data_frame = []
try:
    for file in FILEPATH.iterdir():
        if file.is_file() and ("orders" in file.name.lower()):
            df=pd.read_csv(file)
            df=df.head()
            #print(file.name.upper())
            #print(df.head())
            df["File_Name"] = file.stem
            data_frame.append(df)
            combined_df = pd.concat(data_frame, ignore_index=True)
            output_file = new_file_path / "orders.json"
            combined_df.to_json(output_file, index=False)
            #print(combined_df)
except Exception as e:
    print(e)
except FileNotFoundError:
    print("File not found")
finally:
    print("File process completed")
df1=pd.read_json("/data/processing/json_files/orders.json")
for column_name in df1.columns:
    print(column_name)