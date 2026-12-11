# 🛍️ ShopMate: Agentic AI Ecommerce Assistant

An **AI shopping assistant** that can actually *do things*, not just chat. ShopMate uses **Google Gemini** with **LangChain tool calling** to search products, place orders, cancel orders, and look up order status, with every action reading from and writing to a real **MySQL** database. It all runs in a clean **Streamlit** web app.

> 💬 *"Place an order for 2 Wireless Mouse for customer Deepika."* → ShopMate checks stock, creates the order in MySQL, reduces the stock, and confirms the total in ₹.

---

## ✨ Features

- 🤖 **Agentic AI**: Gemini decides which tool to call based on what the user asks
- 🔧 **Four database-backed tools**: search products, create orders, cancel orders, and look up orders
- 🗄️ **Real MySQL operations** with transactions and row locking (`SELECT ... FOR UPDATE`)
- 📦 **Automatic stock management**: stock goes down when an order is placed and goes back up when it's cancelled
- 🛡️ **Built-in safety rules**: the agent never invents products, prices, or order IDs, asks for missing details, and checks the customer name before cancelling
- 💬 **Chat memory**: the last 8 messages are passed back to the agent for context
- 🖥️ **Three-tab UI**: Product Catalog · AI Assistant · Orders
- ⚡ **One-click example prompts** and database setup from the sidebar

---

## 🏗️ How It Works

```
┌─────────────┐      ┌───────────────────────┐      ┌────────────────────┐      ┌─────────────┐
│    User     │ ───► │   Streamlit UI        │ ───► │  ShopMate Agent    │ ───► │   MySQL     │
│  (chat)     │      │   (app.py)            │      │  Gemini +          │      │ ecommerce_db│
│             │ ◄─── │                       │ ◄─── │  LangChain tools   │ ◄─── │             │
└─────────────┘      └───────────────────────┘      └────────────────────┘      └─────────────┘
                                                      search_products
                                                      create_order
                                                      cancel_order
                                                      lookup_orders
```

1. The user sends a message in the chat.
2. The agent (`agent.py`) sends it to **Gemini** along with a system prompt and the available tools.
3. If Gemini decides a tool is needed, the agent runs it against **MySQL** (`tools.py`) and sends the result back to Gemini.
4. This loop repeats (up to 6 tool rounds) until Gemini writes a final answer for the user.

---

## 🔧 Agent Tools

| Tool | Arguments | What it does |
|------|-----------|--------------|
| `search_products` | `search_term` (optional) | Lists available products with current price and stock |
| `create_order` | `customer_name`, `product_name`, `quantity` | Checks stock, creates the order, and reduces stock (quantity 1–100) |
| `cancel_order` | `order_id`, `customer_name` | Cancels a placed order if the customer name matches, and restores the stock |
| `lookup_orders` | `customer_name` (optional) | Shows recent orders, optionally for one customer |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| [Python](https://www.python.org/) | Programming language |
| [Google Gemini](https://ai.google.dev/) | Large language model (default: `gemini-2.5-flash`) |
| [LangChain](https://www.langchain.com/) | Tool calling and message handling |
| [MySQL](https://www.mysql.com/) | Products and orders database |
| [Streamlit](https://streamlit.io/) | Web interface |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | Loads configuration from `.env` |

---

## 📁 Project Structure

```
agentic_ecommerce_ai/
├── app.py              # Streamlit UI (catalog, chat, orders tabs)
├── agent.py            # Gemini + LangChain agent and tool-calling loop
├── tools.py            # LangChain tools that run MySQL operations
├── db.py               # MySQL connection and helper functions
├── schema.sql          # Creates the database and table, and adds sample data
├── requirements.txt    # Python dependencies
├── .env.example        # Template for your environment variables
└── .gitignore          # Keeps .env and venv out of Git
```

---

## 🗄️ Database Design

The project uses one table, `ecommerce`, that stores both **products** and **orders**. The `record_type` column tells them apart:

| Column | Type | Description |
|--------|------|-------------|
| `id` | INT (PK) | Product ID or order ID |
| `record_type` | ENUM(`product`, `order`) | Type of record |
| `customer_name` | VARCHAR(120) | Customer name (orders only) |
| `product_name` | VARCHAR(160) | Product name |
| `quantity` | INT | Stock (products) or quantity ordered (orders) |
| `unit_price` | DECIMAL(10,2) | Price in ₹ |
| `status` | ENUM(`available`, `placed`, `cancelled`) | Record status |
| `created_at` | TIMESTAMP | Creation time |

**Sample products:**

| Product | Stock | Price |
|---------|-------|-------|
| Wireless Mouse | 50 | ₹799 |
| Mechanical Keyboard | 25 | ₹2,499 |
| USB-C Hub | 30 | ₹1,599 |
| Laptop Stand | 20 | ₹1,199 |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- MySQL Server 8.0+ (installed and running)
- A [Google Gemini API key](https://aistudio.google.com/app/apikey)

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/agentic_ecommerce_ai.git
cd agentic_ecommerce_ai
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up the MySQL database

Run `schema.sql` once to create the database and table and to add the sample data:

```bash
mysql -u root -p < schema.sql
```

*(You can also open `schema.sql` in MySQL Workbench and run it there.)*

### 5. Create a `.env` file

Copy the template and fill in your own values:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

```env
# Gemini
GOOGLE_API_KEY=your_google_api_key_here
GEMINI_MODEL=gemini-2.5-flash

# MySQL
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=ecommerce_db
```

### 6. Run the app

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**. In the sidebar, click **"Check database / seed sample products"** to confirm everything is connected.

---

## 💡 Example Prompts

Try these in the **💬 AI assistant** tab (or click them in the sidebar):

```
Show me all available products and prices.
Do you have a USB-C Hub?
Place an order for 2 Wireless Mouse for customer Deepika.
Show orders for Demo Customer.
Cancel order 5 for Demo Customer.
```

> ℹ️ To cancel an order, use an **order ID** shown in the **📦 Orders** tab together with the matching customer name.

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---------|----------|
| Can't connect to MySQL | Start MySQL Server and check the host, port, user, password, and database in `.env` |
| `Unknown database 'ecommerce_db'` | Run `schema.sql` first |
| Gemini authentication error | Check that `GOOGLE_API_KEY` is correct and active |
| Model not found | Set `GEMINI_MODEL` to a model available in your Google AI Studio account |
| `ModuleNotFoundError` | Activate your virtual environment and run `pip install -r requirements.txt` |

---

## 🔒 Security

- **Never commit your `.env` file.** The included `.gitignore` already excludes it, and `.env.example` shows the required settings without real values.
- All SQL queries use **parameterized statements** to prevent SQL injection.
- Tool errors are logged on the server, and only a safe message is shown to the user.
- ⚠️ This is a **demo project**. Add user authentication and authorization before using it with real customers.

---

## 🔮 Ideas for Improvement

- Split products and orders into separate tables with a foreign key
- Add user login so customers can only see and cancel their own orders
- Save chat history to MySQL
- Add product categories, images, and a shopping cart
- Add order status tracking (shipped, delivered)

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to fork the repo and open a pull request.

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

⭐ If you found this project helpful, give it a star!
