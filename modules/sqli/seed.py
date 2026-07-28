from core.db import ensure_seeded

DB_NAME = "sqli_lab"


def _seed(conn):
    conn.execute(
        "CREATE TABLE users ("
        "id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)"
    )
    conn.executemany(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        [
            ("admin", "s3cr3t_admin_pw", "admin"),
            ("alice", "alice123", "user"),
            ("bob", "bobpass", "user"),
        ],
    )


def init_db():
    ensure_seeded(DB_NAME, _seed)
