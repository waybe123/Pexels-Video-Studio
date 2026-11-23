"""NVIDIA CUDA GPU detection for Pexels Video Studio."""

import torch


def check_gpu():
    result = {
        "available": False,
        "name": None,
        "vram_gb": 0,
        "cuda_version": None,
        "message": ""
    }

    try:
        if not torch.cuda.is_available():
            result["message"] = (
                "A compatible NVIDIA CUDA GPU is required "
                "to run Pexels Video Studio."
            )
            return result

        properties = torch.cuda.get_device_properties(0)

        result["available"] = True
        result["name"] = properties.name
        result["vram_gb"] = round(
            properties.total_memory / (1024 ** 3), 2
        )
        result["cuda_version"] = torch.version.cuda
        result["message"] = "NVIDIA CUDA GPU detected."

        return result

    except Exception as exc:
        result["message"] = (
            "Unable to initialize NVIDIA GPU: "
            + str(exc)
        )
        return result


if __name__ == "__main__":
    info = check_gpu()

    print("GPU AVAILABLE:", info["available"])
    print("GPU NAME:", info["name"])
    print("VRAM GB:", info["vram_gb"])
    print("CUDA VERSION:", info["cuda_version"])
    print("STATUS:", info["message"])
