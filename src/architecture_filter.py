from pathlib import Path
import math

from architecture_siglip import ArchitectureSiglipEngine
from aegis_engine import AegisEngine


class ArchitectureVideoFilter:

    def __init__(
        self,
        min_architecture_frame_ratio=0.6,
        max_ai_score=0.15,
        max_disagreement=0.05,
    ):
        self.min_architecture_frame_ratio = min_architecture_frame_ratio
        self.max_ai_score = max_ai_score
        self.max_disagreement = max_disagreement

        self.siglip = ArchitectureSiglipEngine()
        self.aegis = AegisEngine()

    @staticmethod
    def valid_score(value, minimum, maximum):
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            and minimum <= value <= maximum
        )

    def analyze(self, video_path, frame_paths):
        video_path = Path(video_path)

        if not video_path.is_file():
            raise FileNotFoundError(video_path)

        result = {
            "approved": False,
            "reason": None,
            "siglip": None,
            "aegis": None,
        }

        try:
            semantic = self.siglip.analyze(frame_paths)
            result["siglip"] = semantic

            architecture_ratio = semantic.get(
                "architecture_frame_ratio"
            )

            if not self.valid_score(
                architecture_ratio, 0, 1
            ):
                result["reason"] = "invalid_architecture_score"
                return result

            if architecture_ratio < self.min_architecture_frame_ratio:
                result["reason"] = "non_architecture_content"
                return result

            authenticity = self.aegis.analyze(video_path)
            result["aegis"] = authenticity

            ai_score = authenticity.get("ai_probability")
            disagreement = authenticity.get("disagreement")

            if not self.valid_score(ai_score, 0, 1):
                result["reason"] = "invalid_ai_score"
                return result

            if ai_score > self.max_ai_score:
                result["reason"] = "ai_or_uncertain"
                return result

            if not self.valid_score(
                disagreement, 0, self.max_disagreement
            ):
                result["reason"] = "model_disagreement"
                return result

            result["approved"] = True
            result["reason"] = "passed_automatic_filters"

        except Exception as exc:
            result["reason"] = "analysis_error"
            result["error"] = str(exc)

        return result


if __name__ == "__main__":
    print("Architecture video filter module ready.")
    print("No GPU models loaded.")
