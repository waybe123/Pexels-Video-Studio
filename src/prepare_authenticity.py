import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DISCOVERED = ROOT / "cache" / "discovered.json"
OUTPUT = ROOT / "cache" / "authenticity_test" / "manifest.json"

videos = json.loads(DISCOVERED.read_text(encoding="utf-8"))

test_ids = {7875596, 39499024, 26256029}

items = []

for video in videos:
    if video["id"] not in test_ids:
        continue

    items.append({
        "video_id": video["id"],
        "source": "pexels",
        "url": video["url"],
        "duration": video["duration"],
        "authenticity_label": "unknown",
        "authenticity_status": "pending",
        "visual_analysis": None,
        "temporal_analysis": None,
        "final_decision": "manual_review",
    })

OUTPUT.write_text(
    json.dumps(items, indent=2, ensure_ascii=False),
    encoding="utf-8",
)

print("GERÇEKLİK ANALİZİ HAZIR")
print("Video sayısı:", len(items))

for item in items:
    print(
        f"Video {item['video_id']} | "
        f"Etiket: {item['authenticity_label']} | "
        f"Karar: {item['final_decision']}"
    )

print("Manifest:", OUTPUT)
