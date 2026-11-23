import tempfile

from automotive_search import search_automotive
from preview_engine import PreviewEngine
from auto_filter import AutoVideoFilter
from download_engine import DownloadEngine


class VideoPipeline:
    def __init__(self):
        self.preview = PreviewEngine(frame_count=5)
        self.filter = None

    def run(
        self,
        api_key,
        target_count=100,
        quality="1080p",
        progress_callback=None,
    ):
        def report(stage, **data):
            if progress_callback:
                progress_callback({
                    "stage": stage,
                    **data,
                })

        report("searching")

        candidate_limit = max(target_count * 5, 200)

        candidates, requests_used = search_automotive(
            api_key=api_key,
            target_count=candidate_limit,
            quality=quality,
            progress_callback=lambda info: report(
                "searching", **info
            ),
        )

        report(
            "loading_models",
            discovered=len(candidates),
        )

        if not candidates:
            return {
                "discovered": 0,
                "analyzed": 0,
                "approved": [],
                "rejected": [],
                "requests_used": requests_used,
            }

        self.filter = AutoVideoFilter()

        approved = []
        rejected = []
        analyzed = 0

        for video in candidates:
            video_id = video["id"]

            try:
                with tempfile.TemporaryDirectory() as temp:
                    video_path, frame_paths = self.preview.prepare(
                        video, temp
                    )

                    decision = self.filter.analyze(
                        video_path,
                        frame_paths,
                    )

                    if decision["approved"]:
                        preview_files = (
                            video.get("preview_files")
                            or video["video_files"]
                        )

                        def area(f):
                            return f["width"] * f["height"]

                        low_file = min(
                            preview_files, key=area
                        )

                        high_file = min(
                            video["video_files"], key=area
                        )

                        low_decision = decision

                        if low_file["link"] != high_file["link"]:
                            verification_video = dict(video)
                            verification_video["preview_files"] = [
                                high_file
                            ]

                            with tempfile.TemporaryDirectory() as verify_temp:
                                high_path, high_frames = self.preview.prepare(
                                    verification_video,
                                    verify_temp,
                                )

                                decision = self.filter.analyze(
                                    high_path,
                                    high_frames,
                                )

                            decision["preview_analysis"] = low_decision
                            decision["high_resolution_verified"] = True

                        else:
                            decision["high_resolution_verified"] = True

                analyzed += 1

                record = {
                    "video": video,
                    "analysis": decision,
                }

                if decision["approved"]:
                    approved.append(record)
                else:
                    rejected.append(record)

            except Exception as exc:
                analyzed += 1
                rejected.append({
                    "video": video,
                    "analysis": {
                        "approved": False,
                        "reason": "processing_error",
                        "error": str(exc),
                    },
                })

            report(
                "analyzing",
                discovered=len(candidates),
                analyzed=analyzed,
                approved=len(approved),
                rejected=len(rejected),
            )

            if len(approved) >= target_count:
                break

        report(
            "analysis_complete",
            discovered=len(candidates),
            analyzed=analyzed,
            approved=len(approved),
            rejected=len(rejected),
        )

        return {
            "discovered": len(candidates),
            "analyzed": analyzed,
            "approved": approved,
            "rejected": rejected,
            "requests_used": requests_used,
        }


    def download_approved(self, approved, progress_callback=None):
        downloader = DownloadEngine()
        results = []

        for index, record in enumerate(approved, 1):
            try:
                analysis = record.get("analysis", {})
                siglip = analysis.get("siglip") or {}
                aegis = analysis.get("aegis") or {}

                car_ratio = siglip.get("car_frame_ratio")
                ai_score = aegis.get("ai_probability")
                disagreement = aegis.get("disagreement")

                def valid_score(value, minimum, maximum):
                    return (
                        isinstance(value, (int, float))
                        and not isinstance(value, bool)
                        and minimum <= value <= maximum
                    )

                if not (
                    analysis.get("approved") is True
                    and valid_score(car_ratio, 0.6, 1.0)
                    and valid_score(ai_score, 0.0, 0.15)
                    and valid_score(disagreement, 0.0, 0.05)
                ):
                    raise ValueError(
                        "Video failed final download safety checks."
                    )

                result = downloader.download(record)
                results.append(result)
            except Exception as exc:
                results.append({
                    "status": "error",
                    "video_id": record["video"]["id"],
                    "error": str(exc),
                })

            if progress_callback:
                progress_callback({
                    "stage": "downloading",
                    "processed": index,
                    "total": len(approved),
                    "downloaded": sum(
                        r["status"] in (
                            "downloaded",
                            "already_downloaded"
                        )
                        for r in results
                    ),
                })

        return results


if __name__ == "__main__":
    print("Video pipeline module ready.")
    print("No searches or GPU analysis performed.")
