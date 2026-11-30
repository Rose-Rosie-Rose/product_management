from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI


app = FastAPI(title="")
app.mount("/static", StaticFiles(directory="static"), name="static")
