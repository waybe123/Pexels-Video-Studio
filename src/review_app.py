import gradio as gr
from pipeline import VideoPipeline
from download_planner import create_download_plan

with gr.Blocks(title="Pexels Video Studio") as demo:

    gr.Markdown("# Pexels Video Studio")
    gr.Markdown(
        "Fully automated video discovery, content analysis "
        "and downloading platform."
    )

    with gr.Row():
        with gr.Column():
            gr.Markdown("### Search Settings")

            api_key = gr.Textbox(
                label="Pexels API Key",
                type="password",
                placeholder="Enter your Pexels API key"
            )

            category = gr.Dropdown(
                choices=["Automotive"],
                value="Automotive",
                label="Category"
            )

            gr.Markdown(
                "**Automotive:** 20 popular car brands "
                "+ general automotive footage."
            )

            video_count = gr.Number(
                label="Number of Videos",
                value=100,
                minimum=1,
                precision=0
            )

            quality = gr.Dropdown(
                choices=["720p", "1080p", "4K"],
                value="1080p",
                label="Minimum Resolution"
            )

            start = gr.Button(
                "Start Automatic Processing",
                variant="primary",
                interactive=True
            )

            approve_download = gr.Button(
                "Ready for Download",
                variant="primary",
                interactive=False,
                visible=False,
                elem_id="ready-download-button"
            )

        with gr.Column():
            gr.Markdown("### Processing Status")

            status = gr.Textbox(
                label="Status",
                value="System ready. Automatic processing is available.",
                interactive=False
            )

            discovered = gr.Number(
                label="Videos Discovered",
                value=0,
                interactive=False
            )

            analyzed = gr.Number(
                label="Videos Analyzed",
                value=0,
                interactive=False
            )

            accepted = gr.Number(
                label="Videos Approved",
                value=0,
                interactive=False
            )

            downloaded = gr.Number(
                label="Videos Downloaded",
                value=0,
                interactive=False
            )

    gr.Markdown(
        "SigLIP verifies automotive content and AEGIS evaluates "
        "possible AI-generated footage. Videos that fail automatic "
        "checks are rejected."
    )


    gr.Markdown("### Batch Download Approval")

    download_summary = gr.Markdown(
        "No download plan available yet."
    )

    with gr.Row():
        cancel_download = gr.Button(
            "Cancel Download",
            interactive=False
        )

    gr.Markdown(
        "Downloads will only begin after batch approval. "
        "Individual video review is not required."
    )


    batch_state = gr.State(None)

    def run_analysis(api_key, category, count, quality, progress=gr.Progress()):
        if not api_key or not api_key.strip():
            raise gr.Error("Please enter your Pexels API key.")

        if category != "Automotive":
            raise gr.Error("Unsupported category.")

        count = int(count)

        if count < 1:
            raise gr.Error("Video count must be positive.")

        yield (
            "Searching and analyzing videos...",
            0, 0, 0,
            "Analysis in progress. Downloads are disabled.",
            None,
            gr.update(interactive=False, visible=False),
            gr.update(interactive=False),
            gr.update(
                value="Analyzing Videos...",
                interactive=False,
                visible=True
            ),
        )

        pipeline = VideoPipeline()

        def update_progress(info):
            stage = info.get("stage", "processing")
            discovered_count = info.get("discovered", 0)
            analyzed_count = info.get("analyzed", 0)

            if stage == "searching":
                current = info.get("query_index", 0)
                total = info.get("total_queries", 34)

                progress(
                    current / total if total else 0,
                    desc=f"Searching Pexels: {current}/{total}"
                )

            elif stage == "analyzing":
                progress(
                    analyzed_count / discovered_count
                    if discovered_count else 0,
                    desc=f"Analyzing: {analyzed_count}/{discovered_count}"
                )

        try:
            result = pipeline.run(
                api_key=api_key,
                target_count=count,
                quality=quality,
                progress_callback=update_progress,
            )

            plan = create_download_plan(result["approved"])

        except Exception as exc:
            yield (
                f"Processing failed: {type(exc).__name__}: {exc}",
                0, 0, 0,
                "Download plan unavailable.",
                None,
                gr.update(interactive=False, visible=False),
                gr.update(interactive=False),
                gr.update(
                    value="Start Automatic Processing",
                    interactive=True,
                    visible=True
                ),
            )
            return

        summary = (
            f"### Download Plan\n"
            f"Approved videos: {plan['video_count']}\n\n"
            f"Known download size: {plan['known_gb']} GB\n\n"
            f"Videos with unknown size: {plan['unknown_count']}\n\n"
            "Downloads require one batch approval."
        )

        yield (
            "Analysis completed.",
            result["discovered"],
            result["analyzed"],
            len(result["approved"]),
            summary,
            result["approved"],
            gr.update(
                value="Ready for Download",
                interactive=bool(plan["video_count"]),
                visible=bool(plan["video_count"])
            ),
            gr.update(interactive=bool(plan["video_count"])),
            gr.update(
                value="Start Automatic Processing",
                interactive=True,
                visible=not bool(plan["video_count"])
            ),
        )

    start.click(
        fn=run_analysis,
        inputs=[api_key, category, video_count, quality],
        outputs=[
            status,
            discovered,
            analyzed,
            accepted,
            download_summary,
            batch_state,
            approve_download,
            cancel_download,
            start,
        ],
        concurrency_id="video_processing",
        concurrency_limit=1,
        trigger_mode="once",
    )


    def run_download(approved, progress=gr.Progress()):
        if not approved:
            raise gr.Error("No approved videos available.")

        yield (
            "Downloading approved videos...",
            0,
            gr.update(
                value="Downloading Videos...",
                interactive=False,
                visible=True
            ),
            gr.update(interactive=False, visible=False),
            gr.update(interactive=False),
            approved,
        )


        def update_download_progress(info):
            processed = info.get("processed", 0)
            total = info.get("total", 0)
            downloaded_count = info.get("downloaded", 0)

            progress(
                processed / total if total else 0,
                desc=(
                    f"Processed {processed}/{total} videos | "
                    f"Successful: {downloaded_count}"
                ),
            )

        try:
            pipeline = VideoPipeline()
            results = pipeline.download_approved(
                approved,
                progress_callback=update_download_progress,
            )
        except Exception as exc:
            yield (
                f"Download failed: {exc}",
                0,
                gr.update(interactive=False, visible=False),
                gr.update(
                    value="Start Automatic Processing",
                    interactive=True,
                    visible=True
                ),
                gr.update(interactive=False),
                None,
            )
            return

        successful = sum(
            item.get("status") in ("downloaded", "already_downloaded")
            for item in results
        )

        blocked = sum(
            item.get("status") == "error"
            and "safety checks" in item.get("error", "").lower()
            for item in results
        )

        failed = len(results) - successful - blocked

        summary = (
            f"Download completed | "
            f"Successful: {successful} | "
            f"Failed: {failed} | "
            f"Safety blocked: {blocked}"
        )

        errors = [
            item for item in results
            if item.get("status") not in (
                "downloaded", "already_downloaded"
            )
        ]

        if errors:
            details = []
            for item in errors[:10]:
                video_id = item.get("video_id", "Unknown")
                error = str(
                    item.get("error")
                    or item.get("status")
                    or "Unknown error"
                )
                error = error.replace("\\n", " ")[:200]
                details.append(f"Video {video_id}: {error}")

            summary += " | Errors: " + " ; ".join(details)

            if len(errors) > 10:
                summary += f" | {len(errors) - 10} more errors"

        yield (
            summary,
            successful,
            gr.update(interactive=False, visible=False),
            gr.update(
                value="Start Automatic Processing",
                interactive=True,
                visible=True
            ),
            gr.update(interactive=False),
            None,
        )

    approve_download.click(
        fn=run_download,
        inputs=[batch_state],
        outputs=[
            status,
            downloaded,
            approve_download,
            start,
            cancel_download,
            batch_state,
        ],
        concurrency_id="video_processing",
        concurrency_limit=1,
        trigger_mode="once",
    )

    def cancel_batch():
        return (
            None,
            "Batch download cancelled.",
            "Download plan cancelled.",
            gr.update(interactive=False, visible=False),
            gr.update(
                value="Start Automatic Processing",
                interactive=True,
                visible=True
            ),
            gr.update(interactive=False),
        )

    cancel_download.click(
        fn=cancel_batch,
        inputs=[],
        outputs=[
            batch_state,
            status,
            download_summary,
            approve_download,
            start,
            cancel_download,
        ],
        concurrency_id="video_processing",
        concurrency_limit=1,
        trigger_mode="once",
    )

