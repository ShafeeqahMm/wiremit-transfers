from decimal import Decimal
from typing import Literal

import psycopg
from fastapi import FastAPI, HTTPException, Path
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.db import connect
from app.fees import calculate_fee

app = FastAPI()


class NewTransfer(BaseModel):
    customerId: int = Field(gt=0, le=2147483647)
    recipientId: int = Field(gt=0, le=2147483647)
    amount: Decimal = Field(ge=10, le=1000, decimal_places=2)


@app.exception_handler(RequestValidationError)
def invalid_input(request, exc):
    error = exc.errors()[0]
    message = f"{error['loc'][-1]}: {error['msg']}"
    return JSONResponse(status_code=400, content={"detail": message})


@app.get("/health")
def health():
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="database unreachable")
    return {"status": "ok"}


@app.post("/transfers", status_code=201)
def create_transfer(data: NewTransfer):
    with connect() as conn:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = %s", (data.customerId,)
        ).fetchone()
        if customer is None:
            raise HTTPException(400, "customer does not exist")

        recipient = conn.execute(
            "SELECT id FROM recipients WHERE id = %s AND customer_id = %s",
            (data.recipientId, data.customerId),
        ).fetchone()
        if recipient is None:
            raise HTTPException(400, "recipient does not belong to this customer")

        fee = calculate_fee(data.amount)
        return conn.execute(
            """INSERT INTO transfers (customer_id, recipient_id, amount, fee, total)
               VALUES (%s, %s, %s, %s, %s) RETURNING *""",
            (data.customerId, data.recipientId, data.amount, fee, data.amount + fee),
        ).fetchone()
        
        TransferId = Path(gt=0, le=2147483647)

TransferId = Path(gt=0, le=2147483647)


@app.get("/transfers/{id}")
def get_transfer(id: int = TransferId):
    with connect() as conn:
        transfer = conn.execute(
            "SELECT * FROM transfers WHERE id = %s", (id,)
        ).fetchone()
    if transfer is None:
        raise HTTPException(404, "transfer not found")
    return transfer


@app.patch("/transfers/{id}/cancel")
def cancel_transfer(id: int = TransferId):
    with connect() as conn:
        cancelled = conn.execute(
            """UPDATE transfers SET status = 'CANCELLED'
               WHERE id = %s AND status = 'PENDING' RETURNING *""",
            (id,),
        ).fetchone()
        if cancelled:
            return cancelled
        exists = conn.execute(
            "SELECT 1 FROM transfers WHERE id = %s", (id,)
        ).fetchone()
    if exists is None:
        raise HTTPException(404, "transfer not found")
    raise HTTPException(409, "only PENDING transfers can be cancelled")


@app.get("/customers/{id}/transfers")
def list_customer_transfers(
    id: int = TransferId,
    status: Literal["PENDING", "PAID", "FAILED", "CANCELLED"] | None = None,
):
    with connect() as conn:
        customer = conn.execute(
            "SELECT 1 FROM customers WHERE id = %s", (id,)
        ).fetchone()
        if customer is None:
            raise HTTPException(404, "customer not found")
        return conn.execute(
            """SELECT * FROM transfers
               WHERE customer_id = %s AND (%s::text IS NULL OR status = %s)
               ORDER BY created_at DESC, id DESC""",
            (id, status, status),
        ).fetchall()