import sys
from pathlib import Path

import torch

from desktop.paths import aegis_repo_dir, aegis_checkpoint

REPO = aegis_repo_dir()
CHECKPOINT = aegis_checkpoint()


class AegisEngine:

    def __init__(self):
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA GPU is required for AEGIS.")

        for path in [REPO, REPO / "src", REPO / "src" / "branches"]:
            if str(path) not in sys.path:
                sys.path.insert(0, str(path))

        from src.branches.detector_model import VideoForensicsDetector
        from src.branches.inference import analyze_video

        self.device = torch.device("cuda:0")
        self.analyze_video = analyze_video

        self.model = VideoForensicsDetector(
            freeze_dino=True
        ).to(self.device)

        checkpoint = torch.load(
            CHECKPOINT,
            map_location="cpu",
            weights_only=True
        )

        self.model.load_state_dict(
            checkpoint["model_state"],
            strict=True
        )

        self.model.eval()

    def analyze(self, video_path):
        with torch.inference_mode():
            result, _ = self.analyze_video(
                str(video_path),
                self.model,
                self.device
            )

        result.pop("video_path", None)
        return result


if __name__ == "__main__":
    print("AEGIS engine module ready.")
    print("No GPU model loaded.")
