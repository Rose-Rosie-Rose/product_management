from fastapi import APIRouter

from app.crud import db_get_product, db_get_products
from app.schemas import PriceUpdate, ProductCreate, ProductOut, StockChange
from app.services import (
    change_price,
    create_product,
    delete_product,
    get_product_or_404,
    stock_in,
    stock_out,
)

router = APIRouter()


@router.get("/api/products/{product_id}", response_model=ProductOut)
def api_get_product(product_id: int):
    return get_product_or_404(product_id)


@router.get("/api/products", response_model=list[ProductOut])
def api_get_products(q: str = ""):
    return db_get_products(q)


@router.post("/api/products", response_model=ProductOut, status_code=201)
def api_create_product(body: ProductCreate):
    new_id = create_product(body)
    return db_get_product(new_id)


@router.put("/api/products/{product_id}/price", response_model=ProductOut)
def api_change_price(product_id: int, body: PriceUpdate):
    change_price(product_id, body.price)
    return db_get_product(product_id)


@router.post("/api/products/{product_id}/stock-in", response_model=ProductOut)
def api_stock_in(product_id: int, body: StockChange):
    stock_in(product_id, body.quantity)
    return db_get_product(product_id)


@router.post("/api/products/{product_id}/stock-out", response_model=ProductOut)
def api_stock_out(product_id: int, body: StockChange):
    stock_out(product_id, body.quantity)
    return db_get_product(product_id)


@router.delete("/api/products/{product_id}")
def api_delete_product(product_id: int):
    delete_product(product_id)
    return {"message": "상품이 삭제되었습니다."}
