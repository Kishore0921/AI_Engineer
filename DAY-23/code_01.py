#Prerequisites
#pip install openai requests
#export OPENAI_API_KEY="your-openai-api-key"
'''import json
import ast
import operator
from openai import OpenAI

client = OpenAI()

# --- 1. Local Python Functions ---
def calculator(expression: str) -> str:
    """Safely evaluate simple arithmetic expressions."""
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
    def _eval(node):
        if isinstance(node, ast.Constant):
            return node.value
        elif isinstance(node, ast.BinOp):
            return ops[type(node.op)](_eval(node.left), _eval(node.right))
        raise ValueError("Unsupported operation")
    try:
        return str(_eval(ast.parse(expression, mode="eval").body))
    except Exception as e:
        return f"Error: {e}"

def text_search(keyword: str) -> str:
    """Search local company notes for a keyword."""
    notes = [
        "Q4 revenue target is ₹45,00,000.",
        "Annual offsite is scheduled in Coorg.",
        "Server maintenance occurs every Sunday at 02:00 AM IST."
    ]
    matches = [note for note in notes if keyword.lower() in note.lower()]
    return " | ".join(matches) if matches else "No matching records found."

# --- 2. OpenAI Tool Definitions ---
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Evaluate a mathematical expression like '250 * 14'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "Arithmetic expression to compute."}
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "text_search",
            "description": "Search company notes for a specific keyword.",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {"type": "string", "description": "Keyword to search for."}
                },
                "required": ["keyword"]
            }
        }
    }
]

AVAILABLE_FUNCTIONS = {
    "calculator": calculator,
    "text_search": text_search
}

# --- 3. Manual Function Calling Flow ---
def run_manual_agent(user_query: str):
    messages = [
        {"role": "system", "content": "You are a helpful assistant with access to a calculator and text search."},
        {"role": "user", "content": user_query}
    ]

    # Step 1: Send prompt and tool schemas to the model
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=TOOLS,
        tool_choice="auto"
    )

    response_message = response.choices.message
    tool_calls = response_message.tool_calls

    # Step 2: Check if the model requested a tool call
    if tool_calls:
        messages.append(response_message)  # Append assistant's tool-call intent to history

        for tool_call in tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)
            print(f"[Tool Selected] {func_name}({func_args})")

            # Execute function manually
            function_to_call = AVAILABLE_FUNCTIONS[func_name]
            result = function_to_call(**func_args)
            print(f"[Tool Output] {result}")

            # Step 3: Append tool result back to conversation
            messages.append({
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": func_name,
                "content": result
            })

        # Step 4: Get final synthesized answer from the model
        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )
        return final_response.choices.message.content

    return response_message.content

if __name__ == "__main__":
    query = "Search our notes for the Q4 revenue target and calculate 15% of it."
    print(f"User: {query}\n" + "-" * 50)
    print(f"\nFinal Answer: {run_manual_agent(query)}")
'''