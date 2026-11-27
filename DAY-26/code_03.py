# pip install transformers torch pillow
import os
import time
from PIL import Image
import torch
from transformers import (
    BlipProcessor,
    BlipForConditionalGeneration,
    CLIPProcessor,
    CLIPModel,
)

CANDIDATE_LABELS = [
    "a photo of a dog",
    "a photo of a cat",
    "a photo of a car or vehicle",
    "a photo of a person or people",
    "a scenic landscape or nature",
    "food or a meal on a plate",
]

def run_comparison(image_paths: list[str]):
    print("Loading BLIP and CLIP models...")
    blip_processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
    blip_model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

    clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
    clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")

    records = []

    for path in image_paths:
        if not os.path.exists(path):
            print(f"Skipping missing file: {path}")
            continue

        image = Image.open(path).convert("RGB")

        # 1. Benchmark BLIP (Generative Captioning)
        t0 = time.perf_counter()
        blip_inputs = blip_processor(images=image, return_tensors="pt")
        with torch.no_grad():
            out = blip_model.generate(**blip_inputs, max_new_tokens=40)
        blip_caption = blip_processor.decode(out[0], skip_special_tokens=True)
        blip_ms = round((time.perf_counter() - t0) * 1000, 2)

        # 2. Benchmark CLIP (Zero-Shot Label Matching)
        t0 = time.perf_counter()
        clip_inputs = clip_processor(text=CANDIDATE_LABELS, images=image, return_tensors="pt", padding=True)
        with torch.no_grad():
            outputs = clip_model(**clip_inputs)
            probs = outputs.logits_per_image.softmax(dim=1)[0]
        best_idx = probs.argmax().item()
        clip_match = f"{CANDIDATE_LABELS[best_idx]} ({probs[best_idx].item() * 100:.1f}%)"
        clip_ms = round((time.perf_counter() - t0) * 1000, 2)

        records.append({
            "image": os.path.basename(path),
            "blip_out": blip_caption,
            "blip_ms": blip_ms,
            "clip_out": clip_match,
            "clip_ms": clip_ms,
        })

    # Print Report
    print("\n" + "=" * 75)
    print("VISION MODEL COMPARISON REPORT: BLIP vs. CLIP")
    print("=" * 75)
    if not records:
        print("No valid images found. Add sample images and update `SAMPLE_IMAGES`.")
        return

    for r in records:
        print(f"\nImage: {r['image']}")
        print(f"  [BLIP | {r['blip_ms']} ms] Caption : {r['blip_out']}")
        print(f"  [CLIP | {r['clip_ms']} ms] Top Match: {r['clip_out']}")

    print("\n" + "-" * 75)
    print("ARCHITECTURAL SUMMARY (STRENGTHS & LIMITATIONS)")
    print("-" * 75)
    print("BLIP (Bootstrapping Language-Image Pre-training):")
    print("  + Strengths  : Generates open-ended natural language descriptions without predefined labels.")
    print("  - Limitations: Slower inference due to autoregressive token generation; can hallucinate details.")
    print("\nCLIP (Contrastive Language-Image Pre-training):")
    print("  + Strengths  : Very fast single-pass encoding; ideal for zero-shot classification & image search.")
    print("  - Limitations: Cannot generate free-form text; accuracy depends heavily on candidate label phrasing.")
    print("=" * 75)

if __name__ == "__main__":
    SAMPLE_IMAGES = ["sample1.jpg", "sample2.jpg"]
    run_comparison(SAMPLE_IMAGES)