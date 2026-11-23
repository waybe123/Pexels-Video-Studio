# Pexels Video Studio

**AI-Powered Stock Video Discovery, Analysis & Download for Windows**

Pexels Video Studio is a Windows desktop application for discovering, analyzing, reviewing, and downloading stock footage from Pexels using GPU-accelerated AI.

## Features

- Five categories: Automotive, Aviation, Marine, Architecture, and Nature.
- Pexels video discovery using a user-provided API key.
- SigLIP visual relevance filtering.
- AEGIS authenticity assessment for potentially synthetic videos.
- Video review before downloading.
- Download tracking: New Downloads, Already Downloaded, Safety Blocked, and Failed Downloads.
- Local NVIDIA CUDA GPU processing.
- Windows portable distribution.

## Technology Stack

| Component | Technology |
| --- | --- |
| Backend | Python, FastAPI |
| Frontend | React 19, Vite 7, Tailwind CSS |
| Visual Analysis | SigLIP |
| Authenticity Assessment | AEGIS |
| Deep Learning | PyTorch, NVIDIA CUDA |
| Video Processing | FFmpeg, OpenCV |
| Packaging | PyInstaller |
| Video Source | Pexels API |

## System Requirements

- Windows and a compatible NVIDIA CUDA GPU.
- Compatible NVIDIA graphics drivers.
- Sufficient RAM and disk space for AI models.
- Internet connection and your own Pexels API key.

Tested on Windows 11 with an NVIDIA RTX 3060 Laptop GPU (6 GB VRAM). Other hardware configurations have not been independently verified.

## Windows Portable Installation

1. Obtain and extract the complete Windows Portable archive.
2. Keep all bundled folders alongside the executable.
3. Launch Pexels Video Studio.exe.
4. Enter your Pexels API key.
5. Choose a category and begin searching.

Do not move the executable outside its extracted application folder.

## Project Structure

- backend/ - FastAPI application and jobs.
- config/ - Category configuration.
- desktop/ - Windows launcher and packaging scripts.
- frontend/ - React user interface.
- src/ - Search, AI analysis, review, and download pipelines.
- licenses/ - Third-party licensing notices.

## Development

Install Python dependencies using requirements-windows.txt. A compatible CUDA-enabled PyTorch installation is required separately.

For the frontend, run npm install and npm run build inside the frontend directory.

AI model weights, FFmpeg executables, and packaged runtime dependencies are excluded from the source repository. Building the portable distribution requires these additional assets.

## Processing Workflow

1. Discover candidate footage through the Pexels API.
2. Evaluate visual relevance using SigLIP.
3. Assess potentially synthetic content using AEGIS.
4. Review video candidates.
5. Download selected videos and track outcomes.

## Pexels API

Users must supply their own Pexels API key. Obtain one at https://www.pexels.com/api/ . Never commit API keys to a public repository.

## Limitations

AI authenticity detection is probabilistic and cannot guarantee that every synthetic video will be identified. Search results depend on Pexels availability and API limits. Performance and compatibility depend on hardware.

## License

The original source code of Pexels Video Studio is licensed under the **MIT License**. See [LICENSE](LICENSE) for the full license text.

Third-party models, libraries, FFmpeg binaries, and Pexels footage remain subject to their respective licenses and terms. Relevant notices are provided in the licenses/ directory.

## Project Status

Windows desktop build tested on an NVIDIA RTX 3060 Laptop GPU. The application includes five video categories, SigLIP analysis, AEGIS authenticity assessment, video review, and download management.

**Pexels Video Studio - Discover. Analyze. Review. Download.**
