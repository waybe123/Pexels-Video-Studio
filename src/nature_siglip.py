from desktop.paths import siglip_model_dir
from pathlib import Path

import torch
from PIL import Image
from transformers import SiglipModel, SiglipProcessor


class NatureSiglipEngine:

    def __init__(self):
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA GPU is required for Nature SigLIP.")

        self.device = "cuda"
        model_name = str(siglip_model_dir())

        self.processor = SiglipProcessor.from_pretrained(model_name)
        self.model = SiglipModel.from_pretrained(
            model_name
        ).to(self.device).eval()

        self.nature_prompts = ['A beautiful natural landscape.', 'A dense green forest with tall trees.', 'A tropical rainforest.', 'A misty forest in the morning.', 'Sunlight shining through forest trees.', 'A mountain landscape with rocky peaks.', 'Snow covered mountains.', 'A green mountain valley.', 'A natural waterfall.', 'A river flowing through a forest.', 'A crystal clear mountain lake.', 'An alpine lake surrounded by mountains.', 'Ocean waves in the open sea.', 'A turquoise tropical ocean.', 'A rocky natural coastline.', 'An empty natural sandy beach.', 'A desert with sand dunes.', 'A dramatic natural canyon.', 'A volcanic landscape.', 'A glacier in a frozen landscape.', 'Northern lights above mountains.', 'Wild deer in a forest.', 'Wild elephants in the savanna.', 'A coral reef with tropical fish.', 'A whale swimming underwater.', 'Wild birds in their natural habitat.', 'A sunset over mountains.', 'A wilderness landscape viewed from above.']

        self.non_nature_prompts = ['A passenger car driving on a road.', 'A luxury sports car parked outside.', 'A motorcycle on a highway.', 'A passenger airplane flying.', 'A helicopter flying over a city.', 'A luxury yacht sailing.', 'A cargo ship at sea.', 'A speedboat moving across water.', 'A modern skyscraper.', 'A luxury modern villa.', 'A contemporary residential building.', 'A luxury apartment interior.', 'A modern office building.', 'A busy city street.', 'An urban skyline.', 'A person talking to the camera.', 'A close up portrait of a person.', 'A computer screen displaying software.', 'A smartphone on a table.', 'Food being prepared.', 'An industrial factory.', 'A computer generated animation.', 'A digitally rendered fantasy environment.', 'A video game landscape.']

    def analyze(self, frame_paths):
        images = []

        for path in frame_paths:
            with Image.open(Path(path)) as img:
                images.append(img.convert("RGB"))

        if not images:
            raise ValueError("No frames provided.")

        prompts = (
            self.nature_prompts
            + self.non_nature_prompts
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

        nature_count = len(self.nature_prompts)

        nature_scores = scores[:, :nature_count]
        non_nature_scores = scores[:, nature_count:]

        frame_nature_scores = nature_scores.max(
            dim=1
        ).values

        frame_non_nature_scores = non_nature_scores.max(
            dim=1
        ).values

        nature_ratio = (
            frame_nature_scores > frame_non_nature_scores
        ).float().mean()

        return {
            "nature_score": float(
                frame_nature_scores.mean()
            ),
            "non_nature_score": float(
                frame_non_nature_scores.mean()
            ),
            "nature_frame_ratio": float(nature_ratio),
            "frames_analyzed": len(images),
        }


if __name__ == "__main__":
    print("Nature SigLIP module ready.")
    print("No GPU model loaded.")
