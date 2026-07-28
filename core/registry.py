"""Merkezi kayıt. Yeni bir zafiyet konusu eklemek için:
  1. modules/<topic>/ ve ctf/<topic>/ blueprint'lerini yaz
  2. app.py içinde blueprint'i register et
  3. Buraya LAB_MODULES / CTF_CHALLENGES kaydını ekle
Dashboard ve CTF listesi bu listeleri okuyarak kartları üretir.
"""

# --- Aşamalı öğrenme modülleri (DVWA tarzı) ---
LAB_MODULES = [
    {
        "slug": "sqli",
        "title": "SQL Injection",
        "topic": "SQLi",
        "desc": "Parametrize edilmemiş SQL sorguları üzerinden login bypass. "
                "Üç seviye: filtresiz, blacklist, regex WAF.",
        "levels": ["low", "medium", "high"],
        "endpoint": "sqli_lab.level",
    },
]

# --- Konuya özel bağımsız CTF challenge'ları ---
# kind: "flag"  -> zafiyeti exploit et, DB'den flag'i çıkar
#       "target"-> bir hedefe ulaş (ör. admin login), flag açığa çıkar
CTF_CHALLENGES = [
    {
        "id": "sqli-01",
        "topic": "SQLi",
        "title": "Kapıyı Aç",
        "kind": "target",
        "points": 100,
        "desc": "Login formunu SQL injection ile atlatıp admin olarak giriş yap. "
                "Başardığında flag ekranda görünecek.",
        "endpoint": "sqli_ctf.challenge",
        "flag": "flag{sqli_auth_bypass_101}",
    },
    {
        "id": "sqli-02",
        "topic": "SQLi",
        "title": "Gizli Kasa",
        "kind": "flag",
        "points": 200,
        "desc": "Arama kutusu UNION tabanlı SQLi'ye açık. Veritabanındaki gizli "
                "tabloyu bulup içindeki flag'i çıkar.",
        "endpoint": "sqli_ctf.challenge",
        "flag": "flag{un10n_s3lect_l3ak}",
    },
    {
        "id": "sqli-03",
        "topic": "SQLi",
        "title": "Karanlıkta Sızma",
        "kind": "flag",
        "points": 300,
        "desc": "Bu endpoint sadece 'var/yok' cevabı veriyor. Blind boolean-based "
                "SQLi ile admin parolasını karakter karakter çıkar, sonra doğrula.",
        "endpoint": "sqli_ctf.challenge",
        "flag": "flag{bl1nd_but_n0t_s1lent}",
    },
]

_CTF_BY_ID = {c["id"]: c for c in CTF_CHALLENGES}


def get_challenge(challenge_id):
    return _CTF_BY_ID.get(challenge_id)


def challenges_by_topic():
    grouped = {}
    for c in CTF_CHALLENGES:
        grouped.setdefault(c["topic"], []).append(c)
    return grouped
