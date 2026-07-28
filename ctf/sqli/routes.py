from flask import Blueprint, abort, render_template, request

from core.db import get_conn
from core.flags import check_flag, is_solved
from core.registry import get_challenge
from .seed import DB_NAME

bp = Blueprint("sqli_ctf", __name__, url_prefix="/ctf/sqli")


def _run(query):
    conn = get_conn(DB_NAME)
    try:
        rows = conn.execute(query).fetchall()
        return [dict(r) for r in rows], None
    except Exception as exc:
        return None, str(exc)
    finally:
        conn.close()


@bp.route("/<challenge_id>", methods=["GET", "POST"])
def challenge(challenge_id):
    ch = get_challenge(challenge_id)
    if not ch or ch["topic"] != "SQLi":
        abort(404)

    ctx = {
        "ch": ch,
        "solved": is_solved(challenge_id),
        "query": None,
        "rows": None,
        "error": None,
        "message": None,
        "probe": None,
        "revealed_flag": None,
    }

    if request.method == "POST":
        action = request.form.get("action")

        if action == "submit_flag":
            submitted = request.form.get("flag", "")
            if check_flag(challenge_id, submitted):
                ctx["message"] = ("ok", "Doğru flag! Challenge çözüldü.")
                ctx["solved"] = True
            else:
                ctx["message"] = ("err", "Yanlış flag.")

        elif action == "login" and challenge_id == "sqli-01":
            u = request.form.get("username", "")
            p = request.form.get("password", "")
            query = (
                f"SELECT username, role FROM ctf_users "
                f"WHERE username='{u}' AND password='{p}'"
            )
            ctx["query"] = query
            rows, err = _run(query)
            ctx["error"] = err
            if rows:
                ctx["rows"] = rows
                ctx["revealed_flag"] = ch["flag"]
                ctx["message"] = ("ok", "Giriş atlatıldı! Flag açığa çıktı.")
            elif not err:
                ctx["message"] = ("err", "Giriş başarısız.")

        elif action == "search" and challenge_id == "sqli-02":
            q = request.form.get("q", "")
            query = (
                f"SELECT name, description FROM products "
                f"WHERE name LIKE '%{q}%'"
            )
            ctx["query"] = query
            rows, err = _run(query)
            ctx["error"] = err
            ctx["rows"] = rows if rows is not None else []

        elif action == "probe" and challenge_id == "sqli-03":
            q = request.form.get("q", "")
            query = f"SELECT id FROM members WHERE username='{q}'"
            ctx["query"] = query
            rows, err = _run(query)
            ctx["error"] = err
            ctx["probe"] = "TRUE (kayıt var)" if rows else "FALSE (kayıt yok)"

        elif action == "verify" and challenge_id == "sqli-03":
            guess = request.form.get("password", "")
            rows, _ = _run("SELECT password FROM members WHERE username='admin'")
            real = rows[0]["password"] if rows else None
            if guess and guess == real:
                ctx["revealed_flag"] = ch["flag"]
                ctx["message"] = ("ok", "Parola doğru! Flag açığa çıktı.")
            else:
                ctx["message"] = ("err", "Parola yanlış.")

    return render_template("ctf/sqli/challenge.html", **ctx)
