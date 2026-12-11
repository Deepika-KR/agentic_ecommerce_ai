# ShopMate — Agentic AI E-commerce Assistant

A beginner-friendly portfolio project that uses **Gemini + LangChain tool calling + MySQL + Streamlit**. The AI assistant can search products, create orders, look up orders, and cancel orders by invoking Python tools that execute SQL.

## Features

- Streamlit UI with a product catalog, chat assistant, and recent-orders view
- Gemini model connected using `langchain-google-genai`
- LangChain tools: `search_products`, `create_order`, `lookup_orders`, `cancel_order`
- Required MySQL table: `ecommerce`
- Sample product records and one demo order
- Stock decreases when an order is placed and is restored when a placed order is cancelled
- Parameterized SQL queries and database transactions
- Cancellation requires both order ID and matching customer name

## Architecture

1. User enters a request in Streamlit.
2. Gemini interprets the request and chooses a tool when needed.
3. LangChain dispatches the tool call to Python.
4. The tool reads/writes the `ecommerce` table in MySQL.
5. Tool results are returned to Gemini, which explains the result in natural language.

## 1. Prerequisites

- Python 3.10+ (Python 3.11 recommended)
- MySQL Server and MySQL Workbench
- Google AI Studio API key: https://aistudio.google.com/apikey

## 2. Create the database and table

Open MySQL Workbench, connect to your local MySQL server, open `schema.sql`, and execute it. This creates the `ecommerce_db` database, the `ecommerce` table, sample products, and a demo order.

You can verify the data:

```sql
USE ecommerce_db;
SELECT * FROM ecommerce ORDER BY id;
```

**Important:** The `ecommerce` table stores both products (`record_type='product'`) and orders (`record_type='order'`). Product rows use `quantity` as available stock; order rows use it as the ordered quantity.

## 3. Set up Python

Open a terminal in this project folder:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 4. Configure environment variables

Copy `.env.example` to `.env` and edit it:

```env
GOOGLE_API_KEY=your_real_key
GEMINI_MODEL=gemini-2.5-flash
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=ecommerce_db
```

Never upload `.env` or your API key to GitHub. `.gitignore` excludes `.env`.

## 5. Run the application

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`). In the sidebar, click **Check database / seed sample products** if needed.

## Example prompts

- `Show me all available products and prices.`
- `Do you have a USB-C Hub?`
- `Place an order for 2 Wireless Mouse for customer Deepika.`
- `Show orders for Demo Customer.`
- `Cancel order 1 for Demo Customer.`

For order creation, give the customer name, exact product name, and quantity. For cancellation, give the order ID and customer name. The app checks that the customer name matches the order before cancelling.

## Project structure

```text
agentic_ecommerce_ai/
├── app.py
├── agent.py
├── tools.py
├── db.py
├── schema.sql
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Troubleshooting

- **Can't connect to MySQL:** Start MySQL Server and verify host, port, username, password, and database in `.env`.
- **Unknown database:** Execute `schema.sql` in MySQL Workbench first.
- **Gemini authentication error:** Verify `GOOGLE_API_KEY` and that the key is active.
- **Model not found:** Set `GEMINI_MODEL` to a model available to your Google AI Studio account.
- **Import errors:** Activate your virtual environment and run `pip install -r requirements.txt`.

## Production improvements

This is a learning/demo project, not production commerce software. Before production use, add authentication, role-based access control, audit logs, explicit confirmation for destructive actions, payment handling, migrations, rate limiting, monitoring, and tests. Never expose customer data to unauthenticated users.
