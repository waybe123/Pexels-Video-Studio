import requests


def get_file_size(url):
    try:
        response = requests.head(
            url,
            allow_redirects=True,
            timeout=15,
        )
        response.raise_for_status()

        size = response.headers.get("Content-Length")

        if size is not None:
            return int(size)

    except (requests.RequestException, ValueError):
        pass

    return None


def create_download_plan(approved):
    plan = []
    known_bytes = 0
    unknown_count = 0

    for record in approved:
        if record.get("analysis", {}).get("approved") is not True:
            continue

        video = record["video"]

        files = [
            f for f in video.get("video_files", [])
            if f.get("link")
            and f.get("file_type", "").lower() == "video/mp4"
            and f.get("width")
            and f.get("height")
        ]

        if not files:
            continue

        selected = min(
            files,
            key=lambda f: f["width"] * f["height"]
        )

        size = get_file_size(selected["link"])

        if size is None:
            unknown_count += 1
        else:
            known_bytes += size

        plan.append({
            "video_id": video["id"],
            "url": selected["link"],
            "width": selected["width"],
            "height": selected["height"],
            "size_bytes": size,
        })

    return {
        "videos": plan,
        "video_count": len(plan),
        "known_bytes": known_bytes,
        "known_gb": round(known_bytes / (1024 ** 3), 2),
        "unknown_count": unknown_count,
        "total_size_known": unknown_count == 0,
    }


if __name__ == "__main__":
    print("Download planner ready.")
    print("No network requests performed.")
