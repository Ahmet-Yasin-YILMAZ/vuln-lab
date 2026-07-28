import re

from flask import Blueprint, abort, render_template, request

from core.db import get_conn
from .seed import DB_NAME

bp = Blueprint("sqli_lab", __name__, url_prefix="/lab/sqli")

LEVELS = ("low", "medium", "high")

# HIGH seviyedeki "WAF": bu kalıplar girdi içinde görülürse istek engellenir.
WAF = re.compile(r"(--)|(\bor\b)|(\bunion\b)|(\bselect\b)|(\band\b)|[ \t]", re.IGNORECASE)

LEVEL_INFO = {
    "low": "Girdi hiçbir filtreden geçmeden sorguya konuyor.",
    "medium": "Basit blacklist: girdideki boşluk karakterleri siliniyor.",
    "high": "Regex WAF: boşluk, -- yorumu ve or/and/union/select kelimeleri engelli.",
}


def _apply_filter(level, value):
    """(filtrelenmis_deger, engellendi_mi) döner."""
    if level == "low":
        return value, False
    if level == "medium":
        return value.replace(" ", "").replace("\t", "").replace("\n", ""), False
    if level == "high":
        if WAF.search(value):
            return value, True
        return value, False
    abort(404)


@bp.route("/<level>", methods=["GET", "POST"])
def level(level):
    if level not in LEVELS:
        abort(404)

    query = None
    result = None
    blocked = False
    message = None

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        u, b1 = _apply_filter(level, username)
        p, b2 = _apply_filter(level, password)
        blocked = b1 or b2

        if blocked:
            message = ("err", "WAF isteği engelledi: yasaklı bir kalıp içeriyor.")
        else:
            # Bilinçli olarak zafiyetli: girdi doğrudan sorguya gömülüyor.
            query = f"SELECT id, username, role FROM users WHERE username='{u}' AND password='{p}'"
            conn = get_conn(DB_NAME)
            try:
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
        query=query,
        result=result,
        message=message,
    )
