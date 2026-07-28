import os
import sqlite3

from config import DATA_DIR


def db_path(name):
    return os.path.join(DATA_DIR, f"{name}.db")


def get_conn(name):
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(db_path(name))
    conn.row_factory = sqlite3.Row
    return conn


def ensure_seeded(name, seed_fn):
    """seed_fn(conn) çalışır sadece db dosyası ilk kez oluşturulurken."""
    os.makedirs(DATA_DIR, exist_ok=True)
    fresh = not os.path.exists(db_path(name))
    conn = get_conn(name)
    if fresh:
        seed_fn(conn)
        conn.commit()
    conn.close()
