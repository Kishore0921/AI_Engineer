# pip install openai
import base64
import mimetypes
from openai import OpenAI

client = OpenAI()

def encode_image(image_path: str) -> tuple[str, str]:
    mime_type, _ = mimetypes.guess_type(image_path)
    mime_type = mime_type or "image/jpeg"
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8"), mime_type

def analyze_image(image_path: str):
    base64_img, mime_type = encode_image(image_path)
    image_payload = {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{base64_img}"}}

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Provide a clear, detailed description of this image."},
                image_payload,
            ],
        }
    ]

    print("\nAnalyzing image...")
    response = client.chat.completions.create(model="gpt-4o-mini", messages=messages, max_tokens=400)
    description = response.choices[0].message.content
    print(f"\nImage Description:\n{description}\n")

    messages.append({"role": "assistant", "content": description})

    # Interactive Q&A loop
    while True:
        question = input("Ask a question about the image (or type 'exit'): ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if not question:
            continue

        messages.append({"role": "user", "content": question})
        reply = client.chat.completions.create(model="gpt-4o-mini", messages=messages, max_tokens=300)
        answer = reply.choices[0].message.content
        messages.append({"role": "assistant", "content": answer})
        print(f"\nAnswer:\n{answer}\n")

if __name__ == "__main__":
    path = input("Enter image path (e.g., photo.jpg): ").strip()
    try:
        analyze_image(path)
    except FileNotFoundError:
        print(f"Error: File '{path}' not found.")