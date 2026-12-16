# Customer-first retail analytics

![Python](https://img.shields.io/badge/Python-25476A?logo=python&logoColor=white) ![Flask](https://img.shields.io/badge/Flask-263238?logo=flask&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-49318B?logo=pandas&logoColor=white) ![SQL Server](https://img.shields.io/badge/SQL_Server-96354B) ![MongoDB](https://img.shields.io/badge/MongoDB-126245?logo=mongodb&logoColor=white)

[Example](#try-the-example) · [Architecture](#data-model) · [Setup](#local-setup) · [Trade-offs](#trade-offs)

## Project overview

Which products did a household buy, how much did it spend, and what was in each basket? This Flask app joins retail transactions with product and household data to answer those questions in a browser.

## Results and demonstration

### Try the example

Open a seeded household and follow one displayed basket back to its transaction rows. Use the walkthrough below to inspect products and spending.

### Walkthrough

| View | Entry point | What to inspect |
| --- | --- | --- |
| Household search | `/index/search` | Enter a household number to retrieve matching basket lines. |
| Sample pull | `/sampledatapullll` | Submit the form to query household **10** through `POST /sampledatapull`. |
| Customer engagement | `/CustomerEngagement` | Open the engagement page. |
| CSV upload | `/index/upload` | Select household, transaction, and product CSV files. |

**Quick check** — Seed household 10 with a basket containing two distinct product lines and matching product records. Search for 10 and compare the two returned lines with the sample pull. Compare basket and product IDs because row order can vary.

## Technology stack

### Tech stack flow

![MongoDB to Flask to SQL Server to Flask templates](docs/tech-stack-flow.svg)

## Data modeling

### Data model

```mermaid
erDiagram
    HOUSEHOLDS ||--o{ TRANSACTIONS : "HSHD_NUM"
    PRODUCTS ||--o{ TRANSACTIONS : "PRODUCT_NUM"
    HOUSEHOLDS {
        int HSHD_NUM
        string AGE_RANGE
        string INCOME_RANGE
    }
    TRANSACTIONS {
        int HSHD_NUM
        int PRODUCT_NUM
        int BASKET_NUM
        decimal SPEND
        int UNITS
    }
    PRODUCTS {
        int PRODUCT_NUM
        string DEPARTMENT
        string COMMODITY
    }
```

The diagram shows selected fields and logical relationships. Each matching transaction carries its basket, product category, spend, units, and household attributes. A missing household or product match excludes that transaction from the result.

## Getting started

### Local setup

Use a disposable local dataset. Install a SQL Server ODBC driver appropriate for your operating system and prepare a Python 3.10 environment in the repository root.

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install Flask "pymongo[srv]" certifi bcrypt "numpy<2" "pandas<3" pyodbc
```

The app imports `product` from NumPy, so this environment uses NumPy 1.x. The commands include the data dependencies beyond [requirements.txt](requirements.txt).

Set these variables in the same shell. Use a disposable SQL Server database and a connection string matching your installed driver. The final prompt hides your input.

```bash
export FLASK_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export MONGO_URI="mongodb://127.0.0.1:27017"
read -rs -p "SQL Server ODBC connection string: " SQLSERVER_CONNECTION_STRING
export SQLSERVER_CONNECTION_STRING
echo
```

1. Give the app access to the MongoDB account collection `readwords.readfilecount`. Prepare the SQL tables `HOUSEHOLDS`, `TRANSACTIONS`, and `PRODUCTS` using the fields in the household search query.
2. Run `python app.py`, visit [localhost:5000](http://localhost:5000/), register a test account, and sign in.

## Testing

### Validation

Preload the household, product, and transaction tables before the demo. Verify one basket against its source transactions by household and product keys.

## Limitations and future enhancements

### Import status

The upload handler parses all three CSVs with pandas. It calls `executemany` for households only and has no explicit commit. Preload the three SQL tables independently for the search walkthrough.

[Flask routes and SQL queries](app.py) · [Page templates](templates/)

### Trade-offs

The CSV handler only attempts to insert households. Load all three SQL tables separately before trying the search workflow.
