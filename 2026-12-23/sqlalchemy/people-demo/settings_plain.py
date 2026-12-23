# settings_plain.py
import os

db_driver = os.getenv("DB_DRIVER", "sqlite+aiosqlite")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_name = os.getenv("DB_NAME", "people.db")

port = int(db_port) if db_port else None

print(db_driver, db_host, port, db_name)
