import os
import json
import time
import argparse
from pathlib import Path

import requests
from dotenv import load_dotenv
from config.automotive import AUTOMOTIVE_QUERIES

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

API_KEY = os.getenv("PEXELS_API_KEY")
API_URL = "https://api.pexels.com/videos/search"

def discover(
    queries, pages, min_duration, max_duration, min_width,
    api_key=None
):
    key = api_key or os.getenv("PEXELS_API_KEY")

    if not key:
        raise ValueError("Pexels API anahtarı gerekli.")

    session = requests.Session()
    session.headers.update({"Authorization": key})

    found = {}
    requests_used = 0

    for query in queries:
        print(f"\nARAMA: {query}", flush=True)

        for page in range(1, pages + 1):
            try:
                response = session.get(
                    API_URL,
                    params={
                        "query": query,
                        "page": page,
                        "per_page": 80,
                    },
                    timeout=30,
                )
                requests_used += 1

                if response.status_code == 429:
                    print("API limiti doldu. Arama durduruldu.")
                    return found, requests_used

                response.raise_for_status()
                data = response.json()
                videos = data.get("videos", [])

                if not videos:
                    break

                added = 0

                for video in videos:
                    video_id = video.get("id")
                    duration = video.get("duration") or 0

                    if not video_id:
                        continue

                    if not min_duration <= duration <= max_duration:
                        continue

                    files = [
                        f for f in video.get("video_files", [])
                        if f.get("link")
                        and f.get("width")
                        and f.get("height")
                        and f.get("width") >= min_width
                    ]

                    if not files:
                        continue

                    if video_id in found:
                        continue

                    files.sort(
                        key=lambda f: (
                            f.get("width", 0) * f.get("height", 0)
                        ),
                        reverse=True,
                    )

                    found[video_id] = {
                        "id": video_id,
                        "query": query,
                        "duration": duration,
                        "width": video.get("width"),
                        "height": video.get("height"),
                        "url": video.get("url"),
                        "image": video.get("image"),
                        "video_files": files,
                        "status": "discovered",
                    }
                    added += 1

                print(
                    f"Sayfa {page}: {len(videos)} sonuç, "
                    f"{added} yeni uygun video | "
                    f"Toplam: {len(found)}",
                    flush=True,
                )

                if not data.get("next_page"):
                    break

                time.sleep(0.5)

            except requests.RequestException as exc:
                print(f"API hatası: {type(exc).__name__}: {exc}")
                break

    return found, requests_used


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["default", "automotive"],
        default="default",
    )
    parser.add_argument(
        "--queries",
        nargs="+",
        default=[
            "BMW",
            "Mercedes Benz",
            "Porsche",
        ],
    )
    parser.add_argument("--pages", type=int, default=2)
    parser.add_argument("--min-duration", type=int, default=5)
    parser.add_argument("--max-duration", type=int, default=120)
    parser.add_argument("--min-width", type=int, default=1280)

    args = parser.parse_args()

    if args.pages < 1:
        parser.error("--pages en az 1 olmalı.")

    queries = (
        AUTOMOTIVE_QUERIES
        if args.mode == "automotive"
        else args.queries
    )

    videos, requests_used = discover(
        queries,
        args.pages,
        args.min_duration,
        args.max_duration,
        args.min_width,
    )

    output = ROOT / "cache" / "discovered.json"
    output.parent.mkdir(parents=True, exist_ok=True)

    output.write_text(
        json.dumps(
            list(videos.values()),
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("\n" + "=" * 50)
    print("ARAMA TAMAMLANDI")
    print("API istekleri:", requests_used)
    print("Benzersiz uygun videolar:", len(videos))
    print("Sonuç dosyası:", output)
    print("=" * 50)


if __name__ == "__main__":
    main()
