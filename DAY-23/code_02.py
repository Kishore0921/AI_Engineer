#Prerequisites
#pip install openai requests
#export OPENAI_API_KEY="your-openai-api-key"
'''import json
from datetime import datetime
from zoneinfo import ZoneInfo
from openai import OpenAI

client = OpenAI()

# --- 1. Tool Implementations ---
def calculator(a: float, b: float, operation: str) -> str:
    """Perform basic arithmetic between two numbers."""
    ops = {
        "add": a + b,
        "subtract": a - b,
        "multiply": a * b,
        "divide": a / b if b != 0 else "Error: Division by zero"
    }
    return str(ops.get(operation, "Error: Unsupported operation"))

def get_current_datetime(timezone: str = "Asia/Kolkata") -> str:
    """Return the current date, day of the week, and time for a given IANA timezone."""
    try:
        now = datetime.now(ZoneInfo(timezone))
        return now.strftime("%A, %B %d, %Y at %I:%M %p %Z")
    except Exception as e:
        return f"Invalid timezone: {e}"

def text_search(query: str) -> str:
    """Search internal product catalog for pricing and stock."""
    catalog = {
        "mechanical keyboard": "Price: ₹6,500 | In Stock: 12 units",
        "ergonomic mouse": "Price: ₹3,200 | In Stock: 25 units",
        "usb-c hub": "Price: ₹2,100 | In Stock: 40 units"
    }
    hits = [f"{k.title()}: {v}" for k, v in catalog.items() if k in query.lower()]
    return "; ".join(hits) if hits else "Item not found in catalog."

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Perform add, subtract, multiply, or divide on two numbers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                    "operation": {"type": "string", "enum": ["add", "subtract", "multiply", "divide"]}
                },
                "required": ["a", "b", "operation"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_datetime",
            "description": "Get the current date and time in a specified timezone (default: Asia/Kolkata).",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {"type": "string", "description": "IANA timezone name, e.g., 'Asia/Kolkata' or 'UTC'."}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "text_search",
            "description": "Look up product prices and stock levels.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Product name to search."}
                },
                "required": ["query"]
            }
        }
    }
]

TOOL_REGISTRY = {
    "calculator": calculator,
    "get_current_datetime": get_current_datetime,
    "text_search": text_search
}

# --- 2. Multi-Step Execution Loop ---
def run_multi_tool_agent(prompt: str):
    messages = [
        {"role": "system", "content": "You are an operations assistant. Use tools whenever needed to gather accurate data."},
        {"role": "user", "content": prompt}
    ]

    while True:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=TOOLS
        )
        msg = response.choices.message
        messages.append(msg)

        # Exit loop if the model has finished calling tools
        if not msg.tool_calls:
            return msg.content

        # Execute every tool requested in this turn
        for tool_call in msg.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments)
            print(f"[Executing] {fn_name} -> {fn_args}")

            output = TOOL_REGISTRY[fn_name](**fn_args)
            print(f"[Result]    {output}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": fn_name,
                "content": output
            })

if __name__ == "__main__":
    task = (
        "Check today's date and time in Bengaluru, look up the price of a mechanical keyboard "
        "and an ergonomic mouse, and calculate the total cost for 2 keyboards and 1 mouse."
    )
    print(f"Task: {task}\n" + "-" * 50)
    answer = run_multi_tool_agent(task)
    print(f"\n[Final Response]\n{answer}")
'''