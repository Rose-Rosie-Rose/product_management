from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI

from app.routers import products_api

app = FastAPI(title="")
app.include_router(products_api.router)
app.mount("/static", StaticFiles(directory="static"), name="static")
