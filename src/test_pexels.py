import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("PEXELS_API_KEY")

if not API_KEY:
    raise SystemExit("HATA: Pexels API anahtarı bulunamadı.")

url = "https://api.pexels.com/videos/search"

params = {
    "query": "BMW",
    "per_page": 10,
    "page": 1,
}

try:
    response = requests.get(
        url,
        headers={"Authorization": API_KEY},
        params=params,
        timeout=30,
    )

    print("HTTP STATUS:", response.status_code)

    if response.status_code != 200:
        print("API isteği başarısız.")
        print(response.text[:500])
        raise SystemExit(1)

    data = response.json()
    videos = data.get("videos", [])

    print("TOPLAM BULUNAN:", data.get("total_results", "Bilinmiyor"))
    print("BU SAYFADAKİ:", len(videos))
    print("-" * 60)

    for i, video in enumerate(videos, 1):
        files = video.get("video_files", [])

        print(f"\n{i}. VIDEO")
        print("ID:", video.get("id"))
        print("Süre:", video.get("duration"), "saniye")
        print("Çözünürlük:", video.get("width"), "x", video.get("height"))
        print("Dosya seçenekleri:", len(files))
        print("Pexels sayfası:", video.get("url"))

except requests.RequestException as e:
    print("BAĞLANTI HATASI:", e)
    raise SystemExit(1)
