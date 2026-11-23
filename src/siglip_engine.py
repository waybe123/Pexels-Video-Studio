from desktop.paths import siglip_model_dir
from pathlib import Path

import torch
from PIL import Image
from transformers import SiglipModel, SiglipProcessor


class SiglipEngine:

    def __init__(self):
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA GPU is required for SigLIP.")

        self.device = "cuda"
        model_name = str(siglip_model_dir())

        # SentencePiece on Windows may fail to reopen model files
        # when the installation path contains non-ASCII characters.
        from transformers import SiglipTokenizer

        original_setstate = SiglipTokenizer.__setstate__

        def unicode_safe_setstate(tokenizer, state):
            import sentencepiece as spm

            tokenizer.__dict__ = state
            if not hasattr(tokenizer, "sp_model_kwargs"):
                tokenizer.sp_model_kwargs = {}

            tokenizer.sp_model = spm.SentencePieceProcessor(
                **tokenizer.sp_model_kwargs
            )
            tokenizer.sp_model.LoadFromSerializedProto(
                Path(tokenizer.vocab_file).read_bytes()
            )

        try:
            SiglipTokenizer.__setstate__ = unicode_safe_setstate
            self.processor = SiglipProcessor.from_pretrained(model_name)
        finally:
            SiglipTokenizer.__setstate__ = original_setstate
        self.model = SiglipModel.from_pretrained(
            model_name
        ).to(self.device).eval()

        self.car_prompts = [
            "A photograph of a car.",
            "A passenger car driving on a road.",
            "A sports car or supercar.",
            "A luxury automobile.",
            "A car interior with dashboard and steering wheel.",
            "A close-up view of a car exterior.",
            "A car seen from a distance.",
            "An SUV or electric car.",
        ]

        self.non_car_prompts = [
            "A landscape without vehicles.",
            "A person indoors without a car.",
            "An empty beach.",
            "A forest without vehicles.",
            "A motorcycle without a car.",
            "A truck without passenger cars.",
        ]

    def analyze(self, frame_paths):
        images = []

        for path in frame_paths:
            with Image.open(Path(path)) as img:
                images.append(img.convert("RGB"))

        if not images:
            raise ValueError("No frames provided.")

        prompts = self.car_prompts + self.non_car_prompts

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

        car_count = len(self.car_prompts)

        car_scores = scores[:, :car_count]
        non_car_scores = scores[:, car_count:]

        frame_car_scores = car_scores.max(dim=1).values
        frame_non_car_scores = non_car_scores.max(dim=1).values

        return {
            "car_score": float(frame_car_scores.mean()),
            "non_car_score": float(frame_non_car_scores.mean()),
            "car_frame_ratio": float(
                (frame_car_scores > frame_non_car_scores)
                .float().mean()
            ),
            "frames_analyzed": len(images),
        }


if __name__ == "__main__":
    print("SigLIP engine module ready.")
    print("No GPU model loaded.")
