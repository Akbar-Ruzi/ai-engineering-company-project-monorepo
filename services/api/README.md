# HealthCore API

The single backend API of HealthCore. It has four parts:

| Part | What it does | Data is stored in |
|---|---|---|
| Users and login | Register, log in, and get a token for the protected endpoints | TinyDB |
| Inventory | Medical supplies, deliveries, consumptions and calculated stock | Supabase (PostgreSQL) |
| Suppliers | The supplier directory | TinyDB |
| Knowledge base | Answers questions from the policy documents | Qdrant (see [`docs/rag/rag-design.md`](../../docs/rag/rag-design.md)) |

**Technology:** Python 3.12+, FastAPI, SQLModel with Supabase, TinyDB, JWT login tokens, and uv for packages.

## Run it

You need [uv](https://docs.astral.sh/uv/) and a free [Supabase](https://supabase.com) project. Run every command from the **root of the repository**, not from this folder.

**1. Install the packages**

```bash
uv sync
```

**2. Create your settings file**

```bash
cp .env.example .env
```

Then change these values in `.env`. Never commit this file.

| Setting | What to put there |
|---|---|
| `DATABASE_URL` | In Supabase: **Connect → Transaction pooler**, type **URI**. Replace the password placeholder with your database password. If the password has special characters such as `@` or `#`, URL-encode them |
| `JWT_SECRET` | The output of `openssl rand -hex 32` |
| `SEED_USER_EMAIL` | The email you will register in step 4. Only the example data needs it |

The other values can stay as they are. `LLM_API_KEY` cannot be empty, but the example text is enough unless you use the knowledge base.

**3. Start the API**

```bash
uv run uvicorn services.api.main:app --reload
```

Open <http://127.0.0.1:8000/docs>. The first start creates the three inventory tables in Supabase. A warning about Qdrant is harmless unless you use the knowledge base.

Then, in Supabase, make sure Row Level Security (RLS) is enabled on the three tables. Otherwise Supabase's own Data API could give access to them without this API's login.

**4. Register and log in**

1. In `/docs`, run `POST /users` with an email and a password.
2. Click **Authorize**, and type the email in `username` and the password in `password`.

**5. Add the example data (optional)**

```bash
uv run python -m services.api.seed_inventory
```

This adds 6 supplies, 4 deliveries and 3 consumptions. If there are already supplies, it adds nothing. The stock should then be:

| SKU | `current_stock` |
|---|---|
| HCR-PPE-001 | 120 |
| HCR-PPE-002 | 70 |
| HCR-DIAG-001 | 25 |
| The other three | 0 |

## Endpoints

`/docs` shows the full request and response of each endpoint.

| Method and path | What it does | Login |
|---|---|---|
| `POST /users` | Register | No |
| `POST /auth/login` | Log in and get a token | No |
| `GET /auth/me` | The logged-in user | Yes |
| `GET /inventory/products` | All supplies with their stock | Yes |
| `POST /inventory/products` | Add a supply | Yes |
| `GET /inventory/products/{supply_id}` | One supply with its stock | Yes |
| `POST /inventory/orders/inbound` | Record a delivery | Yes |
| `POST /inventory/orders/outbound` | Record a consumption | Yes |
| `GET /inventory/orders` | All deliveries and consumptions, newest first | Yes |
| `POST /suppliers` | Add a supplier | Not yet |
| `GET /suppliers` | All suppliers; filter by `country` and `category` | Not yet |
| `GET /suppliers/{supplier_id}` | One supplier | Not yet |
| `PATCH /suppliers/{supplier_id}/rate` | Change the monthly rate | Not yet |
| `PATCH /suppliers/{supplier_id}/status` | Activate or suspend | Not yet |
| `DELETE /suppliers/{supplier_id}` | Suspend; the record is kept | Not yet |
| `POST /knowledge/query` | Ask the knowledge base a question | Not yet |

## Inventory rules

- **Stock is never stored.** It is always calculated: everything delivered minus everything consumed. No endpoint can edit it.
- **Stock is shared by the whole company**, not counted per clinic. `clinic_id` only records where an order happened.
- **Nobody can use more than there is.** The API answers 400 and saves nothing. If two requests arrive at the same moment, the second waits for the first.
- **Every order stores who recorded it** (`user_uuid`). It comes from the login token, never from the request body.

| Error | When |
|---|---|
| 400 | Not enough stock |
| 401 | No token, or a wrong or expired one |
| 404 | The supply does not exist |
| 409 | The SKU is already used |
| 422 | Wrong data, such as quantity 0, clinic 13 or an unknown category |

## Code structure

```
services/api/
├── main.py             starts the app and creates missing tables
├── seed_inventory.py   adds the example data
├── core/               settings, database connections, login check
├── routers/            all endpoints
├── auth/               one folder per feature
├── inventory/
├── suppliers/
├── users/
└── data/               the TinyDB file (created on first start, not in Git)
```

Each feature folder has the same four files:

| File | What it holds |
|---|---|
| `*_models.py` | What is stored |
| `*_schemas.py` | What the API accepts and returns |
| `*_service.py` | The rules |
| `*_repository.py` | The database queries |

A request goes one way: router → service → repository → database.

## Tests

```bash
uv run pytest
```

The tests use temporary databases, so they need no `.env` and never touch your Supabase data.

## Known limits

- The app creates missing tables, but never changes existing ones. After changing a model, you have to update or recreate the table yourself.
- Users are only in TinyDB, so the database cannot check that a `user_uuid` belongs to a real user.
