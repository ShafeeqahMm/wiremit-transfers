import psycopg
from fastapi import FastAPI, HTTPException

from app.db import connect

app = FastAPI()


@app.get("/health")
def health(): 
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="database unreachable")
    return {"status": "ok"}