import json
from pathlib import Path

import torch
from PIL import Image
from transformers import AutoModel, AutoProcessor

ROOT = Path(__file__).resolve().parents[1]
FRAME_ROOT = ROOT / "cache" / "gpu_test"
MODEL_NAME = "google/siglip-base-patch16-224"

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print("GPU:", torch.cuda.get_device_name(0) if DEVICE == "cuda" else "CPU")
print("Model yükleniyor:", MODEL_NAME, flush=True)

processor = AutoProcessor.from_pretrained(MODEL_NAME)
model = AutoModel.from_pretrained(MODEL_NAME).to(DEVICE).eval()

# Bu test otomotiv kategorisine ait.
# Daha sonra kategorileri web arayüzünden dinamik seçeceğiz.
PROMPTS = [
    "A video frame of a BMW car.",
    "A video frame of a Mercedes-Benz car.",
    "A video frame of a Porsche sports car.",
    "A video frame of a car driving on a road.",
    "A video frame of a car interior.",
    "A video frame of a natural landscape without any cars.",
    "A video frame of people indoors without any cars.",
]

video_results = []

for video_dir in sorted(FRAME_ROOT.iterdir()):
    if not video_dir.is_dir():
        continue

    frame_paths = sorted(video_dir.glob("frame_*.jpg"))
    if not frame_paths:
        continue

    print(f"\nVIDEO ID: {video_dir.name}", flush=True)

    images = []

    for path in frame_paths:
        with Image.open(path) as img:
            images.append(img.convert("RGB"))

    inputs = processor(
        text=PROMPTS,
        images=images,
        padding="max_length",
        return_tensors="pt",
    ).to(DEVICE)

    with torch.inference_mode():
        outputs = model(**inputs)

        # Her kare için metinlerle eşleşme skorları
        scores = torch.sigmoid(outputs.logits_per_image)
        scores = scores.float().cpu()

    # Kare bazında BMW ve genel otomobil skorları
    print("  KARE BAZINDA:")
    for i, frame_scores in enumerate(scores, 1):
        print(
            f"    Kare {i}: "
            f"BMW={frame_scores[0].item():.4f} | "
            f"Mercedes={frame_scores[1].item():.4f} | "
            f"Porsche={frame_scores[2].item():.4f} | "
            f"Surus={frame_scores[3].item():.4f}"
        )

    # Karelerin ortalama skorları
    avg_scores = scores.mean(dim=0)

    ranking = sorted(
        zip(PROMPTS, avg_scores.tolist()),
        key=lambda x: x[1],
        reverse=True,
    )

    for prompt, score in ranking:
        print(f"  {score:.4f} | {prompt}")

    best_prompt, best_score = ranking[0]

    video_results.append({
        "video_id": video_dir.name,
        "frames_analyzed": len(images),
        "best_match": best_prompt,
        "best_score": round(best_score, 4),
        "scores": {
            prompt: round(score, 4)
            for prompt, score in ranking
        },
    })

output = ROOT / "cache" / "siglip_test_results.json"
output.write_text(
    json.dumps(video_results, indent=2, ensure_ascii=False),
    encoding="utf-8",
)

print("\n" + "=" * 55)
print("SIGLIP GPU TESTİ TAMAMLANDI")
print("Analiz edilen video:", len(video_results))
print("Sonuç dosyası:", output)
print("=" * 55)
