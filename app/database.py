# DB 연결, get_db 의존성, 테이블 생성
import pymysql

from app.config import DB_CONFIG


def get_connection():
    return pymysql.connect(**DB_CONFIG)


def get_db():
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


CREATE_PRODUCT_TABLE = """
    CREATE TABLE IF NOT EXISTS product (
        id INT AUTO_INCREMENT,
        code VARCHAR(7) NOT NULL,
        name VARCHAR(100) NOT NULL,
        price INT NOT NULL,
        stock INT NOT NULL DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

        CONSTRAINT pk_product PRIMARY KEY (id),
        CONSTRAINT unique_product UNIQUE (code)
    );
"""


def init_db():
    config = {k: v for k, v in DB_CONFIG.items() if k != "database"}

    with pymysql.connect(**config) as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} "
                "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        conn.commit()

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_PRODUCT_TABLE)
        conn.commit()
