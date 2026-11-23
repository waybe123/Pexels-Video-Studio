import json
from pathlib import Path

import torch
from PIL import Image
from transformers import AutoModel, AutoProcessor

ROOT = Path(__file__).resolve().parents[1]
FRAME_ROOT = ROOT / "cache" / "gpu_test"
MODEL_NAME = "google/siglip-base-patch16-224"

if not torch.cuda.is_available():
    raise SystemExit("HATA: CUDA GPU bulunamadı.")

DEVICE = "cuda"

print("GPU:", torch.cuda.get_device_name(0))
print("SigLIP yükleniyor...", flush=True)

processor = AutoProcessor.from_pretrained(MODEL_NAME)
model = AutoModel.from_pretrained(MODEL_NAME).to(DEVICE).eval()

CATEGORIES = {
    "GENERAL_CAR": [
        "This is a photo of a car.",
        "A photograph of an automobile.",
        "A passenger vehicle on a road.",
        "A sedan driving on a street.",
        "A vehicle photographed outdoors.",
        "A car seen from a distance.",
    ],
    "BMW": [
        "This is a photo of a BMW.",
        "A BMW sedan driving on a road.",
        "A black BMW car.",
        "A blue BMW sports car.",
        "The front of a BMW automobile.",
        "A BMW vehicle seen from a distance.",
    ],
    "MERCEDES": [
        "This is a photo of a Mercedes-Benz.",
        "A Mercedes-Benz sedan.",
        "The front of a Mercedes car.",
    ],
    "PORSCHE": [
        "This is a photo of a Porsche.",
        "A Porsche sports car.",
        "The front of a Porsche automobile.",
    ],
    "DRIVING": [
        "A car driving on a road.",
        "A moving vehicle on a highway.",
        "A sedan driving outdoors.",
    ],
    "CLOSEUP": [
        "A close-up photograph of a car.",
        "The front grille of an automobile.",
        "A close-up view of a car logo.",
    ],
    "INTERIOR": [
        "The interior of a car.",
        "A car dashboard and steering wheel.",
        "The inside of a luxury automobile.",
    ],
    "NON_CAR": [
        "A landscape without vehicles.",
        "A forest with trees.",
        "A person sitting in a room.",
        "An empty beach with ocean waves.",
    ],
}

prompts = []
prompt_categories = []

for category, descriptions in CATEGORIES.items():
    for description in descriptions:
        prompts.append(description)
        prompt_categories.append(category)

results = []

for video_dir in sorted(FRAME_ROOT.iterdir()):
    if not video_dir.is_dir():
        continue

    frame_paths = sorted(video_dir.glob("frame_*.jpg"))

    if not frame_paths:
        continue

    images = []

    for path in frame_paths:
        with Image.open(path) as img:
            images.append(img.convert("RGB"))

    inputs = processor(
        text=prompts,
        images=images,
        padding="max_length",
        return_tensors="pt",
    ).to(DEVICE)

    with torch.inference_mode():
        outputs = model(**inputs)
        scores = torch.sigmoid(
            outputs.logits_per_image
        ).float().cpu()

    category_results = {}

    for category in CATEGORIES:
        indices = [
            i for i, name in enumerate(prompt_categories)
            if name == category
        ]

        category_scores = scores[:, indices]

        # Her kare için en güçlü açıklama
        frame_scores = category_scores.max(dim=1).values

        category_results[category] = {
            "mean": round(frame_scores.mean().item(), 4),
            "max": round(frame_scores.max().item(), 4),
            "min": round(frame_scores.min().item(), 4),
            "frames": [
                round(value, 4)
                for value in frame_scores.tolist()
            ],
        }

    print("\n" + "=" * 65)
    print("VIDEO:", video_dir.name)
    print("=" * 65)

    for category, values in category_results.items():
        print(
            f"{category:12s} "
            f"ORT={values['mean']:.4f} "
            f"MAX={values['max']:.4f} "
            f"MIN={values['min']:.4f}"
        )

    results.append({
        "video_id": video_dir.name,
        "frames_analyzed": len(images),
        "categories": category_results,
    })

output = ROOT / "cache" / "siglip_v2_results.json"

output.write_text(
    json.dumps(results, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print("\n" + "=" * 65)
print("SIGLIP V2 TESTI TAMAMLANDI")
print("Analiz edilen video:", len(results))
print("Sonuc dosyasi:", output)
print("=" * 65)
