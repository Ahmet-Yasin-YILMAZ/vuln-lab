"""Acme Corp — CTF hedef sitesi.

Tek bir sahte şirket sitesi gibi görünür; içindeki 3 zafiyet üç flag'i verir:
  - /ctf/login    -> auth bypass  (sqli-01)
  - /ctf/products -> UNION leak    (sqli-02)
  - /ctf/members  -> blind boolean (sqli-03)
"""
from flask import Blueprint, render_template, request

from core.db import get_conn
from core.flags import check_flag, mark_solved
from core.registry import get_challenge
from .seed import DB_NAME

bp = Blueprint("target", __name__, url_prefix="/ctf")

# Ana sayfadaki görev/durum panosu için.
AREAS = [
    {"id": "sqli-01", "title": "Müşteri Girişi", "endpoint": "target.login",
     "hint": "Giriş formunu SQLi ile atlat."},
    {"id": "sqli-02", "title": "Ürün Kataloğu", "endpoint": "target.products",
     "hint": "Arama kutusu UNION'a açık."},
    {"id": "sqli-03", "title": "Üye Doğrulama", "endpoint": "target.members",
     "hint": "Blind SQLi ile parolayı çıkar."},
]


def _run(query):
    conn = get_conn(DB_NAME)
    try:
        rows = conn.execute(query).fetchall()
        return [dict(r) for r in rows], None
    except Exception as exc:
        return None, str(exc)
    finally:
        conn.close()


def _flag_submit(cid, form):
    if check_flag(cid, form.get("flag", "")):
        return ("ok", "Bayrak doğru! Görev tamamlandı.")
    return ("err", "Yanlış bayrak.")


@bp.route("/")
def home():
    return render_template("target/home.html", areas=AREAS)


@bp.route("/login", methods=["GET", "POST"])
def login():
    ctx = {"query": None, "rows": None, "error": None, "message": None,
           "revealed_flag": None, "cid": "sqli-01"}
    if request.method == "POST":
        if request.form.get("action") == "submit_flag":
            ctx["message"] = _flag_submit("sqli-01", request.form)
        else:
            u = request.form.get("username", "")
            p = request.form.get("password", "")
            query = ("SELECT username, role FROM ctf_users "
                     f"WHERE username='{u}' AND password='{p}'")
            ctx["query"] = query
            rows, err = _run(query)
            ctx["error"] = err
            if rows:
                ctx["rows"] = rows
                ctx["revealed_flag"] = get_challenge("sqli-01")["flag"]
                mark_solved("sqli-01")
                ctx["message"] = ("ok", f"Hoş geldiniz, {rows[0]['username']}! "
                                        "Yetkisiz giriş başarılı.")
            elif not err:
                ctx["message"] = ("err", "Giriş başarısız.")
    return render_template("target/login.html", **ctx)


@bp.route("/products", methods=["GET", "POST"])
def products():
    ctx = {"query": None, "rows": None, "error": None, "message": None,
           "cid": "sqli-02"}
    if request.method == "POST" and request.form.get("action") == "submit_flag":
        ctx["message"] = _flag_submit("sqli-02", request.form)
        ctx["rows"], _ = _run("SELECT name, description FROM products")
    else:
        q = request.form.get("q", "")
        query = ("SELECT name, description FROM products "
                 f"WHERE name LIKE '%{q}%'")
        if request.method == "POST":
            ctx["query"] = query
        rows, err = _run(query)
        ctx["error"] = err
        ctx["rows"] = rows if rows is not None else []
    return render_template("target/products.html", **ctx)


@bp.route("/members", methods=["GET", "POST"])
def members():
    ctx = {"query": None, "probe": None, "error": None, "message": None,
           "revealed_flag": None, "cid": "sqli-03"}
    if request.method == "POST":
        action = request.form.get("action")
        if action == "submit_flag":
            ctx["message"] = _flag_submit("sqli-03", request.form)
        elif action == "verify":
            guess = request.form.get("password", "")
            rows, _ = _run("SELECT password FROM members WHERE username='admin'")
            real = rows[0]["password"] if rows else None
            if guess and guess == real:
                ctx["revealed_flag"] = get_challenge("sqli-03")["flag"]
                mark_solved("sqli-03")
                ctx["message"] = ("ok", "Parola doğru! Bayrak açığa çıktı.")
            else:
                ctx["message"] = ("err", "Parola yanlış.")
        else:  # probe
            q = request.form.get("q", "")
            query = f"SELECT id FROM members WHERE username='{q}'"
            ctx["query"] = query
            rows, err = _run(query)
            ctx["error"] = err
            ctx["probe"] = "VAR (kayıt bulundu)" if rows else "YOK (kayıt yok)"
    return render_template("target/members.html", **ctx)
