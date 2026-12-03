import csv
import getpass
import os
import random
import time

import mysql.connector

N_DOCS = 3000          # сколько документов регистрируем
N_STATUS = 3000        # сколько смен статуса делаем
FLOW = ["registered", "approval", "approved", "in_progress", "done"]


def connect(password):
    return mysql.connector.connect(
        host="localhost", user="root", password=password,
        database="edms_test", autocommit=False,
    )


def register_document(conn, i):
    """Сценарий 1: вставка документа + первая запись истории, одна транзакция."""
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO documents (reg_number, title, author, status, created_at) "
            "VALUES (%s, %s, %s, %s, NOW(3))",
            (f"REG-{int(time.time()*1000)}-{i}", f"Документ {i}", "Иванов", FLOW[0]),
        )
        doc_id = cur.lastrowid
        cur.execute(
            "INSERT INTO status_history (document_id, old_status, new_status, changed_at) "
            "VALUES (%s, NULL, %s, NOW(3))",
            (doc_id, FLOW[0]),
        )
        conn.commit()
        return doc_id
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


def change_status(conn, doc_id, old, new):
    """Сценарий 2: смена статуса + запись истории, одна транзакция."""
    cur = conn.cursor()
    try:
        cur.execute("UPDATE documents SET status=%s WHERE id=%s", (new, doc_id))
        cur.execute(
            "INSERT INTO status_history (document_id, old_status, new_status, changed_at) "
            "VALUES (%s, %s, %s, NOW(3))",
            (doc_id, old, new),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


def clear_tables(conn):
    cur = conn.cursor()
    cur.execute("SET FOREIGN_KEY_CHECKS = 0")
    cur.execute("TRUNCATE status_history")
    cur.execute("TRUNCATE documents")
    cur.execute("SET FOREIGN_KEY_CHECKS = 1")
    conn.commit()
    cur.execute("SELECT COUNT(*) FROM documents")
    print("документов в таблице перед тестом:", cur.fetchone()[0])
    cur.close()


def main():
    password = os.environ.get("MYSQL_PWD") or getpass.getpass("Пароль root MySQL: ")
    conn = connect(password)
    clear_tables(conn)

    os.makedirs("data", exist_ok=True)

    # Сценарий 1
    doc_ids, lat_reg = [], []
    for i in range(N_DOCS):
        t0 = time.perf_counter()
        doc_ids.append(register_document(conn, i))
        lat_reg.append((time.perf_counter() - t0) * 1000)

    # Сценарий 2
    lat_st = []
    for _ in range(N_STATUS):
        d = random.choice(doc_ids)
        t0 = time.perf_counter()
        change_status(conn, d, FLOW[0], FLOW[1])
        lat_st.append((time.perf_counter() - t0) * 1000)

    for name, lat in [("register", lat_reg), ("status", lat_st)]:
        with open(f"data/mysql_{name}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["latency_ms"])
            w.writerows([[round(x, 3)] for x in lat])
        lat_sorted = sorted(lat)
        print(name, "n =", len(lat),
              "медиана =", round(lat_sorted[len(lat)//2], 2), "мс",
              "p99 =", round(lat_sorted[int(len(lat)*0.99)], 2), "мс")

    conn.close()


if __name__ == "__main__":
    main()