from desktop.paths import siglip_model_dir
from pathlib import Path

import torch
from PIL import Image
from transformers import SiglipModel, SiglipProcessor


class ArchitectureSiglipEngine:

    def __init__(self):
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA GPU is required for Architecture SigLIP.")

        self.device = "cuda"
        model_name = str(siglip_model_dir())

        self.processor = SiglipProcessor.from_pretrained(model_name)
        self.model = SiglipModel.from_pretrained(
            model_name
        ).to(self.device).eval()

        self.architecture_prompts = ['A photograph of a modern architectural building.', 'A luxury modern villa exterior.', 'A contemporary residential house.', 'A minimalist house with geometric design.', 'A luxury mansion viewed from above.', 'A glass skyscraper in a city.', 'A modern high rise office building.', 'An architectural city skyline.', 'A modern building facade.', 'A brutalist concrete building.', 'A futuristic architectural structure.', 'A luxury living room interior.', 'A modern minimalist apartment interior.', 'A luxury residential interior design.', 'A contemporary kitchen interior.', 'An architectural interior walkthrough.', 'A grand luxury hotel lobby.', 'A modern resort building.', 'A historic European building.', 'A gothic cathedral exterior.', 'A classical palace building.', 'A historic castle exterior.', 'A modern museum building.', 'A geometric architectural staircase.']

        self.non_architecture_prompts = ['A passenger car driving on a road.', 'A luxury sports car parked outside.', 'A motorcycle traveling on a highway.', 'A passenger airplane flying in the sky.', 'A helicopter flying over mountains.', 'A luxury yacht sailing on the ocean.', 'A cargo ship traveling at sea.', 'A speedboat moving across water.', 'An empty ocean with waves.', 'A sandy beach without buildings.', 'A forest with tall trees.', 'A mountain landscape.', 'A waterfall in a natural landscape.', 'Wild animals in nature.', 'A person talking to the camera.', 'A close up portrait of a person.', 'A computer screen displaying software.', 'A smartphone on a table.', 'Food being prepared in a kitchen.', 'An abstract computer generated animation.']

    def analyze(self, frame_paths):
        images = []

        for path in frame_paths:
            with Image.open(Path(path)) as img:
                images.append(img.convert("RGB"))

        if not images:
            raise ValueError("No frames provided.")

        prompts = (
            self.architecture_prompts
            + self.non_architecture_prompts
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

        architecture_count = len(self.architecture_prompts)

        architecture_scores = scores[:, :architecture_count]
        non_architecture_scores = scores[:, architecture_count:]

        frame_architecture_scores = architecture_scores.max(
            dim=1
        ).values

        frame_non_architecture_scores = non_architecture_scores.max(
            dim=1
        ).values

        architecture_ratio = (
            frame_architecture_scores > frame_non_architecture_scores
        ).float().mean()

        return {
            "architecture_score": float(
                frame_architecture_scores.mean()
            ),
            "non_architecture_score": float(
                frame_non_architecture_scores.mean()
            ),
            "architecture_frame_ratio": float(architecture_ratio),
            "frames_analyzed": len(images),
        }


if __name__ == "__main__":
    print("Architecture SigLIP module ready.")
    print("No GPU model loaded.")
