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
        "desc": "Login ekranını hedef alan SQL Injection alıştırması. "
                "Zorluk arttıkça sorgu ve filtreler sertleşir.",
        "levels": ["low", "medium", "high", "impossible"],
        "endpoint": "sqli_lab.level",
    },
]

# --- CTF: "Acme Corp" hedef sitesindeki 3 zafiyet/flag ---
# kind: "flag"  -> zafiyeti exploit et, DB'den flag'i çıkar
#       "target"-> bir hedefe ulaş (ör. admin login), flag açığa çıkar
CTF_CHALLENGES = [
    {
        "id": "sqli-01",
        "topic": "SQLi",
        "title": "Kapıyı Aç",
        "kind": "target",
        "desc": "Müşteri giriş formunu SQL injection ile atlatıp admin olarak gir.",
        "flag": "flag{sqli_auth_bypass_101}",
    },
    {
        "id": "sqli-02",
        "topic": "SQLi",
        "title": "Gizli Kasa",
        "kind": "flag",
        "desc": "Ürün arama kutusu UNION tabanlı SQLi'ye açık. Gizli tablodaki flag'i çıkar.",
        "flag": "flag{un10n_s3lect_l3ak}",
    },
    {
        "id": "sqli-03",
        "topic": "SQLi",
        "title": "Karanlıkta Sızma",
        "kind": "flag",
        "desc": "Üye doğrulama sadece 'var/yok' der. Blind SQLi ile admin parolasını çıkar.",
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
