# Online Shop API

A REST API for an online shop, built with Django REST Framework. It covers the catalog, cart, checkout and orders, and includes a support assistant that answers product questions with a local Llama model.

## Features

**Catalog**
- Product and category endpoints, with filtering by category and price, search, ordering and pagination
- Only staff can create, change or remove products
- Removing a product deactivates it instead of deleting it
- The product list is cached in Redis and cleared when a product or category changes

**Accounts**
- Registration with password validation
- JWT login and token refresh

**Cart and orders**
- Adding the same product twice merges it into one cart item, and quantities are checked against stock
- Checkout runs in a database transaction and locks the product rows while it updates stock
- Cancelling a pending order restores the stock
- Payment is simulated; no real payment provider is connected

**AI support assistant**
- Finds matching in-stock products in the database, then asks llama3.2 (through Ollama) to answer from that list
- Returns the products it used, so the answer can be checked against the data
- Skips the model when no product matches
- Returns `503` when Ollama is not available

## Tech stack

Python 3.13, Django 6, Django REST Framework, PostgreSQL, Redis, Simple JWT, drf-spectacular (Swagger), Ollama, pytest, Docker Compose.

## Run with Docker Compose

You need Docker Desktop. PostgreSQL, Redis and Ollama run in containers, so you don't have to install them. The first start downloads several GB, including the llama3.2 model.

### 1. Get the code

```bash
git clone https://github.com/Rahi-adeli/online-shop-api.git
cd online-shop-api
```

### 2. Create the `.env` file

Docker Compose only needs a secret key. It sets the database, Redis and Ollama addresses itself.

PowerShell (does nothing if `.env` already exists):

```powershell
if (-not (Test-Path .env)) {
    $key = -join ((48..57) + (65..90) + (97..122) | Get-Random -Count 50 | ForEach-Object { [char]$_ })
    Set-Content -Path .env -Value "SECRET_KEY=$key" -Encoding ascii
}
```

macOS or Linux:

```bash
[ -f .env ] || echo "SECRET_KEY=$(openssl rand -hex 32)" > .env
```

### 3. Start the services

```bash
docker compose up -d --build
```

Migrations run automatically. The `ollama-pull` service downloads the model and then exits, so `Exited (0)` is normal for it.

### 4. Add demo products

```bash
docker compose exec web python manage.py seed_demo_products
```

The API is now at http://localhost:8000/api/v1/ and the Swagger docs are at http://localhost:8000/api/docs/.

### Other commands

| Task | Command |
|---|---|
| Run the tests | `docker compose exec web pytest` |
| Create a staff user | `docker compose exec web python manage.py createsuperuser` |
| Follow the API logs | `docker compose logs -f web` |
| Stop the services | `docker compose stop` |
| Remove the containers (data is kept) | `docker compose down` |
| Apply code changes | `docker compose up -d --build` |

In Docker Desktop, you can also start and stop the `online-shop` group under **Containers**.

This setup is for local development. It uses Django's `runserver` with `DEBUG` on and a simple database password, and it is not ready for production.

## Run without Docker

You need Python 3.13, PostgreSQL, Redis, and Ollama with the model pulled (`ollama pull llama3.2`).

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file:

```
SECRET_KEY=your-secret-key
DATABASE_URL=postgres://USER:PASSWORD@localhost:5432/DBNAME
```

These settings are optional:

| Variable | Default |
|---|---|
| `REDIS_URL` | `redis://127.0.0.1:6379/1` |
| `OLLAMA_URL` | `http://localhost:11434` |
| `OLLAMA_MODEL` | `llama3.2` |
| `OLLAMA_TIMEOUT` | `120` (seconds) |

Then run:

```powershell
python manage.py migrate
python manage.py seed_demo_products
python manage.py runserver
```

Run the tests with `pytest`. The model is mocked and the cache is replaced with a dummy one, so the tests need PostgreSQL but not Redis or Ollama.

## API endpoints

All paths start with `/api/v1/`.

| Method | Path | Access | Purpose |
|---|---|---|---|
| POST | `auth/register/` | Anyone | Create an account |
| POST | `auth/login/` | Anyone | Get access and refresh tokens |
| POST | `auth/refresh/` | Anyone | Refresh the access token |
| GET | `auth/me/` | Logged in | Current user |
| GET | `categories/` | Anyone | List categories |
| GET | `products/` | Anyone | List products |
| POST | `products/` | Staff | Create a product |
| GET | `products/{slug}/` | Anyone | Product details |
| PUT, PATCH, DELETE | `products/{slug}/` | Staff | Change or deactivate a product |
| GET, DELETE | `cart/` | Logged in | View or empty the cart |
| POST | `cart/items/` | Logged in | Add a product to the cart |
| GET, PUT, PATCH, DELETE | `cart/items/{id}/` | Logged in | View, change or remove a cart item |
| GET, POST | `orders/` | Logged in | List orders, or check out the cart |
| GET | `orders/{id}/` | Logged in | Order details |
| POST | `orders/{id}/pay/` | Logged in | Pay a pending order (simulated) |
| POST | `orders/{id}/cancel/` | Logged in | Cancel a pending order |
| POST | `assistant/ask/` | Logged in | Ask the support assistant |

Product list parameters: `category`, `min_price`, `max_price`, `search`, `ordering` (`price` or `created_at`) and `page`.

## Using the assistant

Register, log in and ask a question (PowerShell):

```powershell
$base = 'http://localhost:8000/api/v1'
$user = @{ username = 'demo'; email = 'demo@example.com'; password = 'Demo-pass-4821' } | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "$base/auth/register/" -ContentType 'application/json' -Body $user
$token = (Invoke-RestMethod -Method Post -Uri "$base/auth/login/" -ContentType 'application/json' -Body $user).access

Invoke-RestMethod -Method Post -Uri "$base/assistant/ask/" `
    -Headers @{ Authorization = "Bearer $token" } `
    -ContentType 'application/json' `
    -Body (@{ question = 'Which shoes under 100 euro do you have?' } | ConvertTo-Json)
```

The request takes a `question` (up to 500 characters) and, optionally, `category` (a category slug) and `max_price`.

Example response with the demo products (shortened; the model's wording varies):

```json
{
  "answer": "We have two shoes under 100 euro:\n\n1. Classic Leather Sneakers for 74.50 EUR\n2. Trailblazer Running Shoes for 89.99 EUR",
  "products": [
    { "name": "Classic Leather Sneakers", "category": "shoes", "price": "74.50", "stock": 18 },
    { "name": "Trailblazer Running Shoes", "category": "shoes", "price": "89.99", "stock": 25 }
  ]
}
```

### How it works

1. The maximum price is read from the request, or from phrases such as "under 100".
2. If the question names a category, only that category is searched. Otherwise the keywords are matched against product names, descriptions and categories.
3. Up to 5 active, in-stock products are selected, cheapest first.
4. Those products go into a prompt that tells the model to answer only from them.

### Limitations

- The search matches words, so a request such as "something for a gift" may find nothing.
- A small local model can still make mistakes, for example about which product is cheapest. The `products` list is the reliable data.
- On CPU only, an answer can take several seconds or more.

## Project structure

| Folder | Contents |
|---|---|
| `accounts/` | Custom user model, registration and JWT routes |
| `catalog/` | Products, categories, filters, permissions, caching, demo data |
| `cart/` | Cart and cart items |
| `orders/` | Checkout, payment and cancellation |
| `assistant/` | Product retrieval, prompt, Ollama client and endpoint |
| `config/` | Django settings and URLs |
