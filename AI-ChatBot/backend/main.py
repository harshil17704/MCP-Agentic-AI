from fastapi import FastAPI
from backend.app.database.base import init_db


app = FastAPI()


# Startup Events
@app.on_event("startup")
def on_startup():
    init_db()
