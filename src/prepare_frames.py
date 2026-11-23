from ffmpeg_tools import ffmpeg
import json
import subprocess
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]


def main():
    VIDEOS = json.loads((ROOT / "cache/discovered.json").read_text())

    OUT = ROOT / "cache" / "gpu_test"
    OUT.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    completed = 0

    for video in VIDEOS:
        if completed >= 3:
            break

        video_id = video["id"]
        files = [
            f for f in video["video_files"]
            if f.get("link") and f.get("width") and f.get("height")
        ]

        if not files:
            continue

        # En küçük çözünürlüklü uygun dosyayı seç
        selected = min(
            files,
            key=lambda f: f["width"] * f["height"]
        )

        video_path = OUT / f"{video_id}.mp4"
        frame_dir = OUT / str(video_id)
        frame_dir.mkdir(exist_ok=True)

        print(f"\nVideo {video_id} hazırlanıyor...", flush=True)

        try:
            with session.get(
                selected["link"],
                stream=True,
                timeout=(15, 60),
            ) as response:
                response.raise_for_status()

                with video_path.open("wb") as output:
                    for chunk in response.iter_content(1024 * 1024):
                        if chunk:
                            output.write(chunk)

            duration = float(video["duration"])

            for i in range(5):
                second = duration * (i + 1) / 6

                subprocess.run(
                    [
                        ffmpeg(), "-hide_banner", "-loglevel", "error",
                        "-y",
                        "-ss", str(second),
                        "-i", str(video_path),
                        "-frames:v", "1",
                        "-vf", "scale=384:-2",
                        str(frame_dir / f"frame_{i+1}.jpg"),
                    ],
                    check=True,
                    timeout=60,
                )

            print(f"5 kare çıkarıldı: {frame_dir}", flush=True)
            completed += 1

            # Kareler kalır; geçici video dosyası silinir
            video_path.unlink()

        except Exception as exc:
            print(f"HATA: {type(exc).__name__}: {exc}", flush=True)
            video_path.unlink(missing_ok=True)

    print(f"\nHAZIR VIDEO: {completed}/3")
    print("KARE KLASÖRÜ:", OUT)


if __name__ == "__main__":
    main()
