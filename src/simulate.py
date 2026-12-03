import os
import numpy as np
import matplotlib.pyplot as plt
from wilson import wilson_lower

p_hat = 0.96
ns = np.unique(np.logspace(2, 4, 200).astype(int))
lows = [wilson_lower(p_hat * n, n) for n in ns]

n_cross = next(n for n in range(100, 20001) if wilson_lower(p_hat * n, n) >= 0.95)
print("граница пересекает 0,95 при n =", n_cross)

os.makedirs("habr/figures", exist_ok=True)

plt.figure(figsize=(8, 5))
plt.semilogx(ns, lows, label="нижняя граница Уилсона")
plt.axhline(p_hat, ls="--", color="gray", label="наблюдаемая доля 0,96")
plt.axhline(0.95, ls=":", color="red", label="требование 0,95")
plt.xlabel("число замеров n")
plt.ylabel("доля")
plt.title("Синтетический пример: граница и число замеров")
plt.legend()
plt.grid(alpha=0.3)
plt.savefig("habr/figures/wilson_vs_n.png", dpi=150, bbox_inches="tight")
print("готово: habr/figures/wilson_vs_n.png")