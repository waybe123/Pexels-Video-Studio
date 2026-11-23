import time
import threading
from uuid import uuid4

from pipeline import VideoPipeline
from aviation_pipeline import AviationPipeline
from marine_pipeline import MarinePipeline
from architecture_pipeline import ArchitecturePipeline
from nature_pipeline import NaturePipeline
from download_planner import create_download_plan

JOBS = {}
LOCK = threading.RLock()

ACTIVE_STATES = {
    "queued",
    "analyzing",
    "planning",
    "ready",
    "downloading"
}


def update_job(job_id, **values):
    with LOCK:
        JOBS[job_id].update(values)


def public_job(job_id):
    with LOCK:
        job = JOBS.get(job_id)

        if job is None:
            return None

        return {
            "job_id": job_id,
            "status": job["status"],
            "stage": job["stage"],
            "target_count": job["target_count"],
            "quality": job["quality"],
            "category": job.get("category", "automotive"),
            "discovered": job["discovered"],
            "analyzed": job["analyzed"],
            "approved": job["approved"],
            "rejected": job["rejected"],
            "downloaded": job["downloaded"],
            "new_downloads": job.get("new_downloads", 0),
            "already_downloaded": job.get("already_downloaded", 0),
            "processed": job.get("processed", 0),
            "failed": job.get("failed", 0),
            "safety_blocked": job.get("safety_blocked", 0),
            "download_size_gb": job["download_size_gb"],
            "unknown_size_count": job["unknown_size_count"],
            "elapsed_seconds": round(
                (job["finished_at"] or time.monotonic())
                - job["started_at"], 1
            ),
            "error": job["error"]
        }


def create_job(api_key, target_count, quality, category="automotive"):
    with LOCK:
        if any(
            j["status"] in ACTIVE_STATES
            for j in JOBS.values()
        ):
            raise RuntimeError(
                "Another processing job is active."
            )

        if category not in ("automotive", "aviation", "marine", "architecture", "nature"):
            raise ValueError("Unsupported category")

        job_id = uuid4().hex

        JOBS[job_id] = {
            "category": category,
            "status": "queued",
            "stage": "starting",
            "target_count": target_count,
            "quality": quality,
            "discovered": 0,
            "analyzed": 0,
            "approved": 0,
            "rejected": 0,
            "downloaded": 0,
            "new_downloads": 0,
            "already_downloaded": 0,
            "download_size_gb": 0,
            "unknown_size_count": 0,
            "started_at": time.monotonic(),
            "finished_at": None,
            "error": None,
            "records": []
        }

    worker = threading.Thread(
        target=run_analysis,
        args=(job_id, api_key, target_count, quality, category),
        daemon=True
    )

    worker.start()

    return job_id


def run_analysis(job_id, api_key, target_count, quality, category="automotive"):

    def progress(info):
        values = {}

        for key in (
            "stage",
            "discovered",
            "analyzed",
            "approved",
            "rejected"
        ):
            if key in info:
                values[key] = info[key]

        update_job(job_id, **values)

    try:
        update_job(
            job_id,
            status="analyzing",
            stage="searching"
        )

        pipeline = (
            AviationPipeline()
            if category == "aviation"
            else MarinePipeline()
            if category == "marine"
            else ArchitecturePipeline()
            if category == "architecture"
            else NaturePipeline()
            if category == "nature"
            else VideoPipeline()
        )

        result = pipeline.run(
            api_key=api_key,
            target_count=target_count,
            quality=quality,
            progress_callback=progress
        )

        approved = result["approved"]

        update_job(
            job_id,
            status="planning",
            stage="calculating_download_size",
            discovered=result["discovered"],
            analyzed=result["analyzed"],
            approved=len(approved),
            rejected=len(result["rejected"])
        )

        if not approved:
            update_job(
                job_id,
                status="no_results",
                stage="analysis_complete",
                finished_at=time.monotonic()
            )
            return

        plan = create_download_plan(approved)

        update_job(
            job_id,
            status="ready",
            stage="analysis_complete",
            records=approved,
            download_size_gb=plan["known_gb"],
            unknown_size_count=plan["unknown_count"],
            finished_at=time.monotonic()
        )

    except Exception:
        import traceback
        traceback.print_exc()
        update_job(
            job_id,
            status="error",
            stage="error",
            error="Video analysis failed. Please try again.",
            finished_at=time.monotonic()
        )


def start_download(job_id):
    with LOCK:
        job = JOBS.get(job_id)

        if job is None:
            raise KeyError("Job not found.")

        if job["status"] != "ready":
            raise RuntimeError("Job is not ready for download.")

        if not job["records"]:
            raise RuntimeError("No approved videos.")

        job.update(
            status="downloading",
            stage="downloading",
            started_at=time.monotonic(),
            finished_at=None,
            downloaded=0,
            new_downloads=0,
            already_downloaded=0,
            processed=0,
            failed=0,
            safety_blocked=0,
            error=None
        )

    worker = threading.Thread(
        target=run_download,
        args=(job_id,),
        daemon=True
    )

    worker.start()


def run_download(job_id):
    with LOCK:
        records = list(JOBS[job_id]["records"])

    def progress(info):
        update_job(
            job_id,
            stage="downloading",
            downloaded=info.get("downloaded", 0),
            processed=info.get("processed", 0)
        )

    try:
        with LOCK:
            category = JOBS[job_id].get("category", "automotive")

        pipeline = (
            AviationPipeline()
            if category == "aviation"
            else MarinePipeline()
            if category == "marine"
            else ArchitecturePipeline()
            if category == "architecture"
            else NaturePipeline()
            if category == "nature"
            else VideoPipeline()
        )

        results = pipeline.download_approved(
            records,
            progress_callback=progress
        )

        new_downloads = sum(
            r.get("status") == "downloaded" for r in results
        )
        already_downloaded = sum(
            r.get("status") == "already_downloaded" for r in results
        )

        successful = sum(
            r.get("status") in (
                "downloaded", "already_downloaded"
            )
            for r in results
        )

        safety_blocked = sum(
            "failed final download safety checks"
            in str(r.get("error", "")).lower()
            for r in results
        )

        failed = len(results) - successful - safety_blocked

        update_job(
            job_id,
            status="completed",
            stage="download_complete",
            downloaded=successful,
            new_downloads=new_downloads,
            already_downloaded=already_downloaded,
            processed=len(results),
            failed=failed,
            safety_blocked=safety_blocked,
            finished_at=time.monotonic(),
            records=[]
        )

    except Exception:
        update_job(
            job_id,
            status="error",
            stage="error",
            error="Video download failed. Please try again.",
            finished_at=time.monotonic(),
            records=[]
        )


def cancel_job(job_id):
    with LOCK:
        job = JOBS.get(job_id)

        if job is None:
            raise KeyError("Job not found.")

        if job["status"] != "ready":
            raise RuntimeError(
                "Only jobs awaiting download can be cancelled."
            )

        job.update(
            status="cancelled",
            stage="cancelled",
            records=[],
            finished_at=time.monotonic()
        )
