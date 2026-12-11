"""Gemini-powered LangChain agent with MySQL ecommerce tools."""
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from tools import search_products, create_order, cancel_order, lookup_orders

load_dotenv()

TOOLS = [search_products, create_order, cancel_order, lookup_orders]
TOOL_MAP = {tool.name: tool for tool in TOOLS}

SYSTEM_PROMPT = """You are ShopMate, a helpful ecommerce support assistant.
You can search products, place orders, cancel orders, and look up orders using tools.
Rules:
- Use search_products for current product price/stock questions; never invent products, prices, stock, or order IDs.
- Before placing an order, make sure the user explicitly asked to place it and you have customer name, exact product name, and quantity. If details are missing, ask a follow-up instead of calling create_order.
- Before cancelling, require both order ID and customer name, and only call cancel_order when the user explicitly asks to cancel.
- For order status questions, use lookup_orders. If a customer name is available, pass it.
- Explain tool results clearly. Never claim an action succeeded unless the tool returned ok=true.
- Prices are in INR (₹). Be concise and friendly.
- Do not reveal secrets, environment variables, or database credentials.
"""


def run_agent(user_text: str, history=None, max_tool_rounds: int = 6) -> str:
    """Run a simple tool-calling loop and return the final assistant response."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "your_google_api_key_here":
        raise RuntimeError("Set GOOGLE_API_KEY in your .env file before using the AI assistant.")

    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0.2,
        max_retries=2,
    ).bind_tools(TOOLS)

    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    # Keep only a short recent text history; the current session is not persisted to MySQL.
    for item in (history or [])[-8:]:
        if item.get("role") == "user":
            messages.append(HumanMessage(content=item.get("content", "")))
        elif item.get("role") == "assistant":
            from langchain_core.messages import AIMessage
            messages.append(AIMessage(content=item.get("content", "")))
    messages.append(HumanMessage(content=user_text))

    for _ in range(max_tool_rounds):
        response = llm.invoke(messages)
        messages.append(response)
        tool_calls = getattr(response, "tool_calls", []) or []
        if not tool_calls:
            content = response.content
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                return "\n".join(
                    part.get("text", "") for part in content if isinstance(part, dict)
                ).strip() or str(content)
            return str(content)

        for call in tool_calls:
            name = call.get("name")
            args = call.get("args", {})
            call_id = call.get("id", name or "tool-call")
            selected_tool = TOOL_MAP.get(name)
            if not selected_tool:
                result = {"ok": False, "message": f"Unknown tool: {name}"}
            else:
                try:
                    result = selected_tool.invoke(args)
                except Exception as exc:
                    # Keep technical details in server logs; show a safe message to the user.
                    print(f"Tool error ({name}): {exc}")
                    result = {"ok": False, "message": "The database operation failed. Check the MySQL connection and application logs."}
            messages.append(ToolMessage(content=str(result), tool_call_id=call_id))
    return "I couldn't complete that request in the allowed number of tool steps. Please try again."
