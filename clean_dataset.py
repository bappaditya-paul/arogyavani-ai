import pandas as pd
import random
import csv
from io import StringIO
import sys

input_file = r"e:\Coding\ArogyaVani (आरोग्यवाणी)\dataset\agartala doctor.csv.csv"
output_file = r"e:\Coding\ArogyaVani (आरोग्यवाणी)\dataset\doctors.csv"

data = []
with open(input_file, 'r', encoding='utf-8', errors='replace') as f:
    lines = f.readlines()

for line in lines:
    line = line.strip()
    if not line or line.startswith("Doctor Name") or line.startswith('"Doctor Name') or line.startswith("Number of Entries") or line in ["7,,,", "9,,,"]:
        continue
    
    while line.endswith(','):
        line = line[:-1]
    
    if line.startswith('"') and line.endswith('"'):
        line = line[1:-1].replace('""', '"')
        
    reader = csv.reader(StringIO(line))
    try:
        row = next(reader)
        if len(row) >= 4:
            data.append(row[:4])
        elif len(row) == 1:
            parts = line.split(',')
            if len(parts) >= 4:
                data.append(parts[:4])
    except Exception as e:
        pass

df = pd.DataFrame(data, columns=["Doctor Name", "Specialty", "Address", "Rating"])

# Deduplicate by Doctor Name and reset index to ensure clean assignment later
df = df.drop_duplicates(subset=["Doctor Name"]).reset_index(drop=True)

def parse_rating(val):
    try:
        return float(str(val).split()[0])
    except:
        return 0.0

df["Rating"] = df["Rating"].apply(parse_rating)

df["City"] = "agartala"
df["IsOpen"] = True

random.seed(42)
# Assign lists directly to avoid index alignment issues
df["Latitude"] = [23.8315 + random.uniform(-0.02, 0.02) for _ in range(len(df))]
df["Longitude"] = [91.2868 + random.uniform(-0.02, 0.02) for _ in range(len(df))]

df.to_csv(output_file, index=False)
sys.stdout.reconfigure(encoding='utf-8')
print(f"Cleaning complete. Reduced from {len(lines)} raw lines to {len(df)} unique doctors.")
