from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from app.crud import db_get_products
from app.schemas import PriceUpdate, ProductCreate, StockChange
from app.services import (
    change_price,
    create_product,
    delete_product,
    get_product_or_404,
    stock_in,
    stock_out,
)

router = APIRouter()
templates = Jinja2Templates(directory="templates")

LOW_STOCK = 10

MESSAGES = {
    "created": "상품이 등록되었습니다.",
    "deleted": "상품이 삭제되었습니다.",
    "price": "가격이 변경되었습니다.",
    "stock_in": "입고 처리되었습니다.",
    "stock_out": "출고 처리되었습니다.",
}

FIELD_ERRORS = {
    "code": "상품 코드는 KB-0001 형식(영문 대문자 2자-숫자 4자리)으로 입력하세요.",
    "name": "상품명은 1~100자로 입력하세요.",
    "price": "가격은 0 ~ 10,000,000 사이 숫자로 입력하세요.",
    "stock": "재고는 0 ~ 100,000 사이 숫자로 입력하세요.",
    "quantity": "수량은 1 ~ 10,000 사이 숫자로 입력하세요.",
}


def format_won(value: int) -> str:
    return f"{value:,}원"


def stock_status(stock: int) -> str:
    if stock <= 0:
        return "품절"
    if stock < LOW_STOCK:
        return "부족"
    return "정상"


templates.env.filters["won"] = format_won
templates.env.filters["stock_status"] = stock_status


def validation_message(e: ValidationError) -> str:
    field = e.errors()[0]["loc"][0]
    return FIELD_ERRORS.get(field, "입력값을 확인하세요.")


@router.get("/")
def page_index(request: Request, q: str = "", msg: str = ""):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "products": db_get_products(q),
            "q": q,
            "msg": MESSAGES.get(msg, ""),
        },
    )


@router.get("/products/new")
def page_new_form(request: Request):
    return templates.TemplateResponse(
        request,
        "new.html",
        {"error": "", "form": {}},
    )


@router.post("/products/new")
def page_create(
    request: Request,
    code: str = Form(...),
    name: str = Form(...),
    price: str = Form(...),
    stock: str = Form("0"),
):
    form = {"code": code, "name": name, "price": price, "stock": stock}

    try:
        body = ProductCreate(code=code, name=name, price=price, stock=stock)
        create_product(body)
    except ValidationError as e:
        return templates.TemplateResponse(
            request,
            "new.html",
            {"error": validation_message(e), "form": form},
            status_code=400,
        )
    except HTTPException as e:
        return templates.TemplateResponse(
            request,
            "new.html",
            {"error": e.detail, "form": form},
            status_code=e.status_code,
        )

    return RedirectResponse("/?msg=created", status_code=303)


def render_detail(
    request: Request,
    product_id: int,
    msg: str = "",
    error: str = "",
    status_code: int = 200,
):
    product = get_product_or_404(product_id)
    return templates.TemplateResponse(
        request,
        "detail.html",
        {"product": product, "msg": msg, "error": error},
        status_code=status_code,
    )


@router.get("/products/{product_id}")
def page_detail(request: Request, product_id: int, msg: str = ""):
    return render_detail(request, product_id, msg=MESSAGES.get(msg, ""))


@router.post("/products/{product_id}/price")
def page_change_price(request: Request, product_id: int, price: str = Form(...)):
    try:
        body = PriceUpdate(price=price)
        change_price(product_id, body.price)
    except ValidationError as e:
        return render_detail(
            request, product_id, error=validation_message(e), status_code=400
        )
    except HTTPException as e:
        if e.status_code == 404:
            raise
        return render_detail(
            request, product_id, error=e.detail, status_code=e.status_code
        )

    return RedirectResponse(f"/products/{product_id}?msg=price", status_code=303)


@router.post("/products/{product_id}/stock-in")
def page_stock_in(request: Request, product_id: int, quantity: str = Form(...)):
    try:
        body = StockChange(quantity=quantity)
        stock_in(product_id, body.quantity)
    except ValidationError as e:
        return render_detail(
            request, product_id, error=validation_message(e), status_code=400
        )

    return RedirectResponse(f"/products/{product_id}?msg=stock_in", status_code=303)


@router.post("/products/{product_id}/stock-out")
def page_stock_out(request: Request, product_id: int, quantity: str = Form(...)):
    try:
        body = StockChange(quantity=quantity)
        stock_out(product_id, body.quantity)
    except ValidationError as e:
        return render_detail(
            request, product_id, error=validation_message(e), status_code=400
        )
    except HTTPException as e:
        if e.status_code == 404:
            raise
        return render_detail(
            request, product_id, error=e.detail, status_code=e.status_code
        )

    return RedirectResponse(f"/products/{product_id}?msg=stock_out", status_code=303)


@router.post("/products/{product_id}/delete")
def page_delete(request: Request, product_id: int):
    try:
        delete_product(product_id)
    except HTTPException as e:
        if e.status_code == 404:
            raise
        return render_detail(
            request, product_id, error=e.detail, status_code=e.status_code
        )

    return RedirectResponse("/?msg=deleted", status_code=303)
