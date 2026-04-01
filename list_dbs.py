from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

print("Python'ın gördüğü veritabanları:")
for name in client.list_database_names():
    print("-", name)

db = client["cdc_logs"]
print("\ncdc_logs içindeki koleksiyonlar:")
print(db.list_collection_names())
