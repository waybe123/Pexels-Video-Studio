"""Cross-platform FFmpeg and FFprobe executable discovery."""

import shutil
import sys
from pathlib import Path


def find_binary(name):
    executable = name + ".exe" if sys.platform == "win32" else name

    candidates = []

    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        candidates.append(exe_dir / "bin" / executable)

        bundle_dir = getattr(sys, "_MEIPASS", None)
        if bundle_dir:
            candidates.append(
                Path(bundle_dir) / "bin" / executable
            )
    else:
        project_root = Path(__file__).resolve().parents[1]
        candidates.append(
            project_root / "bin" / executable
        )

    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)

    system_binary = shutil.which(executable)

    if system_binary:
        return system_binary

    raise FileNotFoundError(
        f"{executable} was not found. "
        "Pexels Video Studio requires FFmpeg and FFprobe."
    )


def ffmpeg():
    return find_binary("ffmpeg")


def ffprobe():
    return find_binary("ffprobe")


if __name__ == "__main__":
    print("FFMPEG:", ffmpeg())
    print("FFPROBE:", ffprobe())
    print("BINARY DISCOVERY: SUCCESS")
