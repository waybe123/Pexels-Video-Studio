"""Install Windows x64 FFmpeg binaries for Pexels Video Studio."""

from pathlib import Path
import shutil
import tempfile
import urllib.request
import zipfile

URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"


def main():
    project = Path(__file__).resolve().parents[1]
    target = project / "dist" / "Pexels Video Studio" / "bin"
    target.mkdir(parents=True, exist_ok=True)

    print("===== WINDOWS FFMPEG INSTALLATION =====")

    with tempfile.TemporaryDirectory() as temporary:
        archive = Path(temporary) / "ffmpeg.zip"

        print("DOWNLOADING WINDOWS FFMPEG...")
        urllib.request.urlretrieve(URL, archive)

        print("DOWNLOAD COMPLETE")
        print("ARCHIVE SIZE:", round(archive.stat().st_size / 1024**2, 2), "MB")

        with zipfile.ZipFile(archive) as z:
            for name in ["ffmpeg.exe", "ffprobe.exe"]:
                matches = [
                    member for member in z.namelist()
                    if member.lower().endswith("/bin/" + name)
                ]

                if len(matches) != 1:
                    raise RuntimeError(
                        f"Expected exactly one {name}, found {len(matches)}"
                    )

                destination = target / name

                with z.open(matches[0]) as source:
                    with destination.open("wb") as output:
                        shutil.copyfileobj(source, output)

                with destination.open("rb") as file:
                    signature = file.read(2)

                if signature != b"MZ":
                    destination.unlink(missing_ok=True)
                    raise RuntimeError(f"Invalid Windows executable: {name}")

                print("INSTALLED:", destination)
                print("SIZE:", round(destination.stat().st_size / 1024**2, 2), "MB")

    print("\nFFMPEG: READY")
    print("FFPROBE: READY")
    print("WINDOWS FFMPEG INSTALLATION COMPLETE")


if __name__ == "__main__":
    main()
