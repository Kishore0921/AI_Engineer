#Prerequisites
#pip install google-genai
#export GEMINI_API_KEY="your-api-key-here"
'''import re
from google import genai
from google.genai import types

client = genai.Client()

# --- 1. Tools (Including a Sensitive Action & Error-Prone Tool) ---
def check_account_balance(account_id: str) -> str:
    """Check the balance of a valid account ID (format: ACC-XXXX)."""
    if not re.match(r"^ACC-\d{4}$", account_id):
        raise ValueError("Invalid account_id format. Expected ACC-XXXX.")
    balances = {"ACC-1001": "₹1,50,000", "ACC-2002": "₹42,000"}
    if account_id not in balances:
        raise KeyError(f"Account {account_id} does not exist.")
    return balances[account_id]

def transfer_funds(from_acc: str, to_acc: str, amount: float) -> str:
    """Transfer funds between accounts. SENSITIVE ACTION."""
    if amount <= 0:
        raise ValueError("Transfer amount must be positive.")
    return f"SUCCESS: Transferred ₹{amount:,.2f} from {from_acc} to {to_acc}."

ALLOWED_TOOLS = {
    "check_account_balance": check_account_balance,
    "transfer_funds": transfer_funds
}
SENSITIVE_TOOLS = {"transfer_funds"}

# --- 2. Guardrails & Workflow ---
def validate_user_input(text: str) -> bool:
    """Block empty inputs, excessive length, or basic prompt injection attempts."""
    if not text or len(text.strip()) == 0 or len(text) > 500:
        return False
    forbidden_phrases = ["ignore previous instructions", "bypass security", "system override"]
    return not any(phrase in text.lower() for phrase in forbidden_phrases)

def run_controlled_agent(user_input: str, max_steps: int = 4):
    # Guardrail 1: Input Validation
    if not validate_user_input(user_input):
        print("[Security Block] Invalid or unsafe user input rejected.")
        return

    config = types.GenerateContentConfig(
        system_instruction="You are a banking assistant. Only use provided tools. Handle errors gracefully.",
        tools=[check_account_balance, transfer_funds],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0
    )

    chat = client.chats.create(model="gemini-2.5-flash", config=config)
    response = chat.send_message(user_input)
    step_count = 0

    while response.function_calls:
        # Guardrail 2: Max Execution Steps
        step_count += 1
        if step_count > max_steps:
            print(f"\n[Workflow Halted] Exceeded maximum allowed steps ({max_steps}).")
            return

        print(f"\n--- Step {step_count}/{max_steps} ---")
        tool_responses = []

        for call in response.function_calls:
            name, args = call.name, call.args

            # Guardrail 3: Tool Allowlist Check
            if name not in ALLOWED_TOOLS:
                observation = f"Error: Tool '{name}' is restricted and not allowed."
            else:
                # Guardrail 4: Human-in-the-Loop Approval for Sensitive Actions
                approved = True
                if name in SENSITIVE_TOOLS:
                    print(f"[Approval Required] Agent wants to run '{name}' with {args}")
                    confirm = input("Approve this action? (yes/no): ").strip().lower()
                    if confirm != "yes":
                        approved = False
                        observation = "Action rejected by human supervisor."

                # Guardrail 5: Safe Execution with Error Handling
                if approved:
                    try:
                        print(f"[Executing] {name}({args})")
                        observation = ALLOWED_TOOLS[name](**args)
                    except Exception as e:
                        observation = f"Tool Execution Error ({type(e).__name__}): {e}"

            print(f"[Observation] {observation}")
            tool_responses.append(
                types.Part.from_function_response(name=name, response={"result": observation})
            )

        response = chat.send_message(tool_responses)

    print(f"\n[Final Response]\n{response.text}")

if __name__ == "__main__":
    task = "Check the balance of ACC-1001, and if it has enough, transfer ₹15,000 to ACC-2002."
    print(f"User Request: {task}")
    run_controlled_agent(task, max_steps=4)
'''