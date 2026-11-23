import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from desktop.paths import app_root
ROOT = app_root()

sys.path.insert(0, str(ROOT / "src"))

app = FastAPI(
    title="Pexels Video Studio",
    version="1.0.0"
)


@app.get("/api/health")
def health():
    return {
        "status": "online",
        "application": "Pexels Video Studio",
        "version": "1.0.0"
    }


@app.get("/api/categories")
def categories():
    return {
        "categories": [
            {
                "id": "automotive",
                "name": "Automotive",
                "description": (
                    "20 popular car brands and "
                    "general automotive footage."
                ),
                "available": True
            },
            {
                "id": "aviation",
                "name": "Aviation",
                "description": (
                    "Commercial aircraft, military jets, "
                    "helicopters, private aviation and airports."
                ),
                "available": True
            },
            {
                "id": "marine",
                "name": "Marine",
                "description": (
                    "Yachts, ships, submarines, naval vessels "
                    "and maritime footage."
                ),
                "available": True
            },
            {
                "id": "architecture",
                "name": "Architecture",
                "description": (
                    "Modern villas, skyscrapers, luxury interiors, "
                    "historic buildings and architectural details."
                ),
                "available": True
            },
            {
                "id": "nature",
                "name": "Nature",
                "description": (
                    "Forests, mountains, waterfalls, oceans, "
                    "wildlife and cinematic natural landscapes."
                ),
                "available": True
            }
        ]
    }


@app.get("/api/settings")
def settings():
    return {
        "resolutions": ["720p", "1080p", "4K"],
        "default_resolution": "1080p",
        "default_video_count": 100,
        "minimum_video_count": 1
    }



import requests
from pydantic import BaseModel, SecretStr
from fastapi import HTTPException


class PexelsConnection(BaseModel):
    api_key: SecretStr


@app.post("/api/connect")
def connect(payload: PexelsConnection):
    api_key = payload.api_key.get_secret_value().strip()

    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="Please enter your Pexels API key."
        )

    try:
        response = requests.get(
            "https://api.pexels.com/videos/search",
            headers={"Authorization": api_key},
            params={"query": "car", "per_page": 1},
            timeout=(10, 20)
        )

    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to Pexels. Please try again."
        )

    if response.status_code in (401, 403):
        raise HTTPException(
            status_code=401,
            detail="Invalid Pexels API key."
        )

    if response.status_code == 429:
        raise HTTPException(
            status_code=429,
            detail="Pexels API rate limit reached."
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Pexels service is temporarily unavailable."
        )

    return {
        "connected": True,
        "message": "Successfully connected to Pexels."
    }



import asyncio
import json

from typing import Literal
from pydantic import Field
from fastapi import Request
from fastapi.responses import StreamingResponse
from backend.jobs import create_job, public_job


class AnalysisRequest(BaseModel):
    api_key: SecretStr
    category: Literal["automotive", "aviation", "marine", "architecture", "nature"] = "automotive"
    target_count: int = Field(default=100, ge=1, le=10000)
    quality: Literal["720p", "1080p", "4K"] = "1080p"


@app.post("/api/analyze", status_code=202)
def start_analysis(payload: AnalysisRequest):
    api_key = payload.api_key.get_secret_value().strip()

    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="Please enter your Pexels API key."
        )

    try:
        job_id = create_job(
            api_key=api_key,
            target_count=payload.target_count,
            quality=payload.quality,
            category=payload.category
        )

    except RuntimeError:
        raise HTTPException(
            status_code=409,
            detail="Another processing job is active."
        )

    return {
        "job_id": job_id,
        "status": "queued"
    }


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    job = public_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Processing job not found."
        )

    return job


@app.get("/api/jobs/{job_id}/events")
async def job_events(job_id: str, request: Request):
    if public_job(job_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Processing job not found."
        )

    async def stream():
        while not await request.is_disconnected():
            job = public_job(job_id)

            if job is None:
                break

            yield "data: " + json.dumps(job) + "\n\n"

            if job["status"] in {
                "ready",
                "no_results",
                "completed",
                "cancelled",
                "error"
            }:
                break

            await asyncio.sleep(0.5)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )



from backend.jobs import start_download, cancel_job


@app.post("/api/jobs/{job_id}/download", status_code=202)
def approve_download(job_id: str):
    try:
        start_download(job_id)

    except KeyError:
        raise HTTPException(
            status_code=404,
            detail="Processing job not found."
        )

    except RuntimeError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )

    return {
        "job_id": job_id,
        "status": "downloading"
    }


@app.post("/api/jobs/{job_id}/cancel")
def cancel_download(job_id: str):
    try:
        cancel_job(job_id)

    except KeyError:
        raise HTTPException(
            status_code=404,
            detail="Processing job not found."
        )

    except RuntimeError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        )

    return {
        "job_id": job_id,
        "status": "cancelled"
    }


DIST = ROOT / "frontend" / "dist"

if DIST.is_dir():
    app.mount(
        "/",
        StaticFiles(directory=str(DIST), html=True),
        name="frontend"
    )
