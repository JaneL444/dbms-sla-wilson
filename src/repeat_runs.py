import csv
import getpass
import os
import random
import time
from datetime import datetime

from bench_mysql import connect, clear_tables, register_document, change_status, FLOW, N_DOCS, N_STATUS
from wilson import wilson_lower

N_RUNS = 8        # сколько повторов
PAUSE_S = 20      # пауза между запусками, сек
T = 2.0           # порог, мс
WARMUP = 100      # отбрасываем прогрев
OUT = "data/series"


def one_run(conn):
    clear_tables(conn)
    doc_ids, lat_reg = [], []
    for i in range(N_DOCS):
        t0 = time.perf_counter()
        doc_ids.append(register_document(conn, i))
        lat_reg.append((time.perf_counter() - t0) * 1000)
    lat_st = []
    for _ in range(N_STATUS):
        d = random.choice(doc_ids)
        t0 = time.perf_counter()
        change_status(conn, d, FLOW[0], FLOW[1])
        lat_st.append((time.perf_counter() - t0) * 1000)
    return lat_reg, lat_st


def save(path, lat):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["latency_ms"])
        w.writerows([[round(x, 3)] for x in lat])


def summary(lat):
    lat = lat[WARMUP:]
    k = sum(t <= T for t in lat)
    return k / len(lat), wilson_lower(k, len(lat))


def main():
    password = os.environ.get("MYSQL_PWD") or getpass.getpass("Пароль root MySQL: ")
    conn = connect(password)
    os.makedirs(OUT, exist_ok=True)

    with open(f"{OUT}/meta.csv", "w", newline="") as m:
        mw = csv.writer(m)
        mw.writerow(["run", "start"])
        for r in range(1, N_RUNS + 1):
            name = f"run{r:02d}"
            os.makedirs(f"{OUT}/{name}", exist_ok=True)
            mw.writerow([name, datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            m.flush()

            lat_reg, lat_st = one_run(conn)
            save(f"{OUT}/{name}/mysql_register.csv", lat_reg)
            save(f"{OUT}/{name}/mysql_status.csv", lat_st)

            p1, l1 = summary(lat_reg)
            p2, l2 = summary(lat_st)
            print(f"{name}: регистрация p̂={p1:.4f} граница={l1:.4f} | "
                  f"статус p̂={p2:.4f} граница={l2:.4f}", flush=True)

            if r < N_RUNS:
                time.sleep(PAUSE_S)

    conn.close()


if __name__ == "__main__":
    main()