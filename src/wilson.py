from math import sqrt


def wilson_lower(k: int, n: int, z: float = 1.645) -> float:
    """Нижняя граница интервала Уилсона для доли k/n."""
    if n == 0:
        return 0.0
    p = k / n
    v = p * (1 - p) / n + z**2 / (4 * n**2)
    return (p + z**2 / (2 * n) - z * sqrt(v)) / (1 + z**2 / n)


def complies(latencies_ms, T_ms, p_req, guarantees_ok, z=1.645):
    """True, если проверки корректности пройдены и нижняя граница >= p_req."""
    if not guarantees_ok:
        return False
    k = sum(t <= T_ms for t in latencies_ms)
    return wilson_lower(k, len(latencies_ms), z) >= p_req


if __name__ == "__main__":
    for k, n in [(48, 50), (480, 500), (4800, 5000)]:
        print(n, k, round(wilson_lower(k, n), 4))