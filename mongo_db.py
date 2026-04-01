from pymongo import MongoClient

# MongoDB'ye bağlan
client = MongoClient("mongodb://localhost:27017/")

# cdc_logs isimli veritabanı ve changes 
db = client["cdc_logs"]
collection = db["changes"]

# Test dokümanı
doc = {"test": "merhaba", "kaynak": "mongo_test.py"}

result = collection.insert_one(doc)
print("MongoDB'ye test dokümanı eklendi. _id:", result.inserted_id)
