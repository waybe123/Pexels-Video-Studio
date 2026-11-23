from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "cache" / "gpu_test"
OUTPUT = ROOT / "cache" / "siglip_contact_sheet.jpg"

video_dirs = sorted(
    p for p in SOURCE.iterdir() if p.is_dir()
)

CELL_W = 320
CELL_H = 220
LABEL_H = 35
COLS = 5
ROWS = len(video_dirs)

sheet = Image.new(
    "RGB",
    (COLS * CELL_W, ROWS * (CELL_H + LABEL_H)),
    "white"
)

draw = ImageDraw.Draw(sheet)

for row, video_dir in enumerate(video_dirs):
    frames = sorted(video_dir.glob("frame_*.jpg"))[:5]

    for col, frame_path in enumerate(frames):
        with Image.open(frame_path) as img:
            img = img.convert("RGB")
            img.thumbnail((CELL_W - 10, CELL_H - 10))

            x = col * CELL_W + (CELL_W - img.width) // 2
            y = row * (CELL_H + LABEL_H) + (CELL_H - img.height) // 2

            sheet.paste(img, (x, y))

        draw.text(
            (
                col * CELL_W + 10,
                row * (CELL_H + LABEL_H) + CELL_H + 5
            ),
            f"Video {video_dir.name} - Kare {col + 1}",
            fill="black"
        )

sheet.save(OUTPUT, quality=90)

print("Görsel oluşturuldu:", OUTPUT)
print("Video sayısı:", ROWS)
print("Görsel boyutu:", sheet.size)
