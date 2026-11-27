#pip install openai
import base64
import mimetypes
from openai import OpenAI

client = OpenAI()

def encode_image(image_path: str) -> tuple[str, str]:
    mime_type, _ = mimetypes.guess_type(image_path)
    mime_type = mime_type or "image/jpeg"
    with open(image_path, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode("utf-8")
    return encoded, mime_type

def ask_about_image(image_path: str, question: str) -> str:
    base64_image, mime_type = encode_image(image_path)

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": question},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime_type};base64,{base64_image}"},
                    },
                ],
            }
        ],
        max_tokens=300,
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    image_path = input("Enter path to image (e.g., photo.jpg): ").strip()
    question = input("Enter your question about the image: ").strip()

    try:
        answer = ask_about_image(image_path, question)
        print(f"\nAnswer:\n{answer}")
    except FileNotFoundError:
        print(f"Error: Could not find '{image_path}'.")
    except Exception as e:
        print(f"API Error: {e}")