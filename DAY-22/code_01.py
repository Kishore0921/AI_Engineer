#Prerequisites
#pip install google-genai
#export GEMINI_API_KEY="your-api-key-here"
'''
from google import genai
from google.genai import types

class BasicAgent:
    def __init__(self, role: str, instructions: str):
        self.client = genai.Client()
        self.system_prompt = f"Role: {role}\nInstructions: {instructions}"
        # Use chats to maintain task context across turns
        self.chat = self.client.chats.create(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                temperature=0.3,
            )
        )

    def execute_task(self, task: str) -> str:
        response = self.chat.send_message(task)
        return response.text

if __name__ == "__main__":
    agent = BasicAgent(
        role="Senior Technical Project Manager",
        instructions=(
            "Break down user tasks into actionable, numbered steps. "
            "Keep explanations concise, highlight potential blockers, and end with a clear next action."
        )
    )

    print("Basic Task Agent initialized. Type 'exit' to quit.")
    while True:
        user_task = input("\nTask: ")
        if user_task.lower() in ["exit", "quit"]:
            break
        result = agent.execute_task(user_task)
        print(f"\nAgent:\n{result}")
'''