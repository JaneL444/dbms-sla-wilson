import csv
import sys
from wilson import wilson_lower

def load(path):
    with open(path, newline="") as f:
        r = csv.reader(f)
        next(r)
        return [float(row[0]) for row in r]

def report(name, path, T, p_req, warmup=100, z=1.645):
    lat = load(path)[warmup:]          # отбрасываем прогрев
    k = sum(t <= T for t in lat)
    n = len(lat)
    low = wilson_lower(k, n, z)
    print(f"{name}: n={n}, T={T} мс, быстрых={k}, "
          f"p̂={k/n:.4f}, нижняя граница={low:.4f}, "
          f"требование {p_req} -> {'выполнено' if low >= p_req else 'не подтверждено'}")

if __name__ == "__main__":
    for T in (2.0, 3.0, 5.0):
        report("регистрация", "data/mysql_register.csv", T, 0.95)
        report("смена статуса", "data/mysql_status.csv", T, 0.95)