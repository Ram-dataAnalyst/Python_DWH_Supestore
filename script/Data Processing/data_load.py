import pandas as pd
from pathlib import Path
import shutil

FILEPATH=Path("/landing")
NEW_FILEPATH=Path("/data/processing")
ARCHIVE_FILEPATH=Path("/data/archive")

for file in FILEPATH.iterdir():
    # If file is csv then move direct to processing folder
    if file.is_file() and file.suffix.lower() in [".csv"]:
        try:
            df = pd.read_csv(file)
            df.to_csv(NEW_FILEPATH / file.name)
        except:
            print(f"{file} not processed")
    # If file is xls,xlsx then convert to csv and move direct to processing folder
    if file.is_file() and file.suffix.lower() in [".xls", ".xlsx"]:
        try:
            # Read all sheets from the Excel file
            sheets = pd.read_excel(file, sheet_name=None)

            # Convert each sheet into a separate CSV
            for sheet_name, df in sheets.items():
                output_file = NEW_FILEPATH / f"{file.stem}_{sheet_name}.csv"

                df.to_csv(
                    output_file,
                    index=False,
                    encoding="utf-8-sig"
                )
                print(f"Converted: {output_file.name}")
        except Exception as e:
            print(f"Failed: {file.name} - {e}")
print("Done.")

try:
    for file in FILEPATH.iterdir():
        print(file.name)
        if file.is_file():
            source_file=FILEPATH/ file.name
            print(source_file)
            destination=ARCHIVE_FILEPATH / file.name
            shutil.move(str(source_file), str(destination))
            print(f"{source_file} moved to {destination} ")
except Exception as e:
    print(f"Failed: {source_file} - {e}")
finally:
    print("Done.")



