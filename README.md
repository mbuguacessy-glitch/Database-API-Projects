# AI Automation Lab — Database & API Projects

This repository contains a series of projects built while learning PostgreSQL, SQL, SQLAlchemy, and FastAPI. Each project builds on the previous one, progressing from basic database design to full API development and external data migration.

---

## Challenge 4 — Shop API (`products_api.py` + `shop_models.py`)

### Overview
A fully functional REST API for managing products and orders in a shop. Built with FastAPI and PostgreSQL, using SQLAlchemy as the ORM layer. The API handles product management, order placement, automatic stock deduction, and cascading deletes.

### Files
- `shop_models.py` — SQLAlchemy models defining the database structure
- `products_api.py` — FastAPI application exposing all endpoints

### Database Models

**Product**
| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key, auto-incremented |
| name | String | Product name, required |
| description | Text | Optional product description |
| price | Integer | Product price, required |
| stock | Integer | Available stock, defaults to 0 |
| created_at | DateTime | Timestamp of creation |

**Order**
| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key, auto-incremented |
| product_id | Integer | Foreign key linking to Product |
| quantity | Integer | Number of items ordered |
| total_price | Integer | Calculated automatically (price × quantity) |
| created_at | DateTime | Timestamp of creation |

### Relationships
- A Product has many Orders
- An Order belongs to one Product
- Deleting a Product automatically deletes all its Orders

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/products` | List all products with stock levels |
| POST | `/products` | Create a new product |
| GET | `/products/{id}` | Get one product with all its orders |
| POST | `/orders` | Place an order — deducts stock automatically |
| GET | `/orders` | List all orders with product names |
| DELETE | `/products/{id}` | Delete a product and all its orders |

### Key Features
- Automatic total price calculation on order creation (price × quantity)
- Stock validation — returns 400 error if stock is insufficient before placing an order
- Stock deduction and order creation happen in the same database session — if one fails, both roll back
- Cascading delete — removing a product removes all its associated orders
- Interactive API documentation available at `http://localhost:8000/docs`

### How to Run
```bash
python products_api.py
```
Then open `http://localhost:8000/docs` in your browser to test all endpoints.

---

## Challenge 5 — Airtable Migration (`airtable_migration.py`)

### Overview
A Python script that reads client records from an Airtable base and migrates them into a PostgreSQL database using SQLAlchemy. Designed to be run multiple times safely — duplicate records are detected and skipped automatically.

### Files
- `airtable_migration.py` — the migration script

### What It Does
1. Connects to Airtable using a personal access token
2. Fetches all records from the specified table with pagination support — handles tables with more than 100 records automatically
3. For each record, checks if a lead with the same email already exists in PostgreSQL
4. Inserts new records and skips duplicates
5. Prints a summary showing how many records were fetched, inserted, and skipped

### Airtable Field Mapping
| Airtable Field | PostgreSQL Column | Notes |
|---------------|-------------------|-------|
| Client Name | name | Required |
| Email | email | Required, must be unique |
| Phone | phone | Optional |
| Project Type | source | Maps to lead source |
| Status | status | Converted to lowercase |

### Duplicate Handling
Before inserting any record, the script checks if a lead with the same email already exists in PostgreSQL. If it does, the record is skipped. This means the script can be run multiple times against the same database without creating duplicate entries.

### Pagination
The Airtable API returns a maximum of 100 records per request. The script handles this automatically using the offset token returned by Airtable — it keeps fetching pages until all records have been retrieved.

### Sample Output
Fetching records from Airtable...
Found 2 records in Airtable.
Skipping duplicate: sarah.omondi@fastlogistics.co.ke
--- Migration Summary ---
Total fetched:  2
Inserted:       1
Skipped:        1

### Required Environment Variables
Add these to your `.env` file:
AIRTABLE_API_KEY=your_personal_access_token
AIRTABLE_BASE_ID=your_base_id
AIRTABLE_TABLE_NAME=your_table_name
DATABASE_URL=postgresql://user:password@localhost:5432/your_database

### How to Run
```bash
python airtable_migration.py
```

---

## Tech Stack
- **PostgreSQL** — relational database for storing all data
- **SQLAlchemy** — Python ORM for database interaction
- **FastAPI** — web framework for building the REST API
- **psycopg2** — PostgreSQL driver for Python
- **python-dotenv** — for loading environment variables securely
- **requests** — for making HTTP calls to the Airtable API