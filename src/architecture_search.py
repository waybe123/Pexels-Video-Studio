"""
Pexels Architecture Search
Independent architecture discovery module.
Does not modify the Automotive pipeline.
"""

import requests
import time

from collections import deque


ARCHITECTURE_QUERIES = ['modern architecture building', 'luxury modern villa exterior', 'contemporary house architecture', 'minimalist house exterior', 'modern mansion aerial', 'luxury residential architecture', 'skyscraper architecture', 'glass skyscraper facade', 'modern office building', 'city skyline architecture', 'high rise buildings aerial', 'architectural drone footage', 'modern building facade', 'geometric architecture', 'brutalist architecture building', 'futuristic architecture building', 'luxury interior design', 'modern living room interior', 'minimalist interior architecture', 'luxury apartment interior', 'modern kitchen interior', 'architectural interior walkthrough', 'grand hotel lobby interior', 'luxury hotel architecture', 'modern resort architecture', 'historic building architecture', 'classical European architecture', 'gothic cathedral architecture', 'ancient palace architecture', 'historic castle exterior', 'modern museum architecture', 'contemporary art gallery interior', 'architectural staircase design', 'modern atrium architecture', 'architectural details close up', 'modern bridge architecture']


RESOLUTION_REQUIREMENTS = {
    "720p": (1280, 720),
    "1080p": (1920, 1080),
    "4K": (3840, 2160)
}


def valid_resolution(width, height, quality):
    required = RESOLUTION_REQUIREMENTS[quality]

    dimensions = sorted(
        [int(width or 0), int(height or 0)],
        reverse=True
    )

    return (
        dimensions[0] >= required[0]
        and dimensions[1] >= required[1]
    )


def search_architecture(
    api_key,
    target_count=100,
    quality="1080p",
    pages_per_query=3,
    min_duration=5,
    max_duration=120,
    progress_callback=None
):
    """
    Search Pexels videos using architecture queries.

    Returns discovered video candidates.
    AI content verification happens in a later stage.
    """

    if quality not in RESOLUTION_REQUIREMENTS:
        raise ValueError("Unsupported resolution")

    if not api_key or not api_key.strip():
        raise ValueError("Missing Pexels API key")

    if target_count < 1:
        raise ValueError("Target count must be positive")

    session = requests.Session()

    session.headers.update({
        "Authorization": api_key.strip()
    })

    queue = deque(
        (query, 1)
        for query in ARCHITECTURE_QUERIES
    )

    discovered = []
    seen_ids = set()
    requests_used = 0

    while queue and len(discovered) < target_count:

        query, page = queue.popleft()

        response = None

        for attempt in range(3):

            try:
                response = session.get(
                    "https://api.pexels.com/videos/search",
                    params={
                        "query": query,
                        "per_page": 80,
                        "page": page
                    },
                    timeout=(15, 40)
                )

                if response.status_code in (401, 403):
                    raise ValueError(
                        "Invalid or unauthorized Pexels API key"
                    )

                if response.status_code == 429:
                    raise RuntimeError(
                        "Pexels API rate limit reached"
                    )

                if response.status_code in (
                    500, 502, 503, 504
                ):
                    response.raise_for_status()

                response.raise_for_status()

                break

            except (
                requests.Timeout,
                requests.ConnectionError,
                requests.HTTPError
            ):
                if attempt == 2:
                    raise

                time.sleep(2 ** attempt)

        requests_used += 1

        payload = response.json()
        videos = payload.get("videos", [])

        for video in videos:

            video_id = video.get("id")

            if not video_id or video_id in seen_ids:
                continue

            seen_ids.add(video_id)

            duration = int(video.get("duration") or 0)

            if not min_duration <= duration <= max_duration:
                continue

            files = []

            for item in video.get("video_files", []):

                if (
                    str(item.get("file_type", "")).lower()
                    != "video/mp4"
                ):
                    continue

                if not item.get("link"):
                    continue

                width = int(item.get("width") or 0)
                height = int(item.get("height") or 0)

                if width <= 0 or height <= 0:
                    continue

                files.append(item)

            eligible = [
                item for item in files
                if valid_resolution(
                    item["width"],
                    item["height"],
                    quality
                )
            ]

            if not eligible:
                continue

            eligible.sort(
                key=lambda item:
                    item["width"] * item["height"]
            )

            files.sort(
                key=lambda item:
                    item["width"] * item["height"]
            )

            discovered.append({
                "id": video_id,
                "query": query,
                "duration": duration,
                "url": video.get("url"),
                "image": video.get("image"),
                "video_files": eligible,
                "preview_files": files,
                "status": "discovered",
                "category": "architecture"
            })

            if len(discovered) >= target_count:
                break

        if (
            page < pages_per_query
            and payload.get("next_page")
        ):
            queue.append((query, page + 1))

        if progress_callback:
            progress_callback({
                "stage": "searching",
                "discovered": len(discovered),
                "requests_used": requests_used
            })

    return {
        "videos": discovered,
        "discovered": len(discovered),
        "requests_used": requests_used,
        "queries_available": len(ARCHITECTURE_QUERIES)
    }
