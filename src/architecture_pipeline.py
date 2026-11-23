import math
import tempfile

from architecture_search import search_architecture
from preview_engine import PreviewEngine
from architecture_filter import ArchitectureVideoFilter
from download_engine import DownloadEngine


class ArchitecturePipeline:

    def __init__(self):
        self.preview = PreviewEngine(frame_count=5)
        self.filter = None

    @staticmethod
    def valid_score(value, minimum, maximum):
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            and minimum <= value <= maximum
        )

    @staticmethod
    def file_area(item):
        return int(item["width"]) * int(item["height"])

    def run(
        self,
        api_key,
        target_count=100,
        quality="1080p",
        progress_callback=None,
    ):
        if not isinstance(target_count, int) or not 1 <= target_count <= 10000:
            raise ValueError("Target count must be between 1 and 10000")

        def report(stage, **data):
            if progress_callback:
                progress_callback({
                    "stage": stage,
                    **data,
                })

        report("searching")

        candidate_limit = max(target_count * 5, 200)

        search_result = search_architecture(
            api_key=api_key,
            target_count=candidate_limit,
            quality=quality,
            progress_callback=lambda info: report(
                "searching",
                **{k: v for k, v in info.items() if k != "stage"}
            ),
        )

        candidates = search_result["videos"]
        requests_used = search_result["requests_used"]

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

        self.filter = ArchitectureVideoFilter()

        approved = []
        rejected = []
        analyzed = 0

        for video in candidates:
            try:
                with tempfile.TemporaryDirectory() as temp:
                    video_path, frame_paths = self.preview.prepare(
                        video, temp
                    )

                    decision = self.filter.analyze(
                        video_path, frame_paths
                    )

                    if decision["approved"]:
                        preview_files = (
                            video.get("preview_files")
                            or video["video_files"]
                        )

                        low_file = min(
                            preview_files,
                            key=self.file_area
                        )

                        high_file = min(
                            video["video_files"],
                            key=self.file_area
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
                                    high_path, high_frames
                                )

                            decision["preview_analysis"] = low_decision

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

    def download_approved(
        self,
        approved,
        progress_callback=None,
    ):
        downloader = DownloadEngine(
            output_dir="downloads/architecture"
        )

        results = []

        for index, record in enumerate(approved, 1):
            try:
                analysis = record.get("analysis", {})
                video = record.get("video", {})

                siglip = analysis.get("siglip") or {}
                aegis = analysis.get("aegis") or {}

                architecture_ratio = siglip.get(
                    "architecture_frame_ratio"
                )

                ai_score = aegis.get("ai_probability")
                disagreement = aegis.get("disagreement")

                if not (
                    video.get("category") == "architecture"
                    and analysis.get("approved") is True
                    and analysis.get("high_resolution_verified") is True
                    and self.valid_score(
                        architecture_ratio, 0.6, 1.0
                    )
                    and self.valid_score(
                        ai_score, 0.0, 0.15
                    )
                    and self.valid_score(
                        disagreement, 0.0, 0.05
                    )
                ):
                    raise ValueError(
                        "Video failed Architecture download safety checks."
                    )

                result = downloader.download(record)
                results.append(result)

            except Exception as exc:
                results.append({
                    "status": "error",
                    "video_id": record.get(
                        "video", {}
                    ).get("id"),
                    "error": str(exc),
                })

            if progress_callback:
                progress_callback({
                    "stage": "downloading",
                    "processed": index,
                    "total": len(approved),
                    "downloaded": sum(
                        r.get("status") in (
                            "downloaded",
                            "already_downloaded"
                        )
                        for r in results
                    ),
                })

        return results


if __name__ == "__main__":
    print("Architecture pipeline module ready.")
    print("No API searches, GPU analysis or downloads performed.")
