"""Pexels Video Studio desktop launcher."""

import os
import sys
import time
import socket
import threading
import webbrowser
from pathlib import Path

import uvicorn

from desktop.gpu_check import check_gpu


HOST = "127.0.0.1"
PORT = 8765


def get_project_root():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def check_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        return sock.connect_ex((HOST, PORT)) == 0


def main():
    root = get_project_root()
    os.chdir(root)

    print("=" * 50)
    print("PEXELS VIDEO STUDIO")
    print("=" * 50)

    print("Checking NVIDIA GPU...")

    gpu = check_gpu()

    if not gpu["available"]:
        print("ERROR:", gpu["message"])
        return 1

    print("GPU:", gpu["name"])
    print("VRAM:", gpu["vram_gb"], "GB")

    frontend = root / "frontend" / "dist"

    if not frontend.is_dir():
        print("ERROR: Frontend build not found.")
        print("Expected:", frontend)
        return 1

    if check_port():
        print("ERROR: Port 8765 is already in use.")
        return 1

    print("Starting local application server...")

    def open_browser():
        for _ in range(60):
            if check_port():
                webbrowser.open(f"http://{HOST}:{PORT}")
                return
            time.sleep(0.25)

    threading.Thread(
        target=open_browser,
        daemon=True
    ).start()

    uvicorn.run(
        "backend.main:app",
        host=HOST,
        port=PORT,
        log_level="warning"
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
