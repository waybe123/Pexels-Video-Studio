import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "cache" / "gpu_test"
OUTPUT = ROOT / "cache" / "authenticity_test" / "temporal_results.json"

results = []

for video_dir in sorted(SOURCE.iterdir()):
    if not video_dir.is_dir():
        continue

    frame_paths = sorted(video_dir.glob("frame_*.jpg"))

    if len(frame_paths) < 2:
        continue

    frames = []

    for path in frame_paths:
        image = cv2.imread(str(path))

        if image is None:
            continue

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, (256, 256))
        frames.append(gray)

    if len(frames) < 2:
        continue

    differences = []

    for first, second in zip(frames[:-1], frames[1:]):
        difference = cv2.absdiff(first, second)

        score = float(np.mean(difference) / 255.0)
        differences.append(score)

    result = {
        "video_id": video_dir.name,
        "frames": len(frames),
        "mean_frame_difference": round(float(np.mean(differences)), 5),
        "max_frame_difference": round(float(np.max(differences)), 5),
        "min_frame_difference": round(float(np.min(differences)), 5),
        "authenticity_decision": "unknown",
    }

    results.append(result)

    print(f"\nVIDEO: {video_dir.name}")
    print("Ortalama kare farkı:", result["mean_frame_difference"])
    print("En yüksek fark:", result["max_frame_difference"])
    print("En düşük fark:", result["min_frame_difference"])
    print("Gerçeklik kararı: UNKNOWN")

OUTPUT.write_text(
    json.dumps(results, indent=2, ensure_ascii=False),
    encoding="utf-8",
)

print("\n" + "=" * 50)
print("ZAMANSAL ANALİZ TAMAMLANDI")
print("Analiz edilen video:", len(results))
print("Sonuç dosyası:", OUTPUT)
print("=" * 50)
