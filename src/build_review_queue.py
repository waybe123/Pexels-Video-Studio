import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache"

def read_json(path, default):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return default

discovered = read_json(CACHE / "discovered.json", [])
aegis_batch = read_json(
    CACHE / "authenticity_test/aegis_batch_results.json", []
)
aegis_first = read_json(
    CACHE / "authenticity_test/aegis_first_result.json", {}
)
siglip = read_json(
    CACHE / "siglip_v2_results.json", []
)

aegis_map = {
    item["video_id"]: item
    for item in aegis_batch
}

if isinstance(aegis_first, dict) and aegis_first.get("video_id"):
    aegis_map[aegis_first["video_id"]] = aegis_first

siglip_map = {}

if isinstance(siglip, list):
    for item in siglip:
        if isinstance(item, dict) and "video_id" in item:
            siglip_map[item["video_id"]] = item

queue = []

for video in discovered:
    video_id = video["id"]

    if video_id not in aegis_map:
        continue

    detection = aegis_map[video_id]

    queue.append({
        "video_id": video_id,
        "source": "pexels",
        "url": video.get("url"),
        "duration": video.get("duration"),
        "width": video.get("width"),
        "height": video.get("height"),
        "ai_score": detection.get("ai_probability"),
        "pixel_score": detection.get("pixel_prob"),
        "motion_score": detection.get("motion_prob"),
        "disagreement": detection.get("disagreement"),
        "siglip": siglip_map.get(video_id),
        "authenticity_status": "unverified",
        "review_status": "pending",
        "download_approved": False
    })

output = CACHE / "review_queue.json"

output.write_text(
    json.dumps(queue, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("=" * 50)
print("İNCELEME KUYRUĞU HAZIR")
print("Video sayısı:", len(queue))

for item in queue:
    print(
        "Video:", item["video_id"],
        "| AI skoru:", round(item["ai_score"], 5),
        "| Durum:", item["review_status"],
        "| İndirme onayı:", item["download_approved"]
    )

print("Dosya:", output)
print("=" * 50)
