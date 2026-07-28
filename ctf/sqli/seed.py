from core.db import ensure_seeded
from core.registry import get_challenge

DB_NAME = "sqli_ctf"


def _seed(conn):
    # CTF-1: auth bypass
    conn.execute(
        "CREATE TABLE ctf_users (id INTEGER PRIMARY KEY, username TEXT, "
        "password TEXT, role TEXT)"
    )
    conn.executemany(
        "INSERT INTO ctf_users (username, password, role) VALUES (?, ?, ?)",
        [
            ("administrator", "9f2b!Kx_LongUnguessable", "admin"),
            ("john", "hunter2", "user"),
        ],
    )

    # CTF-2: UNION-based leak. Gizli tablodaki flag çıkarılacak.
    conn.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, description TEXT)")
    conn.executemany(
        "INSERT INTO products (name, description) VALUES (?, ?)",
        [
            ("Kilit", "Çelik asma kilit"),
            ("Kasa", "Ateşe dayanıklı kasa"),
            ("Anahtar", "Yedek anahtar seti"),
        ],
    )
    conn.execute("CREATE TABLE secret_vault (id INTEGER PRIMARY KEY, flag TEXT)")
    conn.execute(
        "INSERT INTO secret_vault (flag) VALUES (?)",
        (get_challenge("sqli-02")["flag"],),
    )

    # CTF-3: blind boolean. Admin parolası çıkarılıp doğrulanacak.
    conn.execute("CREATE TABLE members (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    conn.execute(
        "INSERT INTO members (username, password) VALUES (?, ?)",
        ("admin", "h4ckme"),
    )


def init_db():
    ensure_seeded(DB_NAME, _seed)
