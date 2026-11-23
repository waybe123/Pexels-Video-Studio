from desktop.paths import siglip_model_dir
from pathlib import Path

import torch
from PIL import Image
from transformers import SiglipModel, SiglipProcessor


class MarineSiglipEngine:

    def __init__(self):
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA GPU is required for Marine SigLIP.")

        self.device = "cuda"
        model_name = str(siglip_model_dir())

        self.processor = SiglipProcessor.from_pretrained(model_name)
        self.model = SiglipModel.from_pretrained(
            model_name
        ).to(self.device).eval()

        self.marine_prompts = ['A photograph of a luxury yacht sailing on the sea.', 'A superyacht cruising on the ocean.', 'A motor yacht traveling on water.', 'A speedboat moving across the water.', 'A container cargo ship at sea.', 'A large commercial freight ship.', 'An oil tanker ship sailing.', 'A cruise ship traveling on the ocean.', 'A military warship at sea.', 'A naval destroyer sailing.', 'An aircraft carrier ship at sea.', 'A submarine vessel on the water.', 'A sailboat sailing on the ocean.', 'A catamaran sailing on the sea.', 'A fishing boat on the water.', 'A passenger ferry boat.', 'A tugboat operating in a harbor.', 'A coast guard patrol boat.', 'A ship docked in a port.', 'A marina with visible yachts and boats.']

        self.non_marine_prompts = ['An empty ocean without boats or ships.', 'Ocean waves with no vessels visible.', 'An empty beach with sand and water.', 'An underwater coral reef.', 'Fish swimming underwater.', 'A dolphin swimming in the ocean.', 'A whale swimming underwater.', 'A surfer riding an ocean wave.', 'A person swimming in the sea.', 'A coastal landscape without boats.', 'An empty harbor without vessels.', 'A passenger airplane flying in the sky.', 'A helicopter flying above the ocean.', 'A passenger car driving on a road.', 'A train traveling on railway tracks.', 'A city skyline with buildings.', 'A forest landscape with trees.', 'A person walking inside a building.']

    def analyze(self, frame_paths):
        images = []

        for path in frame_paths:
            with Image.open(Path(path)) as img:
                images.append(img.convert("RGB"))

        if not images:
            raise ValueError("No frames provided.")

        prompts = (
            self.marine_prompts
            + self.non_marine_prompts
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

        marine_count = len(self.marine_prompts)

        marine_scores = scores[:, :marine_count]
        non_marine_scores = scores[:, marine_count:]

        frame_marine_scores = marine_scores.max(
            dim=1
        ).values

        frame_non_marine_scores = non_marine_scores.max(
            dim=1
        ).values

        marine_ratio = (
            frame_marine_scores > frame_non_marine_scores
        ).float().mean()

        return {
            "marine_score": float(
                frame_marine_scores.mean()
            ),
            "non_marine_score": float(
                frame_non_marine_scores.mean()
            ),
            "marine_frame_ratio": float(marine_ratio),
            "frames_analyzed": len(images),
        }


if __name__ == "__main__":
    print("Marine SigLIP module ready.")
    print("No GPU model loaded.")
