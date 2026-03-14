# Midterm Web App

Bu proje `/hello` endpoint'i uzerinden PostgreSQL baglantisini test eden kucuk bir Flask uygulamasidir. Baglanti bilgileri Azure Key Vault'tan (veya yerel ortam degiskenlerinden) okunur.

## Hizli Baslangic (Yerel)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Yerel test icin ortam degiskenleri
export KEY_VAULT_URL="https://<keyvault-name>.vault.azure.net/"
export PGHOST="<host>"
export PGPORT="5432"
export PGDATABASE="<db>"
export PGUSER="<user>"
export PGPASSWORD="<password>"
# veya tek degisken:
# export DATABASE_URL="postgresql://user:pass@host:5432/db"

python app.py
```

Test:

```bash
curl http://localhost:8000/hello
```

## Secret Isimleri (Key Vault)

Uygulama su secret isimlerinden okur:

- `DATABASE_URL` (varsa tek DSN olarak kullanilir)
- veya ayri ayri: `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`

## Uretim Calistirma (App Service)

Uygulama `app:app` giris noktasini kullanir. App Service uzerinde Startup Command olarak sunu kullanabilirsiniz:

```bash
gunicorn --bind=0.0.0.0 --timeout 600 app:app
```

## Git-Flow Notlari

Bu proje Git-Flow yaklasimina gore calistirilacak:

```bash
# Varsayilan main dalini olustur

git checkout -b main

# develop dali

git checkout -b develop

# ozellik dali (ornek)

git checkout -b feature/hello-app
```

## Dokuman Takibi

`docs/` altinda komut ve kaynak listesi icin taslak dosyalar bulunur. Odev teslimi icin gerekli isimlendirmeleri tamamlayin.
