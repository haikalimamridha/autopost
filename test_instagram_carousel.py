
import json
from pathlib import Path

from core.image_hosting import upload_images
from core.instagram_api import (
    create_image_container,
    create_carousel_container,
    wait_until_ready,
    publish_carousel,
)

def main():
    with open("listing.json", "r", encoding="utf-8") as file:
        data = json.load(file)

    photo_folder = Path(data["photos"])

    photos = [
        str(path)
        for path in sorted(photo_folder.iterdir())
        if path.is_file()
        and path.suffix.lower() in [".jpg", ".jpeg"]
    ]

    if not 2 <= len(photos) <= 10:
        raise ValueError(
            f"Carousel membutuhkan 2–10 foto JPEG. "
            f"Saat ini ditemukan {len(photos)} foto."
        )

    print(f"\nDitemukan {len(photos)} foto.")

    print("\n=== UPLOAD KE CLOUDINARY ===")
    urls = upload_images(photos)

    print("\n=== MEMBUAT CONTAINER FOTO ===")
    children = []

    for index, url in enumerate(urls, start=1):
        print(f"Membuat container foto {index}/{len(urls)}...")
        container_id = create_image_container(url)
        children.append(container_id)
        print("Container berhasil:", container_id)

    print("\n=== MEMBUAT CONTAINER CAROUSEL ===")
    carousel_id = create_carousel_container(
        children,
        data.get("description", "")
    )

    print("Carousel container:", carousel_id)

    print("\n=== MEMERIKSA STATUS CAROUSEL ===")
    wait_until_ready(carousel_id)

    print("\nCarousel siap dipublikasikan.")
    print("Judul:", data["title"])
    print("Jumlah foto:", len(photos))
    print("Caption:", data.get("description", ""))

    confirmation = input(
        "\nPublikasikan carousel ke Instagram sekarang? (y/n): "
    ).strip().lower()

    if confirmation != "y":
        print("Publikasi dibatalkan. Container belum dipublikasikan.")
        return

    print("\n=== MEMUBLIKASIKAN INSTAGRAM ===")
    media_id = publish_carousel(carousel_id)

    print("\nBERHASIL DIPUBLIKASIKAN!")
    print("Instagram Media ID:", media_id)

if __name__ == "__main__":
    main()
