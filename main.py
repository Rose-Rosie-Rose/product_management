from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import init_db
from app.routers import products_api, products_pages


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="상품 재고 관리", lifespan=lifespan)
app.include_router(products_api.router)
app.include_router(products_pages.router)
app.mount("/static", StaticFiles(directory="static"), name="static")
