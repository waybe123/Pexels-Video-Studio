
# Pexels Video Studio

<img width="1920" height="1765" alt="Pexels-Video-Studio-Picture" src="https://github.com/user-attachments/assets/cc8ce684-c421-4e0c-860d-4fe6cfd9c577" />

**AI-Powered Stock Video Discovery, Analysis & Download for Windows and RunPod**

[![Download for Windows](https://img.shields.io/badge/Download%20for%20Windows-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/waybe123/Pexels-Video-Studio/releases/download/v1.0.0/Pexels.Video.Studio.Setup.exe)

[![Install on RunPod](https://img.shields.io/badge/Install%20on%20RunPod-FF6B00?style=for-the-badge)](#runpod-installation)

**Windows Online Installer v1.0.0 — One-click installation with automatic download, verification, and extraction (approximately 4.80 GB).**

Pexels Video Studio is an AI-powered application for discovering, analyzing, reviewing, and downloading stock footage from Pexels using GPU-accelerated AI.

The application supports Windows desktop environments and Linux-based RunPod GPU cloud environments.

## Features

- Five categories: Automotive, Aviation, Marine, Architecture, and Nature.
- Pexels video discovery using a user-provided API key.
- SigLIP visual relevance filtering.
- AEGIS authenticity assessment for potentially synthetic videos.
- Video review before downloading.
- Download tracking: New Downloads, Already Downloaded, Safety Blocked, and Failed Downloads.
- NVIDIA CUDA GPU processing.
- Windows portable distribution.
- RunPod GPU cloud support.
- Automated Linux installation and model downloads.
- SHA256 model integrity verification.
- Password-protected RunPod web access.

## Supported Platforms

| Platform | Status |
| --- | --- |
| Windows | Available and tested |
| RunPod | Available and tested |
| Google Colab | Compatibility testing pending |

## Technology Stack

| Component | Technology |
| --- | --- |
| Backend | Python, FastAPI |
| Frontend | React 19, Vite 7, Tailwind CSS |
| Visual Analysis | SigLIP |
| Authenticity Assessment | AEGIS, DINOv2 |
| Deep Learning | PyTorch, NVIDIA CUDA |
| Video Processing | FFmpeg, OpenCV |
| Packaging | PyInstaller |
| Cloud Platform | RunPod |
| Video Source | Pexels API |

## System Requirements

### Windows

- Windows and a compatible NVIDIA CUDA GPU.
- Compatible NVIDIA graphics drivers.
- Sufficient RAM and disk space for AI models.
- Internet connection and your own Pexels API key.

Tested on Windows 11 with an NVIDIA RTX 3060 Laptop GPU (6 GB VRAM).

### RunPod

- Linux-based RunPod GPU Pod.
- NVIDIA CUDA-compatible GPU.
- Preinstalled CUDA-enabled PyTorch.
- Python 3.12 recommended.
- Node.js 22.12 or newer and npm.
- Git and root access for system dependency installation.
- HTTP port 7860 exposed.
- Sufficient storage for dependencies, models, and downloaded videos.
- Internet connection and your own Pexels API key.

Tested on NVIDIA RTX PRO 6000 Blackwell Server Edition (24 GB MIG instance) with Ubuntu 24.04, PyTorch 2.8.0, and CUDA 12.9.

Other hardware and software configurations have not been independently verified.

## Windows Portable Installation

The recommended installation method is the Windows Online Installer available at the top of this page.

For manual portable installation:

1. Visit the [Windows Release page](https://github.com/waybe123/Pexels-Video-Studio/releases/tag/v1.0.0).
2. Download all three Windows Portable archive parts:
   - `Pexels-Video-Studio-Windows-Portable.zip.001`
   - `Pexels-Video-Studio-Windows-Portable.zip.002`
   - `Pexels-Video-Studio-Windows-Portable.zip.003`
3. Place all three files in the same folder.
4. Extract only the `.zip.001` file using 7-Zip or a compatible version of WinRAR. The remaining parts will be read automatically.
5. Extract the application to a local directory with an ASCII-only path, such as `C:\PexelsStudio`.
6. Keep all bundled folders alongside the executable.
7. Launch `Pexels Video Studio.exe`.
8. Enter your Pexels API key.
9. Choose a category and begin searching.

### Important Notes

- Do not download the Source code archives unless you intend to build the application yourself.
- Do not extract the archive parts individually.
- Do not move the executable outside its extracted application folder.
- Avoid OneDrive directories and paths containing non-ASCII characters, as they may cause AI model loading errors.
- No separate Python, Node.js, or FFmpeg installation is intended for the portable distribution.

## RunPod Installation

### 1. Create a GPU Pod

Deploy a RunPod GPU Pod with CUDA-enabled PyTorch, Python, Node.js, and npm available.

Configure HTTP ports `8888,7860` before deploying the Pod.

- `8888`: JupyterLab and terminal access.
- `7860`: Pexels Video Studio web interface.

> [!WARNING]
> Configure the required HTTP ports before deploying your RunPod instance.
> Editing an existing Pod may recreate its container and cause data loss
> on temporary container storage.
>
> Before changing Pod settings, back up your project, AI models
> and downloaded videos.
> Use persistent storage for important files.

### 2. Clone the Repository

Open the RunPod terminal and run:

```bash
cd /workspace
git clone https://github.com/waybe123/Pexels-Video-Studio.git
cd Pexels-Video-Studio
```

### 3. Install Dependencies and AI Models

```bash
bash install_runpod.sh
```

The installation script automatically:

- Checks NVIDIA CUDA availability.
- Installs required system dependencies.
- Installs Linux Python dependencies.
- Downloads the shared AI model package.
- Verifies model integrity using SHA256.
- Builds the React frontend.
- Creates category-specific download directories.

The shared model package is approximately 1.4 GiB.

### 4. Start Pexels Video Studio

```bash
bash start_runpod.sh
```

Set an access password when prompted.

### 5. Open the Application

Open the RunPod Connect menu and select the HTTP service for port `7860`.

Enter your access password, followed by your Pexels API key.

Choose a category and begin searching.

### RunPod Storage

Downloaded videos are stored inside the project directory:

```text
downloads/
├── automotive/
├── aviation/
├── marine/
├── architecture/
└── nature/
```

Use persistent storage to retain downloaded videos and model files between sessions. Files stored on temporary container storage may be lost when the Pod is stopped or terminated.

### RunPod Security

- Always use the password-protected startup script.
- Choose a strong and unique access password.
- Never expose your Pexels API key or access password publicly.
- The application is intended for personal, single-user operation.
- The access protection is not a production-grade multi-user authentication system.

## AI Model Assets

The Linux installation uses a dedicated shared model package containing:

| Model | License |
| --- | --- |
| SigLIP | Apache 2.0 |
| DINOv2 | Apache 2.0 |
| AEGIS Video Detector | MIT |

All three model weight files have been verified against their original Hugging Face SHA256 values.

The model package includes required configuration files, adapted inference source files, licenses, and attribution notices.

[Model Assets Release v1.0.0](https://github.com/waybe123/Pexels-Video-Studio/releases/tag/models-v1.0.0)

Model assets are downloaded automatically during RunPod installation.

## Project Structure

- `backend/` - FastAPI application, jobs, and cloud access protection.
- `config/` - Category configuration.
- `desktop/` - Windows launcher and packaging scripts.
- `frontend/` - React user interface.
- `src/` - Search, AI analysis, review, and download pipelines.
- `licenses/` - Third-party licensing notices.
- `install_runpod.sh` - Automated RunPod installation.
- `start_runpod.sh` - Password-protected RunPod startup.
- `requirements-windows.txt` - Windows Python dependencies.
- `requirements-linux.txt` - Linux Python dependencies.
- `models.sha256` - Model integrity verification manifest.

## Development

For Windows, install Python dependencies using `requirements-windows.txt`.

For Linux, use `requirements-linux.txt`.

A compatible CUDA-enabled PyTorch installation is required separately.

For the frontend, run the following commands inside the frontend directory:

```bash
npm ci
npm run build
```

AI model weights, FFmpeg executables, and packaged runtime dependencies are excluded from the source repository. Building the portable distribution requires these additional assets.

## Processing Workflow

1. Discover candidate footage through the Pexels API.
2. Evaluate visual relevance using SigLIP.
3. Assess potentially synthetic content using AEGIS.
4. Review video candidates.
5. Download selected videos and track outcomes.

## Pexels API

Users must supply their own Pexels API key.

Obtain one at https://www.pexels.com/api/.

Never commit API keys to a public repository.

## Limitations

AI authenticity detection is probabilistic and cannot guarantee that every synthetic video will be identified.

Search results depend on Pexels availability and API limits. Performance and compatibility depend on hardware.

Cloud GPU usage may incur additional costs. Persistent storage must be configured separately where required.

RunPod installation has been tested in the documented environment. Google Colab compatibility has not yet been verified.

## License

The original source code of Pexels Video Studio is licensed under the **MIT License**. See [LICENSE](LICENSE) for the full license text.

Third-party models, libraries, FFmpeg binaries, and Pexels footage remain subject to their respective licenses and terms. Relevant notices are provided in the licenses directory and the shared model package.

## Project Status

- Windows desktop build tested on an NVIDIA RTX 3060 Laptop GPU.
- RunPod tested on an NVIDIA RTX PRO 6000 Blackwell Server Edition GPU instance.
- GPU-accelerated SigLIP and AEGIS inference tested.
- Automotive video search, filtering, and downloading tested on RunPod.
- Automated installation and model integrity verification tested.
- Clean project installation and backend startup verified on RunPod.
- Google Colab compatibility testing pending.

The application includes five video categories, SigLIP analysis, AEGIS authenticity assessment, video review, and download management.

## Third-Party Software

The Windows installer includes unmodified
7-Zip 26.06 components for archive extraction.

- Copyright (C) 1999-2026 Igor Pavlov.
- License: GNU LGPL 2.1 or later, BSD 2-Clause,
  BSD 3-Clause, and applicable unRAR restrictions.
- Official website: https://www.7-zip.org/
- Source code: https://www.7-zip.org/download.html
- License notices: [7-Zip License](licenses/7zip-license.txt)

**Pexels Video Studio - Discover. Analyze. Review. Download.**