if __name__ == "__main__":
    demo.queue(default_concurrency_limit=1)
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        root_path="/proxy/7860",
        share=False,
          css="""
          @keyframes hourglass-turn {
              0%, 35% {
                  transform: rotate(0deg);
              }
              50%, 85% {
                  transform: rotate(180deg);
              }
              100% {
                  transform: rotate(360deg);
              }
          }

          .progress-text.meta-text::before,
          .progress-text .timer::before,
          .progress-text + .timer::before,
          .progress-level .timer::before,
          .progress-level .progress-time::before,
          .progress-time::before,
          .eta::before {
              content: "⏳";
              display: inline-block;
              font-size: 14px;
              margin-right: 7px;
              color: #f97316;
              animation: hourglass-turn 2s ease-in-out infinite;
              vertical-align: middle;
          }

          @media (prefers-reduced-motion: reduce) {
              .timer::before,
              .progress-time::before,
              .eta::before {
                  animation: none;
              }
          }

          #ready-download-button {
              background: #16a34a !important;
              border-color: #16a34a !important;
              color: white !important;
          }
          #ready-download-button:hover:not(:disabled) {
              background: #15803d !important;
          }
          #ready-download-button:disabled {
              background: #666666 !important;
              border-color: #666666 !important;
          }
          """
    )
