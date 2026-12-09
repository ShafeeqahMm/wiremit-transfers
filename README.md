# Wiremit Transfers Service

First version of a transfers service: customers send USD to saved recipients. The fee is 3% of the amount with a minimum of USD 2.00, and the customer pays amount + fee. Amounts must be between USD 10 and USD 1,000.

Built with Python, FastAPI and PostgreSQL.

Fee = the larger of 3% of the amount and USD 2.00, rounded to the nearest cent.

## Where I focused and why

I focused on the backend because correctness is especially important in a payments service, and the API is central to how the service operates. I spent extra time on accurate money calculations, input validation, clear error messages and automated tests.

## Start the service

You need Docker Desktop and Git.

1. Clone the repository and open the folder.
2. Copy `.env.example` to `.env` (the values in it work as they are, or change the password):
   ```
   copy .env.example .env
   ```
   On macOS/Linux use `cp` instead of `copy`.
3. Start the API and the database:
   ```
   docker compose up --build
   ```
4. Open http://127.0.0.1:8000/docs to try the endpoints, or http://127.0.0.1:8000/health.

The database is created from `schema.sql` and filled with sample data from `seed.sql` the first time it starts. Starting again keeps the existing data. To reset everything and reload the sample data, run `docker compose down -v` first.

## Run the tests

The API tests need Python 3.12 or newer and a database, so start a temporary database, load it and run pytest. These commands are for Windows PowerShell.

Start the database:

```
docker run --name wiremit-test -e POSTGRES_PASSWORD=localtest -p 5432:5432 -d postgres:17
```

Before loading the data, wait until this prints "accepting connections":

```
docker exec wiremit-test pg_isready -U postgres
```

Then load the data, install the requirements and run the tests:

```
Get-Content schema.sql | docker exec -i wiremit-test psql -U postgres
Get-Content seed.sql | docker exec -i wiremit-test psql -U postgres
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:DATABASE_URL="postgresql://postgres:localtest@127.0.0.1:5432/postgres"
.venv\Scripts\python -m pytest
```

The tests use the sample data and add their own transfers, so they can be run more than once. They leave those transfers in the temporary database. Clean up afterwards with `docker rm -f wiremit-test`. The tests also run on every push with GitHub Actions (`.github/workflows/ci.yml`).

## Endpoints

| Endpoint | What it does |
|---|---|
| `GET /health` | `{"status": "ok"}`, or 503 if the database cannot be reached |
| `POST /transfers` | Creates a PENDING transfer (201). 400 for invalid input |
| `GET /transfers/{id}` | One transfer, or 404 |
| `PATCH /transfers/{id}/cancel` | Cancels a PENDING transfer. 409 if it is not PENDING |
| `GET /customers/{id}/transfers` | A customer's transfers, newest first. Optional `?status=` filter |

## Files

- `schema.sql`, `seed.sql`, `queries.sql`: tables, sample data and the three required queries
- `app/fees.py`: the fixed fee calculation
- `app/main.py`, `app/db.py`: the API and the database connection
- `tests/`: unit tests for the fee and tests for the API

## Assumptions

- Query (b) counts only PENDING and PAID transfers, because FAILED and CANCELLED money was not sent.
- Amounts can have at most 2 decimal places. Fees are rounded to the nearest cent, with half a cent rounded up.
- `POST /transfers` returns 400 when the customer does not exist or the recipient belongs to someone else. `GET` and `PATCH` return 404 for something that does not exist.
- An invalid `?status=` value returns 400. I changed FastAPI's default 422 to 400 to match the brief.
- Timestamps are stored and returned in UTC.
- This version supports creating and cancelling transfers. It does not yet include payment processing or status changes to PAID or FAILED, so those statuses only appear in the sample data.
- The names and emails in the sample data are made up.

## What I did not finish

No web page or mobile screen. I focused on the backend instead.

## What I would do next

- Add tests for the list endpoint and its status filter.
- Add pagination to the list endpoint.
- Add authentication, so customers can only see their own transfers.
- Add an idempotency key to `POST /transfers`, so a retry cannot create a duplicate payment.
- Use database migrations instead of loading `schema.sql` by hand.
- Add logging, and a connection pool.