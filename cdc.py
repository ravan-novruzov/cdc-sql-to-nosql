import time
import os
import mysql.connector
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

# =========================
# CONFIG
# =========================
MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "cdc_db"),
    "autocommit": False
}

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB_NAME = "cdc_logs"
MONGO_COLLECTION_NAME = "changes"

POLL_SECONDS = 3


# =========================
# DB CONNECTIONS
# =========================
mysql_conn = mysql.connector.connect(**MYSQL_CONFIG)
mysql_cursor = mysql_conn.cursor(dictionary=True)

mongo_client = MongoClient(MONGO_URI)
mongo_db = mongo_client[MONGO_DB_NAME]
mongo_collection = mongo_db[MONGO_COLLECTION_NAME]

print("CDC uygulaması çalışıyor... (MySQL -> MongoDB) [Orders_log + Customers_log]")


# =========================
# HELPERS
# =========================
def fetch_new_orders_logs():
    query = """
        SELECT log_id, operation, table_name, order_id, customer_id,
               product, amount, status, changed_at
        FROM Orders_log
        WHERE transferred = 0
        ORDER BY log_id ASC
    """
    mysql_cursor.execute(query)
    return mysql_cursor.fetchall()


def fetch_new_customers_logs():
    query = """
        SELECT log_id, operation, table_name, customer_id,
               name, email, changed_at
        FROM Customers_log
        WHERE transferred = 0
        ORDER BY log_id ASC
    """
    mysql_cursor.execute(query)
    return mysql_cursor.fetchall()


def mark_transferred(table_name, log_id):
    update_query = f"UPDATE {table_name} SET transferred = 1 WHERE log_id = %s"
    mysql_cursor.execute(update_query, (log_id,))


def to_iso(dt):
    return dt.isoformat() if dt else None


# =========================
# TRANSFER
# =========================
def transfer_orders():
    logs = fetch_new_orders_logs()
    if not logs:
        return 0

    transferred_count = 0

    for log in logs:
        doc = {
            "operation": log["operation"],
            "table": log["table_name"],
            "order_id": log["order_id"],
            "customer_id": log["customer_id"],
            "product": log["product"],
            "amount": float(log["amount"]) if log["amount"] is not None else None,
            "status": log["status"],
            "changed_at": to_iso(log["changed_at"])
        }

        mongo_collection.insert_one(doc)
        mark_transferred("Orders_log", log["log_id"])
        transferred_count += 1

    return transferred_count


def transfer_customers():
    logs = fetch_new_customers_logs()
    if not logs:
        return 0

    transferred_count = 0

    for log in logs:
        doc = {
            "operation": log["operation"],
            "table": log["table_name"],
            "customer_id": log["customer_id"],
            "name": log["name"],
            "email": log["email"],
            "changed_at": to_iso(log["changed_at"])
        }

        mongo_collection.insert_one(doc)
        mark_transferred("Customers_log", log["log_id"])
        transferred_count += 1

    return transferred_count


# =========================
# MAIN LOOP
# =========================
if __name__ == "__main__":
    try:
        while True:
            try:
                o = transfer_orders()
                c = transfer_customers()

                if o == 0 and c == 0:
                    print("Yeni log kaydı yok.")
                    mysql_conn.rollback()
                else:
                    mysql_conn.commit()
                    print(f"Aktarıldı → Orders={o}, Customers={c}")

            except Exception as e:
                # Hata olursa hem MySQL flag güncellemelerini geri al, hem log bas
                mysql_conn.rollback()
                print(f"HATA: {e}")

            time.sleep(POLL_SECONDS)

    except KeyboardInterrupt:
        print("CDC uygulaması durduruldu.")

    finally:
        try:
            mysql_cursor.close()
        except Exception:
            pass
        try:
            mysql_conn.close()
        except Exception:
            pass
        try:
            mongo_client.close()
        except Exception:
            pass
