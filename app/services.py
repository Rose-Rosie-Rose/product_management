import pymysql
from fastapi import HTTPException

from app.crud import (
    db_create_product,
    db_decrease_stock,
    db_delete_product,
    db_get_product,
    db_increase_stock,
    db_update_price,
)
from app.schemas import ProductCreate


def get_product_or_404(product_id: int) -> dict:
    product = db_get_product(product_id)

    if product is None:
        raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")

    return product


# 재고 0일 때만 상품을 삭제하는 함수
def delete_product(product_id: int) -> None:
    product = get_product_or_404(product_id)

    if product["stock"] > 0:
        raise HTTPException(
            status_code=400,
            detail="재고가 남아 있는 상품은 삭제할 수 없습니다.",
        )

    db_delete_product(product_id)


def change_price(product_id: int, price: int) -> None:
    product = get_product_or_404(product_id)

    if product["price"] == price:
        raise HTTPException(status_code=400, detail="현재 가격과 같습니다.")

    db_update_price(product_id, price)


# 상품 등록 함수
def create_product(data: ProductCreate) -> int:
    try:
        return db_create_product(data.code, data.name, data.price, data.stock)
    except pymysql.err.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="이미 등록된 상품 코드입니다.",
        )


def stock_in(product_id: int, quantity: int) -> None:
    get_product_or_404(product_id)
    db_increase_stock(product_id, quantity)


def stock_out(product_id: int, quantity: int) -> None:
    product = get_product_or_404(product_id)

    count = db_decrease_stock(product_id, quantity)
    if count == 0:
        raise HTTPException(
            status_code=400,
            detail=f"재고가 부족합니다. (현재 재고: {product['stock']}개)",
        )
