# pip install openai
import json
import time
import random
from datetime import datetime, timezone
from openai import OpenAI

client = OpenAI()
LOG_FILE = "agent_execution_trace.jsonl"

# Flaky simulated tool to demonstrate error handling & retries
def fetch_live_inventory(item_sku: str) -> str:
    """Simulated external API that occasionally fails."""
    if random.random() < 0.6:  # 60% simulated transient failure rate
        raise ConnectionError(f"Timeout connecting to inventory database for SKU {item_sku}")
    inventory = {"SKU-101": 42, "SKU-202": 0, "SKU-303": 15}
    if item_sku not in inventory:
        raise ValueError(f"Unknown SKU: {item_sku}")
    return json.dumps({"sku": item_sku, "stock": inventory[item_sku]})

TOOL_REGISTRY = {"fetch_live_inventory": fetch_live_inventory}

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "fetch_live_inventory",
            "description": "Get live warehouse stock count for an item SKU (e.g., SKU-101).",
            "parameters": {
                "type": "object",
                "properties": {"item_sku": {"type": "string"}},
                "required": ["item_sku"],
            },
        },
    }
]

class TracedAgent:
    def __init__(self, max_retries: int = 3, log_path: str = LOG_FILE):
        self.max_retries = max_retries
        self.log_path = log_path
        self.traces = []

    def _log_event(self, event: dict):
        event["timestamp"] = datetime.now(timezone.utc).isoformat()
        self.traces.append(event)
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")

    def execute_tool_with_retry(self, tool_name: str, args: dict) -> str:
        func = TOOL_REGISTRY.get(tool_name)
        if not func:
            err = f"Tool '{tool_name}' not found."
            self._log_event({"type": "tool_error", "tool": tool_name, "error": err})
            return err

        for attempt in range(1, self.max_retries + 1):
            start_time = time.perf_counter()
            try:
                output = func(**args)
                duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
                self._log_event({
                    "type": "tool_success",
                    "tool": tool_name,
                    "attempt": attempt,
                    "input": args,
                    "output": output,
                    "duration_ms": duration_ms,
                })
                return output
            except Exception as e:
                duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
                self._log_event({
                    "type": "tool_retry_error",
                    "tool": tool_name,
                    "attempt": attempt,
                    "input": args,
                    "error": str(e),
                    "duration_ms": duration_ms,
                })
                if attempt == self.max_retries:
                    return f"Failed after {self.max_retries} attempts: {e}"
                time.sleep(0.5 * attempt)  # Backoff delay

    def run(self, user_prompt: str) -> str:
        messages = [
            {"role": "system", "content": "You check warehouse stock using tools and report clearly."},
            {"role": "user", "content": user_prompt},
        ]
        self._log_event({"type": "agent_start", "input": user_prompt})

        for step in range(5):
            llm_start = time.perf_counter()
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                tools=TOOLS_SCHEMA,
            )
            llm_ms = round((time.perf_counter() - llm_start) * 1000, 2)
            msg = response.choices[0].message
            messages.append(msg)

            self._log_event({
                "type": "llm_step",
                "step": step + 1,
                "duration_ms": llm_ms,
                "has_tool_calls": bool(msg.tool_calls),
            })

            if not msg.tool_calls:
                self._log_event({"type": "agent_finish", "output": msg.content})
                return msg.content or ""

            for call in msg.tool_calls:
                args = json.loads(call.function.arguments)
                result = self.execute_tool_with_retry(call.function.name, args)
                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": result,
                })

        return "Agent stopped: maximum reasoning steps reached."

    def generate_report(self):
        total_time = sum(t.get("duration_ms", 0) for t in self.traces)
        tool_successes = [t for t in self.traces if t["type"] == "tool_success"]
        tool_errors = [t for t in self.traces if "error" in t["type"]]

        print("\n" + "=" * 45)
        print("AGENT EXECUTION REPORT")
        print("=" * 45)
        print(f"Log File Saved   : {self.log_path}")
        print(f"Total Events     : {len(self.traces)}")
        print(f"Successful Tools : {len(tool_successes)}")
        print(f"Tool Errors/Retry: {len(tool_errors)}")
        print(f"Total Latency    : {total_time:.2f} ms")
        print("=" * 45)

if __name__ == "__main__":
    # Clear previous log file for a clean run
    open(LOG_FILE, "w").close()

    agent = TracedAgent(max_retries=4)
    final_answer = agent.run("How many units of SKU-101 and SKU-303 are currently in stock?")
    print(f"\nFinal Response:\n{final_answer}")
    agent.generate_report()