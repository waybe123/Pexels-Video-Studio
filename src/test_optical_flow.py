import json
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
import requests

ROOT = Path(__file__).resolve().parents[1]
DISCOVERED = ROOT / "cache/discovered.json"
OUTPUT = ROOT / "cache/authenticity_test/optical_flow_results.json"

TEST_IDS = {7875596, 39499024, 26256029}

videos = json.loads(DISCOVERED.read_text(encoding="utf-8"))
session = requests.Session()

results = []

for video in videos:
    if video["id"] not in TEST_IDS:
        continue

    video_id = video["id"]
    files = [
        f for f in video["video_files"]
        if f.get("link")
        and f.get("width")
        and f.get("height")
    ]

    if not files:
        continue

    selected = min(
        files,
        key=lambda f: f["width"] * f["height"]
    )

    print(f"\nVIDEO {video_id} hazırlanıyor...", flush=True)

    try:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "preview.mp4"
            frames_dir = Path(tmp) / "frames"
            frames_dir.mkdir()

            with session.get(
                selected["link"],
                stream=True,
                timeout=(15, 60)
            ) as response:
                response.raise_for_status()

                with source.open("wb") as output:
                    for chunk in response.iter_content(1024 * 1024):
                        if chunk:
                            output.write(chunk)

            subprocess.run(
                [
                    "ffmpeg", "-hide_banner",
                    "-loglevel", "error",
                    "-y", "-i", str(source),
                    "-vf", "fps=5,scale=320:180",
                    str(frames_dir / "%05d.jpg")
                ],
                check=True,
                timeout=120
            )

            frame_paths = sorted(frames_dir.glob("*.jpg"))
            previous = None
            motion_scores = []

            for path in frame_paths:
                frame = cv2.imread(str(path))
                if frame is None:
                    continue

                gray = cv2.cvtColor(
                    frame, cv2.COLOR_BGR2GRAY
                )

                if previous is not None:
                    flow = cv2.calcOpticalFlowFarneback(
                        previous,
                        gray,
                        None,
                        0.5, 3, 15, 3, 5, 1.2, 0
                    )

                    magnitude, _ = cv2.cartToPolar(
                        flow[..., 0],
                        flow[..., 1]
                    )

                    motion_scores.append(
                        float(np.mean(magnitude))
                    )

                previous = gray

            if not motion_scores:
                print("Yeterli kare yok.")
                continue

            result = {
                "video_id": video_id,
                "frames": len(frame_paths),
                "mean_motion": round(
                    float(np.mean(motion_scores)), 5
                ),
                "motion_std": round(
                    float(np.std(motion_scores)), 5
                ),
                "max_motion": round(
                    float(np.max(motion_scores)), 5
                ),
                "authenticity_decision": "unknown"
            }

            results.append(result)

            print("Kare:", result["frames"])
            print("Ortalama hareket:", result["mean_motion"])
            print("Hareket değişkenliği:", result["motion_std"])
            print("En yüksek hareket:", result["max_motion"])
            print("Gerçeklik kararı: UNKNOWN")

    except Exception as exc:
        print(
            f"HATA {video_id}: "
            f"{type(exc).__name__}: {exc}",
            flush=True
        )

OUTPUT.write_text(
    json.dumps(
        results,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print("\n" + "=" * 50)
print("OPTİK AKIŞ TESTİ TAMAMLANDI")
print("Analiz edilen video:", len(results))
print("Sonuç dosyası:", OUTPUT)
print("=" * 50)
