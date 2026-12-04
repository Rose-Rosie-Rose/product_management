from app.database import get_connection

SELECT_COLUMNS = "id, code, name, price, stock, created_at, updated_at"


# 상품 조회 함수
def db_get_product(product_id: int):
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            f"SELECT {SELECT_COLUMNS} FROM product WHERE id = %s", (product_id,)
        )

        return cur.fetchone()


# 상품 목록과 검색 함수
def db_get_products(keyword: str = ""):
    like = f"%{keyword}%"

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(
            f"SELECT {SELECT_COLUMNS} FROM product "
            "WHERE name LIKE %s OR code LIKE %s "
            "ORDER BY id DESC",
            (like, like),
        )
        return cur.fetchall()


# 상품 등록 함수
def db_create_product(code: str, name: str, price: int, stock: int) -> int:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO product (code, name, price, stock) VALUES (%s, %s, %s, %s)",
                (code, name, price, stock),
            )
            product_id = cur.lastrowid

        conn.commit()
        return product_id


# 상품 가격 수정 함수
def db_update_price(product_id: int, price: int) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE product SET price = %s WHERE id = %s",
                (price, product_id),
            )
        conn.commit()


# 현재 재고에 입고량 더하는 함수
def db_increase_stock(product_id: int, quantity: int) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE product SET stock = stock + %s WHERE id = %s",
                (quantity, product_id),
            )
        conn.commit()


# 츨고 관련 함수
def db_decrease_stock(product_id: int, quantity: int) -> int:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE product SET stock = stock - %s WHERE id = %s AND stock >= %s",
                (quantity, product_id, quantity),
            )
            count = cur.rowcount
        conn.commit()
        return count


# 상품 삭제 함수
def db_delete_product(product_id: int) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM product WHERE id = %s",
                (product_id,),
            )
        conn.commit()
