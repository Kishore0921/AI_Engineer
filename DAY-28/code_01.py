# Prerequisites & Setup
# pip install langchain-openai langchain-core llama-index llama-index-multi-modal-llms-openai llama-index-embeddings-clip opencv-python openai moviepy
# export OPENAI_API_KEY="your-api-key-here"
'''
import base64
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI


def encode_image(image_path: str) -> str:
    """Encodes a local image file into a base64 string."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def analyze_image(image_path: str, prompt: str) -> str:
    # Initialize a vision-capable model
    llm = ChatOpenAI(model="gpt-4o", max_tokens=1024)

    base64_image = encode_image(image_path)

    # Construct a multimodal message containing both text and image data
    message = HumanMessage(
        content=[
            {"type": "text", "text": prompt},
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
            },
        ]
    )

    response = llm.invoke([message])
    return response.content


if __name__ == "__main__":
    # Replace with the path to your sample image
    sample_image = "sample_chart.jpg"
    user_question = (
        "Explain what is happening in this image and highlight any key trends."
    )

    try:
        explanation = analyze_image(sample_image, user_question)
        print("AI Response:\n", explanation)
    except FileNotFoundError:
        print(f"Error: Please place an image at '{sample_image}' to run.")
'''