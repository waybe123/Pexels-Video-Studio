import time
import requests

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config.automotive import AUTOMOTIVE_QUERIES

PEXELS_URL = "https://api.pexels.com/videos/search"

RESOLUTIONS = {
    "720p": (1280, 720),
    "1080p": (1920, 1080),
    "4K": (3840, 2160),
}


def search_automotive(
    api_key,
    target_count=100,
    quality="1080p",
    pages_per_query=3,
    min_duration=5,
    max_duration=120,
    progress_callback=None,
):
    if not api_key or not api_key.strip():
        raise ValueError("Pexels API key is required.")

    if quality not in RESOLUTIONS:
        raise ValueError("Unsupported resolution.")

    target_count = int(target_count)

    if target_count < 1:
        raise ValueError("Target count must be positive.")

    min_width, min_height = RESOLUTIONS[quality]

    session = requests.Session()
    session.headers.update({
        "Authorization": api_key.strip()
    })

    found = {}
    requests_used = 0
    exhausted_queries = set()

    try:
        for page in range(1, pages_per_query + 1):
            for query_index, query in enumerate(AUTOMOTIVE_QUERIES, 1):
                if query in exhausted_queries:
                    continue

                for attempt in range(3):
                    try:
                        requests_used += 1

                        response = session.get(
                            PEXELS_URL,
                            params={
                                "query": query,
                                "page": page,
                                "per_page": 80,
                            },
                            timeout=30,
                        )

                        if (
                            response.status_code
                            in (500, 502, 503, 504)
                            and attempt < 2
                        ):
                            response.close()
                            time.sleep(attempt + 1)
                            continue

                        break

                    except (
                        requests.Timeout,
                        requests.ConnectionError,
                    ):
                        if attempt == 2:
                            raise

                        time.sleep(attempt + 1)

                if response.status_code == 429:
                    raise RuntimeError(
                        "Pexels API rate limit reached."
                    )

                response.raise_for_status()
                data = response.json()

                videos = data.get("videos", [])

                if not videos:
                    exhausted_queries.add(query)
                    continue

                for video in videos:
                    video_id = video.get("id")
                    duration = video.get("duration") or 0

                    if not video_id or video_id in found:
                        continue

                    if not min_duration <= duration <= max_duration:
                        continue

                    valid_files = [
                        f for f in video.get("video_files", [])
                        if f.get("link")
                        and f.get("file_type", "").lower() == "video/mp4"
                        and max(
                            f.get("width") or 0,
                            f.get("height") or 0
                        ) >= min_width
                        and min(
                            f.get("width") or 0,
                            f.get("height") or 0
                        ) >= min_height
                    ]

                    if not valid_files:
                        continue

                    valid_files.sort(
                        key=lambda f: (
                            (f.get("width") or 0)
                            * (f.get("height") or 0)
                        ),
                        reverse=True,
                    )

                    found[video_id] = {
                        "id": video_id,
                        "query": query,
                        "duration": duration,
                        "url": video.get("url"),
                        "image": video.get("image"),
                        "video_files": valid_files,
                        "preview_files": [
                            f for f in video.get("video_files", [])
                            if f.get("link")
                            and f.get("file_type", "").lower() == "video/mp4"
                            and (f.get("width") or 0) > 0
                            and (f.get("height") or 0) > 0
                        ],
                        "status": "discovered",
                    }

                if progress_callback:
                    progress_callback({
                        "query": query,
                        "query_index": (
                            (page - 1) * len(AUTOMOTIVE_QUERIES)
                            + query_index
                        ),
                        "total_queries": (
                            len(AUTOMOTIVE_QUERIES) * pages_per_query
                        ),
                        "discovered": len(found),
                        "requests_used": requests_used,
                    })

                if len(found) >= target_count:
                    return list(found.values()), requests_used

                if not data.get("next_page"):
                    exhausted_queries.add(query)
                    continue

                time.sleep(0.3)

        return list(found.values()), requests_used

    finally:
        session.close()


if __name__ == "__main__":
    print("Automotive search module ready.")
    print("Queries:", len(AUTOMOTIVE_QUERIES))
    print("No API requests were made.")
