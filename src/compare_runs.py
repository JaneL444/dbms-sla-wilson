import csv
from wilson import wilson_lower

T = 2.0        # порог, мс
WARMUP = 100   # отбрасываем прогрев
BLOCKS = 5
RUNS = ["run1", "run2", "run3", "run4"]
SCENARIOS = [("register", "регистрация"), ("status", "смена статуса")]


def load(path):
    with open(path, newline="") as f:
        r = csv.reader(f)
        next(r)
        return [float(row[0]) for row in r]


def share(part):
    k = sum(t <= T for t in part)
    return k / len(part), wilson_lower(k, len(part))


for key, title in SCENARIOS:
    print(f"\n=== {title}, T = {T} мс ===")
    for run in RUNS:
        lat = load(f"data/{run}/mysql_{key}.csv")[WARMUP:]
        p_all, l_all = share(lat)
        size = len(lat) // BLOCKS
        blocks = []
        for i in range(BLOCKS):
            p, _ = share(lat[i * size:(i + 1) * size])
            blocks.append(f"{p:.3f}")
        print(f"{run}: всего p̂={p_all:.4f}, граница={l_all:.4f} | "
              f"блоки p̂: {' '.join(blocks)}")