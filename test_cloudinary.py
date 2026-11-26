
import json
from pathlib import Path

from core.image_hosting import upload_images


# Baca data listing
with open("listing.json", "r", encoding="utf-8") as file:
    data = json.load(file)


# Ambil semua foto dari folder listing
photo_folder = Path(data["photos"])

photos = [
    str(path)
    for path in sorted(photo_folder.iterdir())
    if path.is_file()
    and path.suffix.lower() in [".jpg", ".jpeg", ".png"]
]

print(f"\nDitemukan {len(photos)} foto.")

if not photos:
    raise Exception("Tidak ada foto yang ditemukan.")

# Upload ke Cloudinary
urls = upload_images(photos)

print("\n=== HASIL UPLOAD CLOUDINARY ===")

for index, url in enumerate(urls, start=1):
    print(f"{index}. {url}")

print(f"\nBerhasil mengunggah {len(urls)} foto.")
