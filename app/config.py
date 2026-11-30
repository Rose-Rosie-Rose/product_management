# DB 접속 정보
import os
import pymysql
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.environ["DB_HOST"],
    "port": int(os.environ["DB_PORT"]),
    "password": os.environ["DB_USER"],
    "database": os.environ["DB_PASSWORD"],
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
}
