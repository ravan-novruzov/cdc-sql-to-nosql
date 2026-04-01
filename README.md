# Change Data Capture (CDC) - SQL'den NoSQL'e Veri Aktarimi

MySQL veritabanindaki tablolarda yapilan INSERT, UPDATE ve DELETE islemlerini trigger + polling yontemiyle yakalayip MongoDB'ye aktaran bir CDC uygulamasi.

## Mimari

```
MySQL (Customers, Orders)
    |
    v  (Trigger)
MySQL (Orders_log, Customers_log)
    |
    v  (Polling - 3 saniye)
Python CDC Uygulamasi (cdc.py)
    |
    v
MongoDB (cdc_logs.changes)
```

## Teknolojiler

- **SQL DB:** MySQL
- **NoSQL DB:** MongoDB
- **Dil:** Python
- **Kutuphaneler:** mysql-connector-python, pymongo, python-dotenv

## Kurulum

### 1. Gereksinimler

```bash
pip install -r requirements.txt
```

### 2. MySQL Tablolari ve Trigger'lar

```bash
mysql -u root -p < schema.sql
```

### 3. Ortam Degiskenleri

`.env.example` dosyasini `.env` olarak kopyalayip kendi bilgilerinizi girin:

```bash
cp .env.example .env
```

### 4. Calistirma

```bash
python cdc.py
```

Uygulama 3 saniyede bir MySQL log tablolarini kontrol eder ve yeni kayitlari MongoDB'ye aktarir.

## Dosya Yapisi

```
├── cdc.py            # Ana CDC uygulamasi (polling + transfer)
├── schema.sql        # MySQL tablo ve trigger tanimlari
├── list_dbs.py       # MongoDB veritabani listeleme (test)
├── mongo_db.py       # MongoDB baglanti testi
├── requirements.txt  # Python bagimliklar
├── .env.example      # Ortam degiskenleri sablonu
└── .gitignore
```

## Raporlama Sorgulari (MongoDB)

```javascript
// Son 10 degisiklik
db.changes.find().sort({ changed_at: -1 }).limit(10)

// En cok degisiklik yapilan musteri
db.changes.aggregate([
  { $group: { _id: "$customer_id", count: { $sum: 1 } } },
  { $sort: { count: -1 } },
  { $limit: 1 }
])

// Hangi tablo daha cok guncellenmis
db.changes.aggregate([
  { $group: { _id: "$table", count: { $sum: 1 } } },
  { $sort: { count: -1 } }
])
```
