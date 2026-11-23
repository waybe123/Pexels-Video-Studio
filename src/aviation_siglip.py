from desktop.paths import siglip_model_dir
from pathlib import Path

import torch
from PIL import Image
from transformers import SiglipModel, SiglipProcessor


class AviationSiglipEngine:

    def __init__(self):
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA GPU is required for Aviation SigLIP.")

        self.device = "cuda"
        model_name = str(siglip_model_dir())

        self.processor = SiglipProcessor.from_pretrained(model_name)
        self.model = SiglipModel.from_pretrained(
            model_name
        ).to(self.device).eval()

        self.aviation_prompts = [
            "A photograph of a passenger airplane.",
            "A commercial jet airliner taking off.",
            "An airplane landing on an airport runway.",
            "A military fighter jet flying in the sky.",
            "A military transport aircraft.",
            "A helicopter flying in the sky.",
            "A rescue or military helicopter.",
            "A private business jet aircraft.",
            "A cargo airplane.",
            "An aircraft cockpit with flight instruments.",
            "An airplane wing seen during flight.",
            "Airplanes parked at an airport terminal.",
            "An airplane taxiing on an airport runway.",
            "A small propeller airplane.",
        ]

        self.non_aviation_prompts = [
            "A passenger car driving on a road.",
            "A sports car parked in a garage.",
            "A motorcycle riding on a road.",
            "A boat sailing on the ocean.",
            "A train traveling on railway tracks.",
            "A landscape without aircraft.",
            "An empty beach.",
            "A forest with trees.",
            "People walking inside a building.",
            "A city street with buildings and cars.",
            "A bird flying in the sky.",
            "A drone flying above a landscape.",
        ]

    def analyze(self, frame_paths):
        images = []

        for path in frame_paths:
            with Image.open(Path(path)) as img:
                images.append(img.convert("RGB"))

        if not images:
            raise ValueError("No frames provided.")

        prompts = (
            self.aviation_prompts
            + self.non_aviation_prompts
        )

        inputs = self.processor(
            text=prompts,
            images=images,
            padding="max_length",
            return_tensors="pt",
        ).to(self.device)

        with torch.inference_mode():
            outputs = self.model(**inputs)

            scores = torch.sigmoid(
                outputs.logits_per_image
            ).float().cpu()

        aviation_count = len(self.aviation_prompts)

        aviation_scores = scores[:, :aviation_count]
        non_aviation_scores = scores[:, aviation_count:]

        frame_aviation_scores = aviation_scores.max(
            dim=1
        ).values

        frame_non_aviation_scores = non_aviation_scores.max(
            dim=1
        ).values

        aviation_ratio = (
            frame_aviation_scores > frame_non_aviation_scores
        ).float().mean()

        return {
            "aviation_score": float(
                frame_aviation_scores.mean()
            ),
            "non_aviation_score": float(
                frame_non_aviation_scores.mean()
            ),
            "aviation_frame_ratio": float(aviation_ratio),
            "frames_analyzed": len(images),
        }


if __name__ == "__main__":
    print("Aviation SigLIP module ready.")
    print("No GPU model loaded.")
