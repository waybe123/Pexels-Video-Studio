from ffmpeg_tools import ffmpeg, ffprobe
from pathlib import Path
from desktop.paths import downloads_dir
import subprocess

import requests


class DownloadEngine:
    def __init__(self, output_dir=None):
        if output_dir is None:
            self.output_dir = downloads_dir() / "automotive"
        else:
            requested = Path(output_dir)

            if requested.is_absolute():
                self.output_dir = requested
            elif requested.parts and requested.parts[0] == "downloads":
                self.output_dir = downloads_dir().joinpath(*requested.parts[1:])
            else:
                self.output_dir = downloads_dir() / requested

    def download(self, record):
        if record.get("analysis", {}).get("approved") is not True:
            raise ValueError("Video has not passed automatic filters.")

        video = record["video"]
        video_id = video["id"]

        files = [
            f for f in video.get("video_files", [])
            if f.get("link")
            and f.get("file_type", "").lower() == "video/mp4"
            and f.get("width") and f.get("height")
        ]

        if not files:
            raise ValueError("No downloadable video file available.")

        selected = min(
            files,
            key=lambda f: f["width"] * f["height"]
        )

        self.output_dir.mkdir(parents=True, exist_ok=True)

        destination = self.output_dir / f"pexels_{video_id}.mp4"
        temporary = self.output_dir / f"pexels_{video_id}.mp4.part"
        optimized = self.output_dir / f"pexels_{video_id}.faststart.mp4"

        if destination.is_file():
            probe_existing = subprocess.run(
                [
                    ffprobe(),
                    "-v", "error",
                    "-select_streams", "v:0",
                    "-show_entries", "stream=codec_type",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(destination),
                ],
                capture_output=True,
                text=True,
                timeout=60,
            )

            if (
                destination.stat().st_size > 0
                and probe_existing.returncode == 0
                and probe_existing.stdout.strip() == "video"
            ):
                return {
                    "status": "already_downloaded",
                    "path": str(destination),
                    "bytes": destination.stat().st_size,
                }

            destination.unlink()

        try:
            with requests.get(
                selected["link"],
                stream=True,
                timeout=(15, 180)
            ) as response:
                response.raise_for_status()

                expected_header = response.headers.get("Content-Length")
                expected_bytes = (
                    int(expected_header)
                    if expected_header
                    and expected_header.isdecimal()
                    else None
                )

                downloaded_bytes = 0

                with temporary.open("wb") as output:
                    for chunk in response.iter_content(1024 * 1024):
                        if chunk:
                            output.write(chunk)
                            downloaded_bytes += len(chunk)

            if downloaded_bytes == 0:
                raise RuntimeError("Downloaded file is empty.")

            if (
                expected_bytes is not None
                and downloaded_bytes != expected_bytes
            ):
                raise RuntimeError(
                    "Incomplete download: expected "
                    f"{expected_bytes} bytes, received "
                    f"{downloaded_bytes} bytes."
                )

            probe = subprocess.run(
                [
                    ffprobe(),
                    "-v", "error",
                    "-select_streams", "v:0",
                    "-show_entries", "stream=codec_type",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(temporary),
                ],
                capture_output=True,
                text=True,
                timeout=60,
            )

            if (
                probe.returncode != 0
                or probe.stdout.strip() != "video"
            ):
                raise RuntimeError("Invalid video file.")

            faststart = subprocess.run(
                [
                    ffmpeg(),
                    "-hide_banner",
                    "-loglevel", "error",
                    "-y",
                    "-i", str(temporary),
                    "-map", "0:v:0",
                    "-map", "0:a?",
                    "-c", "copy",
                    "-movflags", "+faststart",
                    str(optimized),
                ],
                capture_output=True,
                text=True,
                timeout=180,
            )

            if faststart.returncode != 0 or not optimized.is_file():
                raise RuntimeError(
                    "MP4 Fast Start processing failed: "
                    + faststart.stderr[-1000:]
                )

            optimized_probe = subprocess.run(
                [
                    ffprobe(),
                    "-v", "error",
                    "-select_streams", "v:0",
                    "-show_entries", "stream=codec_type",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(optimized),
                ],
                capture_output=True,
                text=True,
                timeout=60,
            )

            if (
                optimized_probe.returncode != 0
                or optimized_probe.stdout.strip() != "video"
            ):
                raise RuntimeError("Fast Start output validation failed.")

            optimized.replace(temporary)
            temporary.replace(destination)

            return {
                "status": "downloaded",
                "path": str(destination),
                "bytes": destination.stat().st_size,
            }

        finally:
            for path in (temporary, optimized):
                if path.exists():
                    path.unlink()


if __name__ == "__main__":
    print("Download engine ready.")
    print("No videos downloaded.")
