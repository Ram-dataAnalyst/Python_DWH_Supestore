import sys
import subprocess
from pathlib import Path

BASE=Path("/\\")
print(BASE)
files = [item.name for item in BASE.iterdir() if item.is_file()]
print(files)

folders = ["script","landing", "data/processing", "data/archive", "data/error", "data/output"]
for folder in folders:
    try:
        (BASE / folder).mkdir(parents=True, exist_ok=True)
        print(f"Created folder {folder}")
    except:
        print(f"Failed to create folders")

#Create requirements.txt (skip if it already exists)
req_file=BASE / "requirements.txt"
try:
    if not req_file.exists():
        req_file.write_text("pandas\nopenpyxl\npython-dotenv\ngoogle-genai\n")
        print("Created requirements file on ", req_file)
except:
    print("Failed to create requirements file")
finally:
    print("Requirements files Created")

print("Installing requirements...")
subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(req_file)])

env_file = BASE / ".env"
try:
    if not env_file.exists():
        env_file.write_text("DB_HOST=localhost\nDB_PORT=5432\nDB_USER=postgres\nDB_PASSWORD=<PASSWORD>\nDB_NAME=my_production_db\nDB_USER=db_admin_user\nDB_PASSWORD=a_very_secure_and_long_password_123!")
except:
    print("Failed to create requirements file")
finally:
    print("Requirements files Created")
