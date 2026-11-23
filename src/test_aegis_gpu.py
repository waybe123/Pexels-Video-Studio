import sys
import json
import tempfile
from pathlib import Path

import requests
import torch

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "models/aegis/repository"
CHECKPOINT = ROOT / "models/aegis/checkpoints/phase2/checkpoint_best.pt"
DISCOVERED = ROOT / "cache/discovered.json"
OUTPUT = ROOT / "cache/authenticity_test/aegis_first_result.json"

sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "src" / "branches"))

from src.branches.detector_model import VideoForensicsDetector
from src.branches.inference import analyze_video

VIDEO_ID = 7875596

assert CHECKPOINT.is_file(), "AEGIS checkpoint bulunamadı!"

device = torch.device("cuda:0")

print("GPU:", torch.cuda.get_device_name(0), flush=True)
print("AEGIS modeli yükleniyor...", flush=True)

model = VideoForensicsDetector(freeze_dino=True).to(device)

checkpoint = torch.load(
    CHECKPOINT,
    map_location="cpu",
    weights_only=True
)

model.load_state_dict(
    checkpoint["model_state"],
    strict=True
)

model.eval()

print("AEGIS modeli başarıyla yüklendi.", flush=True)

videos = json.loads(DISCOVERED.read_text(encoding="utf-8"))

video = next(
    (v for v in videos if v["id"] == VIDEO_ID),
    None
)

assert video is not None, "Video keşif listesinde bulunamadı!"

files = [
    f for f in video["video_files"]
    if f.get("link") and f.get("width") and f.get("height")
]

assert files, "Uygun video önizlemesi bulunamadı!"

selected = min(
    files,
    key=lambda f: f["width"] * f["height"]
)

print(f"Video {VIDEO_ID} hazırlanıyor...", flush=True)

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

    print("GPU analizi başlıyor...", flush=True)

    with torch.inference_mode():
        result, _ = analyze_video(
            str(video_path),
            model,
            device
        )

result["video_id"] = VIDEO_ID
result["authenticity_decision"] = "manual_review"
result["model"] = "AEGIS"

result.pop("video_path", None)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
OUTPUT.write_text(
    json.dumps(result, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("\n" + "=" * 55)
print("AEGIS İLK GPU TEST SONUCU")
print("=" * 55)

for key in [
    "video_id",
    "ai_probability",
    "pixel_prob",
    "motion_prob",
    "disagreement",
    "smoothness",
    "elapsed_sec",
    "authenticity_decision"
]:
    print(f"{key}: {result.get(key)}")

print("\nSonuç dosyası:", OUTPUT)
print("=" * 55)
