from pathlib import Path

from siglip_engine import SiglipEngine
from aegis_engine import AegisEngine


class AutoVideoFilter:
    def __init__(
        self,
        min_car_frame_ratio=0.6,
        max_ai_score=0.15,
        max_disagreement=0.05,
    ):
        self.min_car_frame_ratio = min_car_frame_ratio
        self.max_ai_score = max_ai_score
        self.max_disagreement = max_disagreement

        self.siglip = SiglipEngine()
        self.aegis = AegisEngine()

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

            car_ratio = semantic.get("car_frame_ratio")

            if (
                (not isinstance(car_ratio, (int, float)) or isinstance(car_ratio, bool))
                or not (0 <= car_ratio <= 1)
            ):
                result["reason"] = "invalid_car_score"
                return result

            if car_ratio < self.min_car_frame_ratio:
                result["reason"] = "non_automotive_content"
                return result

            authenticity = self.aegis.analyze(video_path)
            result["aegis"] = authenticity

            ai_score = authenticity.get("ai_probability")

            if ai_score is None:
                result["reason"] = "missing_ai_score"
                return result

            if not isinstance(ai_score, (int, float)) or isinstance(ai_score, bool):
                result["reason"] = "invalid_ai_score"
                return result

            if not (0 <= ai_score <= 1):
                result["reason"] = "invalid_ai_score"
                return result

            if ai_score > self.max_ai_score:
                result["reason"] = "ai_or_uncertain"
                return result

            disagreement = authenticity.get("disagreement")

            if (
                (not isinstance(disagreement, (int, float)) or isinstance(disagreement, bool))
                or not (0 <= disagreement <= self.max_disagreement)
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
    print("Automatic video filter module ready.")
    print("No GPU models loaded.")
