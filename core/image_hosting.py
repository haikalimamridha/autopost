
import os
from pathlib import Path

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv


# Baca konfigurasi dari .env
load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True,
)


def upload_images(photo_paths):
    """
    Upload beberapa foto lokal ke Cloudinary.
    Mengembalikan daftar URL HTTPS.
    """

    urls = []

    if not os.getenv("CLOUDINARY_CLOUD_NAME"):
        raise ValueError("CLOUDINARY_CLOUD_NAME belum diatur.")

    if not os.getenv("CLOUDINARY_API_KEY"):
        raise ValueError("CLOUDINARY_API_KEY belum diatur.")

    if not os.getenv("CLOUDINARY_API_SECRET"):
        raise ValueError("CLOUDINARY_API_SECRET belum diatur.")

    for photo in photo_paths:
        path = Path(photo)

        if not path.is_file():
            raise FileNotFoundError(f"Foto tidak ditemukan: {path}")

        print(f"Mengunggah: {path.name}")

        result = cloudinary.uploader.upload(
            str(path),
            folder="autopost",
            public_id=path.stem,
            overwrite=True,
            resource_type="image",
        )

        secure_url = result["secure_url"]
        urls.append(secure_url)

        print("Berhasil:", secure_url)

    return urls
