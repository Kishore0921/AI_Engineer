# pip install transformers torch pillow
import sys
from PIL import Image
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration

def generate_caption(image_path: str) -> str:
    model_id = "Salesforce/blip-image-captioning-base"
    print(f"Loading {model_id}...")

    processor = BlipProcessor.from_pretrained(model_id)
    model = BlipForConditionalGeneration.from_pretrained(model_id)

    image = Image.open(image_path).convert("RGB")
    inputs = processor(images=image, return_tensors="pt")

    with torch.no_grad():
        output_ids = model.generate(**inputs, max_new_tokens=50)

    caption = processor.decode(output_ids[0], skip_special_tokens=True)
    return caption.capitalize()

if __name__ == "__main__":
    img_path = sys.argv[1] if len(sys.argv) > 1 else "sample.jpg"
    try:
        result = generate_caption(img_path)
        print(f"\nImage: {img_path}")
        print(f"Generated Caption: {result}")
    except FileNotFoundError:
        print(f"Error: '{img_path}' not found. Run with: python HuggingFace_Image_Caption.py path/to/image.jpg")
