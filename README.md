# vuln-lab

Eğitim amaçlı, **bilinçli olarak zafiyetli** bir web uygulaması. İki bölümden oluşur:

- **Lab Modülleri** — DVWA tarzı, aşamalı zorluk (LOW / MEDIUM / HIGH / IMPOSSIBLE) ile öğrenme.
- **CTF** — "Acme Corp" adlı sahte bir hedef sitesi; içinde 3 SQLi açığı ve 3 flag. Yeni sekmede açılır.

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

Port 5000 doluysa (macOS'ta AirPlay kullanabilir) farklı port ver: `PORT=5001 python app.py`.
Veritabanları ilk açılışta otomatik seed edilir (`data/` dizini).

---

## Endpoint Listesi

| Bölüm | URL | Açıklama |
|------|-----|----------|
| Ana sayfa | `/` | Lab modülleri + CTF hedef sitesine giriş |
| CTF sitesi | `/ctf/` | "Acme Corp" hedef sitesi — ana sayfa + görevler |
| SQLi Lab | `/lab/sqli/low` | Filtresiz login |
| SQLi Lab | `/lab/sqli/medium` | Yorum işaretlerini silen blacklist |
| SQLi Lab | `/lab/sqli/high` | Regex WAF (boşluk + yorum + anahtar kelime) |
| SQLi Lab | `/lab/sqli/impossible` | Parametreli sorgu — güvenli referans |
| CTF | `/ctf/login` | Müşteri girişi — auth bypass |
| CTF | `/ctf/products` | Ürün arama — UNION leak |
| CTF | `/ctf/members` | Üye doğrulama — blind boolean |

Her lab seviyesinde, isteğe bağlı açılan **İpucu** ve **Kaynak kodu (sunucu tarafı)**
kutuları bulunur; önce kendin dene, takılınca aç.

---

## Write-up (çözüm adımları)

### Lab — SQLi

- **LOW** — Girdi hiç filtrelenmez, doğrudan sorguya gömülür.
  Kullanıcı adı: `' OR '1'='1' -- `

- **MEDIUM** — Yorum işaretleri (`--`, `#`, `/*`, `*/`) girdiden silinir; bu yüzden
  yorum tabanlı yükler kırılır. Yorum kullanmadan, hem kullanıcı adına **hem de**
  parolaya: `' OR '1'='1`

- **HIGH** — Boşluk, `--` ve `or/and/union/select` kelimeleri WAF tarafından reddedilir.
  Anahtar kelime ve yorum kullanmadan, sorguyu blok yorumla kesip devamını iptal et.
  Kullanıcı adı: `admin'/*`

- **IMPOSSIBLE** — Parametreli sorgu kullanır; hiçbir enjeksiyonla atlatılamaz.
  Yalnızca geçerli kimlik bilgisi çalışır. Bu seviye "doğru çözüm" referansıdır —
  kaynak kodunu diğer seviyelerle karşılaştırarak neden güvenli olduğunu gör.

### CTF — Acme Corp hedef sitesi (`/ctf/`, yeni sekmede açılır)

- **Müşteri Girişi** (`/ctf/login`) — Login'i atlat:
  Kullanıcı adı: `administrator'--` → flag açığa çıkar.

- **Ürün Kataloğu** (`/ctf/products`) — UNION ile gizli tabloyu oku:
  Arama: `zzz%' UNION SELECT flag, 'x' FROM secret_vault -- `

- **Üye Doğrulama** (`/ctf/members`) — Blind boolean ile admin parolasını karakter
  karakter çıkar, ardından "Parolayı doğrula" kutusuna gir:
  `admin' AND substr(password,1,1)='h` → VAR/YOK cevabına göre ilerle.

Her bölümde flag açığa çıkınca "Bayrağı doğrula" kutusuna girip görevi ✓ işaretleyebilirsin
(hesap yok, puan yok — session tabanlı takip).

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
