#Prerequisites & Setup
#pip install openai requests
#export OPENAI_API_KEY="your-api-key-here"
import os
import sys
from openai import OpenAI

client = OpenAI()


def read_code_with_lines(file_path: str) -> str:
    """Reads a Python file and prepends line numbers for accurate review."""
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    return "".join(f"{idx + 1}: {line}" for idx, line in enumerate(lines))


def review_code(file_path: str) -> str:
    """Sends source code to an LLM for bug detection and improvement suggestions."""
    numbered_code = read_code_with_lines(file_path)

    system_prompt = (
        "You are a senior Python software engineer performing a strict code review. "
        "Analyze the provided code and output a structured Markdown report with:\n"
        "1. **Critical Bugs & Edge Cases** (cite exact line numbers)\n"
        "2. **Security & Performance Issues**\n"
        "3. **Readability & Pythonic Improvements**\n"
        "4. **Refactored Snippet** (if applicable)"
    )

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Review this Python file (`{os.path.basename(file_path)}`):\n\n```python\n{numbered_code}\n```",
            },
        ],
        temperature=0.2,
    )
    return response.choices.message.content


if __name__ == "__main__":
    # Accept file path via CLI argument or default to reviewing itself
    target_file = sys.argv if len(sys.argv) > 1 else __file__

    if not os.path.exists(target_file):
        print(f"Error: File '{target_file}' not found.")
        sys.exit(1)

    print(f"Analyzing '{target_file}'...\n")
    report = review_code(target_file)
    print(report)
