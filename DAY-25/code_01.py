# pip install torch torchvision pillow
'''
import sys
from PIL import Image
import torch
from torchvision.models import resnet50, ResNet50_Weights

def classify_image(image_path: str):
    # 1. Load pretrained weights and model
    weights = ResNet50_Weights.DEFAULT
    model = resnet50(weights=weights)
    model.eval()

    # 2. Load and preprocess the image
    preprocess = weights.transforms()
    image = Image.open(image_path).convert("RGB")
    input_tensor = preprocess(image).unsqueeze(0)  # Add batch dimension

    # 3. Run inference
    with torch.no_grad():
        prediction = model(input_tensor).squeeze(0).softmax(0)

    # 4. Get top-3 predicted categories
    top_probs, top_ids = torch.topk(prediction, 3)
    categories = weights.meta["categories"]

    print(f"\nPredictions for '{image_path}':")
    for prob, class_id in zip(top_probs, top_ids):
        label = categories[class_id.item()]
        confidence = prob.item() * 100
        print(f"  - {label}: {confidence:.2f}%")

if __name__ == "__main__":
    img_path = sys.argv[1] if len(sys.argv) > 1 else "sample.jpg"
    try:
        classify_image(img_path)
    except FileNotFoundError:
        print(f"Error: File '{img_path}' not found. Pass an image path: python Image_Classification.py path/to/image.jpg")
        '''