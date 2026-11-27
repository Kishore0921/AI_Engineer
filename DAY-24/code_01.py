#pip install openai
import ast
import json
import operator
from openai import OpenAI

client = OpenAI()

# Safe math evaluator for the calculator tool
OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}

def safe_eval(node):
    if isinstance(node, ast.Constant):
        return node.value
    elif isinstance(node, ast.BinOp):
        return OPS[type(node.op)](safe_eval(node.left), safe_eval(node.right))
    elif isinstance(node, ast.UnaryOp):
        return OPS[type(node.op)](safe_eval(node.operand))
    raise ValueError("Unsupported operation")

def calculate(expression: str) -> str:
    """Safely evaluate a basic mathematical expression."""
    try:
        tree = ast.parse(expression, mode="eval").body
        return str(safe_eval(tree))
    except Exception as e:
        return f"Error: {e}"

# Define tool schema for the OpenAI Responses API
TOOLS = [
    {
        "type": "function",
        "name": "calculate",
        "description": "Evaluate a mathematical expression (e.g., '125 * 48 + 10').",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "The math expression to evaluate.",
                }
            },
            "required": ["expression"],
        },
    }
]

SYSTEM_INSTRUCTIONS = (
    "You are a helpful math and general assistant. "
    "Always use the `calculate` tool for arithmetic instead of doing math in your head."
)

def chat_turn(user_input: str, previous_response_id: str | None = None):
    # Initial call to the Responses API
    response = client.responses.create(
        model="gpt-4o-mini",
        instructions=SYSTEM_INSTRUCTIONS,
        input=user_input,
        tools=TOOLS,
        previous_response_id=previous_response_id,
    )

    # Loop while the model requests tool calls
    while True:
        tool_calls = [item for item in response.output if item.type == "function_call"]
        if not tool_calls:
            break

        tool_outputs = []
        for call in tool_calls:
            if call.name == "calculate":
                args = json.loads(call.arguments)
                print(f"  [Tool Call] calculate({args['expression']})")
                result = calculate(args["expression"])
                tool_outputs.append({
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": result,
                })

        # Send tool outputs back to continue the turn
        response = client.responses.create(
            model="gpt-4o-mini",
            instructions=SYSTEM_INSTRUCTIONS,
            input=tool_outputs,
            tools=TOOLS,
            previous_response_id=response.id,
        )

    return response.output_text, response.id

if __name__ == "__main__":
    print("OpenAI Responses Agent started. Type 'exit' to quit.\n")
    prev_id = None

    while True:
        user_msg = input("You: ").strip()
        if user_msg.lower() in {"exit", "quit"}:
            break
        if not user_msg:
            continue

        reply, prev_id = chat_turn(user_msg, prev_id)
        print(f"Agent: {reply}\n")
