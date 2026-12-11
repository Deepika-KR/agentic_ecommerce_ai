"""Streamlit UI for the Agentic AI Ecommerce Assistant."""
import os
import streamlit as st
from dotenv import load_dotenv
from db import initialize_database, get_products, get_orders
from agent import run_agent

load_dotenv()
st.set_page_config(page_title="ShopMate | Agentic Ecommerce", page_icon="🛍️", layout="wide")

st.title("🛍️ ShopMate — Agentic AI Ecommerce Assistant")
st.caption("Gemini + LangChain tool calling + MySQL + Streamlit")

with st.sidebar:
    st.header("Setup status")
    st.write("**Model:**", os.getenv("GEMINI_MODEL", "gemini-2.5-flash"))
    st.write("**Database:**", os.getenv("MYSQL_DATABASE", "ecommerce_db"))
    if st.button("Check database / seed sample products", use_container_width=True):
        try:
            initialize_database()
            st.success("Database is connected and sample products are ready.")
        except Exception as exc:
            st.error("Could not connect to MySQL. Check your .env settings and ensure the database exists.")
            st.code(str(exc))
    st.divider()
    st.markdown("**Try asking:**")
    examples = [
        "Show me all available products and prices.",
        "Do you have a USB-C Hub?",
        "Place an order for 2 Wireless Mouse for customer Deepika.",
        "Show orders for Demo Customer.",
        "Cancel order 1 for Demo Customer.",
    ]
    for example in examples:
        if st.button(example, key=f"example_{example}", use_container_width=True):
            st.session_state.pending_prompt = example

products_tab, chat_tab, orders_tab = st.tabs(["🛒 Product catalog", "💬 AI assistant", "📦 Orders"])

with products_tab:
    st.subheader("Available products")
    try:
        products = get_products()
        if products:
            st.dataframe(products, use_container_width=True, hide_index=True)
        else:
            st.info("No products found. Click the database setup button in the sidebar.")
    except Exception as exc:
        st.warning("Product catalog is unavailable until MySQL is configured.")
        st.caption(str(exc))

with chat_tab:
    st.subheader("Chat with ShopMate")
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    pending = st.session_state.pop("pending_prompt", None)
    prompt = st.chat_input("Ask about products, place an order, or cancel an order…")
    if pending:
        prompt = pending

    if prompt:
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("ShopMate is thinking and may use MySQL tools…"):
                try:
                    history = st.session_state.chat_messages[:-1]
                    answer = run_agent(prompt, history=history)
                except Exception as exc:
                    answer = f"**Setup error:** {exc}"
                st.markdown(answer)
        st.session_state.chat_messages.append({"role": "assistant", "content": answer})

with orders_tab:
    st.subheader("Recent orders")
    customer_filter = st.text_input("Filter by customer name (optional)", key="customer_filter")
    if st.button("Refresh orders"):
        st.session_state.refresh_orders = True
    try:
        orders = get_orders(customer_filter.strip() or None)
        if orders:
            st.dataframe(orders, use_container_width=True, hide_index=True)
        else:
            st.info("No orders found for this filter.")
    except Exception as exc:
        st.warning("Orders are unavailable until MySQL is configured.")
        st.caption(str(exc))

st.divider()
st.caption("Demo project. Orders and cancellations update MySQL. Use test data only; add authentication and authorization before production use.")
