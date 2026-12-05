import csv
import glob
import os
import statistics

import matplotlib.pyplot as plt
from wilson import wilson_lower

T = 2.0
WARMUP = 100
P_REQ = 0.95
SCENARIOS = [("register", "Регистрация"), ("status", "Смена статуса")]


def load(path):
    with open(path, newline="") as f:
        r = csv.reader(f)
        next(r)
        return [float(row[0]) for row in r]


runs = sorted(glob.glob("data/series/run*"))
os.makedirs("habr/figures", exist_ok=True)
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)

for ax, (key, title) in zip(axes, SCENARIOS):
    names, ps, lows, ks, ns = [], [], [], [], []
    for r in runs:
        lat = load(f"{r}/mysql_{key}.csv")[WARMUP:]
        k, n = sum(t <= T for t in lat), len(lat)
        names.append(os.path.basename(r))
        ks.append(k)
        ns.append(n)
        ps.append(k / n)
        lows.append(wilson_lower(k, n))

    print(f"\n=== {title}, T = {T} мс ===")
    for nm, p, lo in zip(names, ps, lows):
        print(f"{nm}: p̂={p:.4f}  граница={lo:.4f}")
    print(f"среднее p̂={statistics.mean(ps):.4f}, "
          f"ст.откл.={statistics.stdev(ps):.4f}, "
          f"min={min(ps):.4f}, max={max(ps):.4f}")
    print(f"запусков с границей >= {P_REQ}: {sum(l >= P_REQ for l in lows)} из {len(lows)}")
    print(f"запусков с p̂ >= {P_REQ}: {sum(p >= P_REQ for p in ps)} из {len(ps)}")
    K, N = sum(ks), sum(ns)
    print(f"по всем запускам вместе: p̂={K/N:.4f}, граница={wilson_lower(K, N):.4f}")

    x = range(1, len(names) + 1)
    ax.plot(x, ps, "o", label="наблюдаемая доля p̂")
    ax.plot(x, lows, "v", label="нижняя граница Уилсона")
    ax.axhline(P_REQ, ls=":", color="red", label="требование 0,95")
    ax.set_title(title)
    ax.set_xlabel("номер запуска")
    ax.grid(alpha=0.3)

axes[0].set_ylabel("доля транзакций ≤ 2 мс")
axes[0].legend(loc="lower right")
plt.tight_layout()
plt.savefig("habr/figures/series.png", dpi=150, bbox_inches="tight")
print("\nготово: habr/figures/series.png")