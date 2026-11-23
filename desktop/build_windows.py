"""Build the native Windows distribution of Pexels Video Studio."""

import platform
import subprocess
import sys
from pathlib import Path


def run(command, cwd):
    print("RUN:", " ".join(map(str, command)), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def main():
    if platform.system() != "Windows":
        raise SystemExit("ERROR: Native Windows build required.")

    if platform.machine().lower() not in ("amd64", "x86_64"):
        raise SystemExit("ERROR: Windows x64 required.")

    project = Path(__file__).resolve().parents[1]
    spec = project / "desktop/pexels_video_studio.spec"
    frontend = project / "frontend/dist/index.html"

    if not spec.is_file():
        raise SystemExit("ERROR: PyInstaller spec missing.")

    if not frontend.is_file():
        raise SystemExit("ERROR: React production build missing.")

    for name in ("ffmpeg.exe", "ffprobe.exe"):
        if not (project / "bin" / name).is_file():
            raise SystemExit(f"ERROR: Missing Windows binary: {name}")

    import torch

    if torch.version.cuda is None:
        raise SystemExit("ERROR: CUDA-enabled PyTorch required.")

    if not torch.cuda.is_available():
        raise SystemExit("ERROR: NVIDIA CUDA GPU unavailable.")

    print("===== PEXELS VIDEO STUDIO WINDOWS BUILD =====")
    print("PYTHON:", sys.version)
    print("PYTORCH:", torch.__version__)
    print("CUDA:", torch.version.cuda)
    print("GPU:", torch.cuda.get_device_name(0))

    run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            str(spec),
        ],
        project,
    )

    run(
        [
            sys.executable,
            str(project / "desktop/prepare_windows_distribution.py"),
        ],
        project,
    )

    executable = (
        project / "dist/Pexels Video Studio/Pexels Video Studio.exe"
    )

    if not executable.is_file():
        raise SystemExit("ERROR: Windows EXE not generated.")

    print("WINDOWS EXE:", executable)
    print("WINDOWS BUILD COMPLETE")
    print("RUNTIME VALIDATION: STILL REQUIRED")


if __name__ == "__main__":
    main()
