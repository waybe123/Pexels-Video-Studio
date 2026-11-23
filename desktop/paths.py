"""
Pexels Video Studio
Cross-platform application paths.
"""

import sys
from pathlib import Path


def app_root() -> Path:
    """
    Project root in development.
    Executable directory in PyInstaller builds.
    """
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parents[1]


def bundle_root() -> Path:
    """
    PyInstaller bundled Python resources.
    """
    if getattr(sys, "frozen", False):
        return Path(
            getattr(sys, "_MEIPASS", app_root())
        ).resolve()

    return app_root()


def models_dir() -> Path:
    return app_root() / "models"


def frontend_dir() -> Path:
    return app_root() / "frontend" / "dist"


def downloads_dir() -> Path:
    return app_root() / "downloads"


def ffmpeg_dir() -> Path:
    return app_root() / "bin"


def aegis_repo_dir() -> Path:
    return models_dir() / "aegis" / "repository"


def aegis_checkpoint() -> Path:
    return (
        models_dir()
        / "aegis"
        / "checkpoints"
        / "phase2"
        / "checkpoint_best.pt"
    )


def dinov2_weights() -> Path:
    return (
        models_dir()
        / "aegis"
        / "dinov2"
        / "model.safetensors"
    )


def siglip_model_dir() -> Path:
    return models_dir() / "siglip"
