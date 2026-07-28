# vuln-lab

Eğitim amaçlı, **bilinçli olarak zafiyetli** bir web uygulaması. İki bölümden oluşur:

- **Lab Modülleri** — DVWA tarzı, aşamalı zorluk (LOW / MEDIUM / HIGH) ile öğrenme.
- **CTF Challenges** — her biri tek bir zafiyet sınıfına odaklı, bağımsız flag görevleri.

Hesap gerekmez; anonim çözülür. Faz 1 kapsamı: **SQL Injection**. Yapı, yeni modüllerin
(XSS, IDOR, Command Injection, CSRF) kolayca eklenebileceği şekilde tasarlandı.

---

## ⚠️ UYARI

**SADECE İZOLE / LAB ORTAMINDA ÇALIŞTIRIN, İNTERNETE AÇIK SUNUCUDA DEĞİL.**

Uygulama bilerek güvensizdir (SQL injection vb.). Container yalnızca `127.0.0.1`'e
bind edilir. Herkese açık bir makinede veya üretim ağında **çalıştırmayın**.

---

## Kurulum

### Docker (önerilen)

```bash
docker-compose up --build
```

Tarayıcıdan: <http://127.0.0.1:5000>

### Yerel (Python)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Veritabanları ilk açılışta otomatik seed edilir (`data/` dizini).

---

## Endpoint Listesi

| Bölüm | URL | Açıklama |
|------|-----|----------|
| Ana sayfa | `/` | Dashboard — modüller + CTF kartları |
| CTF listesi | `/ctf` | Konuya göre tüm challenge'lar |
| SQLi Lab | `/lab/sqli/low` | Filtresiz login |
| SQLi Lab | `/lab/sqli/medium` | Boşlukları silen blacklist |
| SQLi Lab | `/lab/sqli/high` | Regex WAF filtresi |
| SQLi CTF | `/ctf/sqli/sqli-01` | Auth bypass (target) |
| SQLi CTF | `/ctf/sqli/sqli-02` | UNION-based leak (flag) |
| SQLi CTF | `/ctf/sqli/sqli-03` | Blind boolean (flag) |

---

## Write-up (çözüm adımları)

### Lab — SQLi

- **LOW** — Girdi hiç filtrelenmez.
  Kullanıcı adı: `' OR '1'='1' -- `

- **MEDIUM** — Girdideki boşluklar silinir; boşluksuz yük gerekir.
  Kullanıcı adı: `admin'--`

- **HIGH** — Boşluk, `--` ve `or/and/union/select` engellidir. Sorguyu blok
  yorumuyla kesip devamını iptal et.
  Kullanıcı adı: `admin'/*`

### CTF — SQLi

- **sqli-01 (Kapıyı Aç)** — Login'i atlat:
  Kullanıcı adı: `administrator'--` → flag ekranda görünür.

- **sqli-02 (Gizli Kasa)** — UNION ile gizli tabloyu oku:
  Arama: `zzz%' UNION SELECT flag, 'x' FROM secret_vault -- `

- **sqli-03 (Karanlıkta Sızma)** — Blind boolean ile admin parolasını karakter
  karakter çıkar, ardından "Parolayı Doğrula" kutusuna gir:
  `admin' AND substr(password,1,1)='h` → TRUE/FALSE cevabına göre ilerle.

---

## Yapı

```
app.py              # Flask app factory, blueprint kayıtları
core/               # registry, db, flag doğrulama
modules/<topic>/    # aşamalı lab modülleri
ctf/<topic>/        # konuya özel CTF challenge'ları
templates/ static/  # arayüz
```

Yeni bir zafiyet konusu eklemek: `modules/<topic>/` + `ctf/<topic>/` blueprint'lerini
yaz, `app.py`'de register et, `core/registry.py`'ye kaydını ekle. Dashboard otomatik toplar.

---

Bu proje eğitim amaçlıdır; gerçek sistemlere yetkisiz erişim için kullanılamaz.
