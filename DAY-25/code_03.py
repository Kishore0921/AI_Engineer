# pip install openai
import base64
from datetime import datetime
from openai import OpenAI

client = OpenAI()

def generate_and_save_image(prompt: str, output_file: str):
    print("Generating image...")
    result = client.images.generate(
        model="gpt-image-1",
        prompt=prompt,
        size="1024x1024",
    )

    # Decode base64 image data and write to local file
    image_base64 = result.data[0].b64_json
    image_bytes = base64.b64decode(image_base64)

    with open(output_file, "wb") as f:
        f.write(image_bytes)

    print(f"Success! Image saved to: {output_file}")

if __name__ == "__main__":
    user_prompt = input("Describe the image you want to generate: ").strip()
    if not user_prompt:
        user_prompt = "A futuristic botanical garden inside a glass dome at sunset, digital art"

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"generated_{timestamp}.png"

    try:
        generate_and_save_image(user_prompt, filename)
    except Exception as e:
        print(f"Generation failed: {e}")