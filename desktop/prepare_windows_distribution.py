from pathlib import Path
import shutil
import sys


def main():
    project = Path(__file__).resolve().parents[1]
    dist = project / "dist" / "Pexels Video Studio"
    internal = dist / "_internal"

    print("===== WINDOWS DISTRIBUTION PREPARATION =====")

    exe = dist / "Pexels Video Studio.exe"

    if not exe.is_file():
        raise SystemExit(
            "ERROR: Windows EXE not found. Build with PyInstaller first."
        )

    if not internal.is_dir():
        raise SystemExit("ERROR: _internal directory not found.")

    resources = [
        ("models/siglip", "models/siglip"),
        ("models/aegis", "models/aegis"),
        ("frontend/dist", "frontend/dist"),
    ]

    print("\n===== PRE-FLIGHT VALIDATION =====")

    required_sources = [
        "bin/ffmpeg.exe",
        "bin/ffprobe.exe",
        "licenses/FFMPEG_LICENSE.txt",
        "licenses/FFMPEG_README.txt",
        "licenses/FFMPEG_SOURCE_NOTICE.txt",
        "licenses/APACHE_LICENSE_2.0.txt",
        "licenses/AEGIS_MIT_LICENSE.txt",
        "licenses/MODEL_LICENSE_NOTICE.txt",
    ]

    for relative in required_sources:
        source_file = project / relative

        if not source_file.is_file():
            raise SystemExit(
                f"ERROR: Required source missing before moving resources: {relative}"
            )

        print("PREFLIGHT PASS:", relative)

    required_resource_files = [
        "models/siglip/model.safetensors",
        "models/aegis/checkpoints/phase2/checkpoint_best.pt",
        "models/aegis/dinov2/model.safetensors",
        "models/aegis/repository/src/branches/detector_model.py",
        "models/aegis/repository/src/branches/inference.py",
        "models/aegis/repository/src/branches/pixel_branch.py",
        "frontend/dist/index.html",
    ]

    for relative in required_resource_files:
        internal_file = internal / relative
        distributed_file = dist / relative

        if not internal_file.is_file() and not distributed_file.is_file():
            raise SystemExit(
                f"ERROR: Required resource missing before moving: {relative}"
            )

        print("RESOURCE PREFLIGHT PASS:", relative)

    for source_rel, target_rel in resources:
        source = internal / source_rel
        target = dist / target_rel

        if not source.is_dir():
            if target.is_dir():
                print("ALREADY PREPARED:", target_rel)
                continue

            raise SystemExit(
                f"ERROR: Missing resource directory: {source}"
            )

        target.parent.mkdir(parents=True, exist_ok=True)

        if target.exists():
            raise SystemExit(
                f"ERROR: Target already exists: {target}"
            )

        shutil.move(str(source), str(target))
        print("MOVED:", target_rel)

    # Verify essential application resources after relocation.
    required_files = [
        "models/siglip/model.safetensors",
        "models/aegis/checkpoints/phase2/checkpoint_best.pt",
        "models/aegis/dinov2/model.safetensors",
        "models/aegis/repository/src/branches/detector_model.py",
        "models/aegis/repository/src/branches/inference.py",
        "models/aegis/repository/src/branches/pixel_branch.py",
        "frontend/dist/index.html",
    ]

    print("\\n===== RESOURCE VALIDATION =====")

    for relative in required_files:
        resource = dist / relative

        if not resource.is_file():
            raise SystemExit(
                f"ERROR: Required resource missing: {relative}"
            )

        print("PASS:", relative)

    (dist / "downloads").mkdir(exist_ok=True)
    (dist / "bin").mkdir(exist_ok=True)

    # Copy verified Windows x64 FFmpeg executables.
    for name in ["ffmpeg.exe", "ffprobe.exe"]:
        source = project / "bin" / name
        target = dist / "bin" / name

        if not source.is_file():
            raise SystemExit(
                f"ERROR: Windows FFmpeg binary missing: {source}"
            )

        with source.open("rb") as file:
            if file.read(2) != b"MZ":
                raise SystemExit(
                    f"ERROR: Invalid Windows executable: {source}"
                )

        shutil.copy2(source, target)

        if target.stat().st_size != source.stat().st_size:
            raise SystemExit(
                f"ERROR: FFmpeg copy verification failed: {name}"
            )

        print("WINDOWS FFMPEG COPIED:", name)

    license_source = project / "licenses" / "FFMPEG_LICENSE.txt"
    license_target = dist / "licenses" / "FFMPEG_LICENSE.txt"

    if not license_source.is_file():
        raise SystemExit("ERROR: FFmpeg license file missing.")

    license_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(license_source, license_target)
    print("FFMPEG LICENSE COPIED:", license_target)

    readme_source = project / "licenses" / "FFMPEG_README.txt"
    readme_target = dist / "licenses" / "FFMPEG_README.txt"

    if not readme_source.is_file():
        raise SystemExit("ERROR: FFmpeg README missing.")

    shutil.copy2(readme_source, readme_target)
    print("FFMPEG README COPIED:", readme_target)

    notice_source = project / "licenses" / "FFMPEG_SOURCE_NOTICE.txt"
    notice_target = dist / "licenses" / "FFMPEG_SOURCE_NOTICE.txt"

    if not notice_source.is_file():
        raise SystemExit("ERROR: FFmpeg source notice missing.")

    shutil.copy2(notice_source, notice_target)
    print("FFMPEG SOURCE NOTICE COPIED:", notice_target)

    model_license_files = [
        "APACHE_LICENSE_2.0.txt",
        "AEGIS_MIT_LICENSE.txt",
        "MODEL_LICENSE_NOTICE.txt",
    ]

    for filename in model_license_files:
        license_source = project / "licenses" / filename
        license_destination = dist / "licenses" / filename

        if not license_source.is_file():
            raise SystemExit(
                f"ERROR: Missing model license: {filename}"
            )

        license_destination.parent.mkdir(
            parents=True, exist_ok=True
        )

        shutil.copy2(license_source, license_destination)

        if (
            license_source.stat().st_size
            != license_destination.stat().st_size
        ):
            raise SystemExit(
                f"ERROR: License copy size mismatch: {filename}"
            )

        print("MODEL LICENSE COPIED:", filename)


    print("\n===== FINAL STRUCTURE =====")

    for name in [
        "Pexels Video Studio.exe",
        "_internal",
        "models/siglip",
        "models/aegis",
        "frontend/dist",
        "downloads",
        "bin",
    ]:
        path = dist / name
        print(name, "OK" if path.exists() else "MISSING")

    print("\nWindows FFmpeg binaries copied automatically.")
    print("WINDOWS DISTRIBUTION PREPARATION COMPLETE")


if __name__ == "__main__":
    main()
