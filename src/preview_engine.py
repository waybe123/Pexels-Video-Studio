from ffmpeg_tools import ffmpeg
import subprocess
import tempfile
from pathlib import Path

import requests


class PreviewEngine:
    def __init__(self, frame_count=5):
        self.frame_count = frame_count

    def prepare(self, video, workdir):
        workdir = Path(workdir)
        workdir.mkdir(parents=True, exist_ok=True)

        files = [
            f for f in (
                video.get("preview_files")
                or video.get("video_files", [])
            )
            if f.get("link")
            and f.get("file_type", "").lower() == "video/mp4"
            and f.get("width")
            and f.get("height")
        ]

        if not files:
            raise ValueError("No video preview available.")

        selected = min(
            files,
            key=lambda f: f["width"] * f["height"]
        )

        video_path = workdir / "preview.mp4"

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

        duration = float(video.get("duration") or 0)

        if duration <= 0:
            raise ValueError("Invalid video duration.")

        frame_paths = []

        for index in range(self.frame_count):
            timestamp = duration * (
                (index + 1) / (self.frame_count + 1)
            )

            frame_path = workdir / f"frame_{index + 1}.jpg"

            subprocess.run(
                [
                    ffmpeg(),
                    "-hide_banner",
                    "-loglevel", "error",
                    "-y",
                    "-ss", str(timestamp),
                    "-i", str(video_path),
                    "-frames:v", "1",
                    str(frame_path),
                ],
                check=True,
                timeout=90,
            )

            if not frame_path.is_file():
                raise RuntimeError("Frame extraction failed.")

            frame_paths.append(frame_path)

        return video_path, frame_paths


if __name__ == "__main__":
    print("Preview engine ready.")
    print("No videos downloaded.")
