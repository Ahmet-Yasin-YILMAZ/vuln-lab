import re

from flask import Blueprint, abort, render_template, request

from core.db import get_conn
from .seed import DB_NAME

bp = Blueprint("sqli_lab", __name__, url_prefix="/lab/sqli")

LEVELS = ("low", "medium", "high", "impossible")

LEVEL_INFO = {
    "low": "Girdi hiçbir filtreden geçmeden sorguya gömülüyor.",
    "medium": "Blacklist: yorum işaretleri (--, #, /*, */) girdiden siliniyor.",
    "high": "WAF: boşluk, -- ve or/and/union/select kelimeleri reddedilir.",
    "impossible": "Parametreli sorgu: girdi veri olarak bağlanır, atlatılamaz.",
}

# Her seviyenin sunucu tarafındaki gerçek işleme mantığı (View Source için).
LEVEL_SOURCE = {
    "low": r"""# LOW — filtre yok
query = ("SELECT id, username, role FROM users "
         f"WHERE username='{username}' AND password='{password}'")
row = conn.execute(query).fetchone()""",
    "medium": r"""# MEDIUM — yorum işaretleri silinir (zayıf blacklist)
for marker in ("--", "#", "/*", "*/"):
    username = username.replace(marker, "")
    password = password.replace(marker, "")
query = ("SELECT id, username, role FROM users "
         f"WHERE username='{username}' AND password='{password}'")
row = conn.execute(query).fetchone()""",
    "high": r"""# HIGH — WAF: boşluk, -- ve or/and/union/select reddedilir
WAF = re.compile(r"(--)|(\bor\b)|(\band\b)|(\bunion\b)|(\bselect\b)|[ \t]", re.I)
if WAF.search(username) or WAF.search(password):
    return "WAF isteği engelledi."
# Filtreye takılmazsa girdi yine gömülür — asıl açık burada.
query = ("SELECT id, username, role FROM users "
         f"WHERE username='{username}' AND password='{password}'")
row = conn.execute(query).fetchone()""",
    "impossible": r"""# IMPOSSIBLE — parametreli sorgu (güvenli)
query = "SELECT id, username, role FROM users WHERE username = ? AND password = ?"
row = conn.execute(query, (username, password)).fetchone()""",
}

# HIGH seviyesindeki WAF: bu kalıplardan biri girdide varsa istek reddedilir.
WAF = re.compile(r"(--)|(\bor\b)|(\band\b)|(\bunion\b)|(\bselect\b)|[ \t]", re.IGNORECASE)

# MEDIUM seviyesinde girdiden silinen yorum dizileri.
COMMENT_MARKERS = ("--", "#", "/*", "*/")


def _strip_comments(value):
    for marker in COMMENT_MARKERS:
        value = value.replace(marker, "")
    return value


@bp.route("/<level>", methods=["GET", "POST"])
def level(level):
    if level not in LEVELS:
        abort(404)

    query = None
    result = None
    message = None

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        run = True
        parametrized = False
        u, p = username, password

        if level == "medium":
            # Zayıf blacklist: yorum işaretlerini silmek SQLi'yi durdurmaz.
            u, p = _strip_comments(username), _strip_comments(password)
        elif level == "high":
            if WAF.search(username) or WAF.search(password):
                run = False
                message = ("err", "WAF isteği engelledi: yasaklı bir kalıp içeriyor.")
        elif level == "impossible":
            # Güvenli: değerler parametre olarak bağlanır.
            parametrized = True

        if run:
            conn = get_conn(DB_NAME)
            try:
                if parametrized:
                    query = "SELECT id, username, role FROM users WHERE username = ? AND password = ?"
                    row = conn.execute(query, (username, password)).fetchone()
                else:
                    # Zafiyetli: girdi doğrudan sorgu metnine gömülüyor.
                    query = (
                        "SELECT id, username, role FROM users "
                        f"WHERE username='{u}' AND password='{p}'"
                    )
                    row = conn.execute(query).fetchone()
            except Exception as exc:
                row = None
                message = ("err", f"SQL hatası: {exc}")
            finally:
                conn.close()

            if row:
                result = dict(row)
                tag = " (admin!)" if result["role"] == "admin" else ""
                message = ("ok", f"Giriş başarılı: {result['username']}{tag}")
            elif message is None:
                message = ("err", "Giriş başarısız: eşleşen kullanıcı yok.")

    return render_template(
        "lab/sqli/level.html",
        level=level,
        levels=LEVELS,
        info=LEVEL_INFO[level],
        source=LEVEL_SOURCE[level],
        query=query,
        result=result,
        message=message,
    )
