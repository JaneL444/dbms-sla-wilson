import csv
from wilson import wilson_lower

def load(path):
    with open(path, newline="") as f:
        r = csv.reader(f)
        next(r)
        return [float(row[0]) for row in r]

T, B = 2.0, 5
lat = load("data/mysql_status.csv")[100:]
size = len(lat) // B
for i in range(B):
    part = lat[i*size:(i+1)*size]
    k = sum(t <= T for t in part)
    print(f"блок {i+1}: n={len(part)}, p̂={k/len(part):.4f}, "
          f"нижняя граница={wilson_lower(k, len(part)):.4f}")