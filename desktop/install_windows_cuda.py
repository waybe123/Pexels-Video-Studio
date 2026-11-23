"""Install CUDA-enabled PyTorch for Windows packaging."""

import platform
import subprocess
import sys


TORCH_VERSION = "2.8.0"
TORCHVISION_VERSION = "0.23.0"
CUDA_INDEX = "https://download.pytorch.org/whl/cu128"


def main():
    if platform.system() != "Windows":
        raise SystemExit(
            "ERROR: This installer must run on Windows."
        )

    if platform.machine().lower() not in (
        "amd64", "x86_64"
    ):
        raise SystemExit(
            "ERROR: Windows x64 is required."
        )

    command = [
        sys.executable,
        "-m",
        "pip",
        "install",
        f"torch=={TORCH_VERSION}",
        f"torchvision=={TORCHVISION_VERSION}",
        "--index-url",
        CUDA_INDEX,
    ]

    print("===== WINDOWS CUDA PYTORCH INSTALLATION =====")
    print("TORCH:", TORCH_VERSION)
    print("TORCHVISION:", TORCHVISION_VERSION)
    print("CUDA WHEEL INDEX:", CUDA_INDEX)

    subprocess.run(command, check=True)

    import torch
    import torchvision

    print("INSTALLED TORCH:", torch.__version__)
    print("INSTALLED TORCHVISION:", torchvision.__version__)
    print("CUDA BUILD:", torch.version.cuda)

    if torch.version.cuda is None:
        raise SystemExit(
            "ERROR: CPU-only PyTorch was installed."
        )

    print("CUDA-ENABLED PYTORCH INSTALLATION COMPLETE")
    print(
        "NOTE: NVIDIA GPU runtime verification "
        "requires a compatible Windows GPU and driver."
    )


if __name__ == "__main__":
    main()
