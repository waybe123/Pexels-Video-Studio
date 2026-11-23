import sys
import json
import tempfile
from pathlib import Path

import requests
import torch

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "models/aegis/repository"
CHECKPOINT = ROOT / "models/aegis/checkpoints/phase2/checkpoint_best.pt"
OUTPUT = ROOT / "cache/authenticity_test/aegis_batch_results.json"

for path in [REPO, REPO / "src", REPO / "src" / "branches"]:
    sys.path.insert(0, str(path))

from src.branches.detector_model import VideoForensicsDetector
from src.branches.inference import analyze_video

device = torch.device("cuda:0")

print("GPU:", torch.cuda.get_device_name(0), flush=True)
print("AEGIS yükleniyor...", flush=True)

model = VideoForensicsDetector(freeze_dino=True).to(device)

checkpoint = torch.load(
    CHECKPOINT,
    map_location="cpu",
    weights_only=True
)

model.load_state_dict(checkpoint["model_state"], strict=True)
model.eval()

print("Model hazır.", flush=True)

videos = json.loads(
    (ROOT / "cache/discovered.json").read_text(encoding="utf-8")
)

results = []

for video_id in [39499024, 26256029]:
    print(f"\nVIDEO {video_id}", flush=True)

    video = next(
        (v for v in videos if v["id"] == video_id),
        None
    )

    if video is None:
        print("Video bulunamadı.")
        continue

    files = [
        f for f in video["video_files"]
        if f.get("link") and f.get("width") and f.get("height")
    ]

    if not files:
        print("Video dosyası bulunamadı.")
        continue

    selected = min(
        files,
        key=lambda f: f["width"] * f["height"]
    )

    try:
        with tempfile.TemporaryDirectory() as temp:
            video_path = Path(temp) / "preview.mp4"

            with requests.get(
                selected["link"],
                stream=True,
                timeout=(15, 90)
            ) as response:
                response.raise_for_status()

                with video_path.open("wb") as output:
                    for chunk in response.iter_content(1024 * 1024):
                        if chunk:
                            output.write(chunk)

            with torch.inference_mode():
                result, _ = analyze_video(
                    str(video_path),
                    model,
                    device
                )

        result.pop("video_path", None)
        result["video_id"] = video_id
        result["authenticity_decision"] = "manual_review"

        results.append(result)

        print("AI skoru:", round(result["ai_probability"], 6))
        print("Görüntü skoru:", round(result["pixel_prob"], 6))
        print("Hareket skoru:", round(result["motion_prob"], 6))
        print("Analiz süresi:", round(result["elapsed_sec"], 2), "sn")

    except Exception as exc:
        print("HATA:", type(exc).__name__, str(exc))

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

OUTPUT.write_text(
    json.dumps(results, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("\n" + "=" * 50)
print("AEGIS TOPLU TEST TAMAMLANDI")
print("Analiz edilen video:", len(results))
print("Sonuç dosyası:", OUTPUT)
print("=" * 50)
