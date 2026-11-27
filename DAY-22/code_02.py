#Prerequisites
#pip install google-genai
#export GEMINI_API_KEY="your-api-key-here"
'''import ast
import operator
from google import genai
from google.genai import types

client = genai.Client()

# --- 1. Define Tools ---
def calculator(expression: str) -> str:
    """Safely evaluate basic arithmetic expressions (e.g., '125 * 4 + 10')."""
    ops = {
        ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv
    }
    def _eval(node):
        if isinstance(node, ast.Constant):
            return node.value
        elif isinstance(node, ast.BinOp):
            return ops[type(node.op)](_eval(node.left), _eval(node.right))
        raise ValueError("Unsupported operation")
    try:
        tree = ast.parse(expression, mode='eval')
        return str(_eval(tree.body))
    except Exception as e:
        return f"Calculation error: {e}"

def search_knowledge_base(query: str) -> str:
    """Search internal company records for product prices and tax rates."""
    records = {
        "laptop": "Standard Developer Laptop costs ₹85,000.",
        "monitor": "27-inch 4K Monitor costs ₹28,500.",
        "gst": "Applicable GST rate on electronics is 18%."
    }
    results = [v for k, v in records.items() if k in query.lower()]
    return " ".join(results) if results else "No matching records found."

TOOLS_MAP = {
    "calculator": calculator,
    "search_knowledge_base": search_knowledge_base
}

# --- 2. ReAct Execution Loop ---
def run_react_agent(user_prompt: str):
    config = types.GenerateContentConfig(
        system_instruction=(
            "You are a ReAct assistant. Think step-by-step. "
            "Use the provided tools to gather facts and perform math before answering."
        ),
        tools=[calculator, search_knowledge_base],
        # Disable automatic execution so we can observe and control each step
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0
    )

    chat = client.chats.create(model="gemini-2.5-flash", config=config)
    response = chat.send_message(user_prompt)

    while response.function_calls:
        tool_responses = []
        for call in response.function_calls:
            func_name = call.name
            func_args = call.args
            print(f"[Action] Calling tool '{func_name}' with args: {func_args}")

            # Execute selected tool
            result = TOOLS_MAP[func_name](**func_args)
            print(f"[Observation] Tool returned: {result}")

            tool_responses.append(
                types.Part.from_function_response(
                    name=func_name,
                    response={"result": result}
                )
            )

        # Pass tool outputs back to the agent
        response = chat.send_message(tool_responses)

    print(f"\n[Final Answer]\n{response.text}")

if __name__ == "__main__":
    query = "Find the price of a laptop and a monitor, then calculate the total cost including 18% GST."
    print(f"User Query: {query}\n" + "-"*50)
    run_react_agent(query)
'''