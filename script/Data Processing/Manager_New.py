import pandas as pd
from pathlib import Path
import csv
import random

INPUT_FILE = Path(
    r"D:\Ram\Superstore\data\processing\synthetic_output\Superstore_Consolidated.csv"
)

OUTPUT_FILE = Path(
    r"D:\Ram\Superstore\data\processing\synthetic_output\Superstore_Consolidated_Managers.csv"
)
OUTPUT_FILE1 = Path(
    r"D:\Ram\Superstore\data\output\Consolidated_Managers.csv"
)
manager_names=['Jessica Brown','Michael Hernandez','Ashley Moore','Christopher Harris','Emily Young','Matthew Hill','Jennifer Rivera','Joshua Gomez','Sarah Parker','Daniel Miller','Amanda Wilson','David Lee','Elizabeth Ramirez','James Wright']

df = pd.read_csv(INPUT_FILE, low_memory=False,usecols=["Region"])
#print(df.head())
unique_regions = df["Region"].dropna().drop_duplicates()
#print(len(unique_regions))
#print(unique_regions)

selected_managers = {
    region: random.choice(manager_names)
    for region in unique_regions
}
print(selected_managers)

selected_managers = random.sample(manager_names, len(unique_regions))
region_manager = dict(zip(unique_regions, selected_managers))
#print(f"selected_managers: {selected_managers}")
print(region_manager)

with open(OUTPUT_FILE, 'w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(['Region', 'Manager'])  # Header
    writer.writerows(region_manager.items())

with open(OUTPUT_FILE1, 'w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(['Region', 'Manager'])  # Header
    writer.writerows(region_manager.items())
