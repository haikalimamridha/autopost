
from core.image_hosting import upload_images
from core.instagram_api import (
    create_image_container,
    create_carousel_container,
    wait_until_ready,
    publish_carousel,
)
import tempfile
from pathlib import Path
from PIL import Image, ImageOps


def crop_photos_for_instagram(files, output_dir):
    """
    Memastikan rasio foto berada di antara 4:5 dan 1.91:1.
    Foto yang tidak sesuai akan di-crop dari bagian tengah.
    Foto asli tidak diubah.
    """
    prepared_files = []

    min_ratio = 4 / 5
    max_ratio = 1.91

    for index, file in enumerate(files, start=1):
        image = Image.open(file)
        image = ImageOps.exif_transpose(image)

        width, height = image.size
        ratio = width / height

        # Foto sudah sesuai, gunakan foto asli
        if min_ratio <= ratio <= max_ratio:
            image.close()
            prepared_files.append(file)
            print(f"[AMAN] {Path(file).name}: rasio sesuai")
            continue

        print(f"[CROP] {Path(file).name}: {width}x{height}")

        # Terlalu tinggi: crop bagian atas dan bawah
        if ratio < min_ratio:
            new_height = int(width / min_ratio)
            top = (height - new_height) // 2

            image = image.crop((
                0,
                top,
                width,
                top + new_height
            ))

        # Terlalu lebar: crop bagian kiri dan kanan
        elif ratio > max_ratio:
            new_width = int(height * max_ratio)
            left = (width - new_width) // 2

            image = image.crop((
                left,
                0,
                left + new_width,
                height
            ))

        output_path = Path(output_dir) / f"instagram_{index}.jpg"

        # Simpan sebagai JPEG
        if image.mode != "RGB":
            image = image.convert("RGB")

        image.save(
            output_path,
            format="JPEG",
            quality=95,
            optimize=True
        )

        print(f"[BERHASIL CROP] {output_path.name}: {image.size}")

        image.close()
        prepared_files.append(str(output_path))

    return prepared_files

def publish_instagram(data, files):
    # Validasi jumlah foto
    if not 2 <= len(files) <= 10:
        raise ValueError(
            f"Carousel Instagram membutuhkan 2–10 foto. "
            f"Foto ditemukan: {len(files)}"
        )

    caption = (
        f"{data.get('title', '')}\n"
        f"Size: {data.get('size', '-')}\n\n"
        f"{data.get('description', '')}\n\n"
        f"Price: Rp{int(data.get('price', 0)):,}".replace(",", ".")
    )

    print("\n=== DATA INSTAGRAM ===")
    print("Username: 666thrift_id")
    print("Judul:", data.get("title", ""))
    print("Jumlah foto:", len(files))
    print("Caption:", caption)

    print("\n=== MEMERIKSA DAN CROP FOTO ===")

    with tempfile.TemporaryDirectory() as temp_dir:
        prepared_files = crop_photos_for_instagram(
            files,
            temp_dir
        )

        print("\n=== UPLOAD KE CLOUDINARY ===")
        urls = upload_images(prepared_files)

    # Buat container setiap foto
    print("\n=== MEMBUAT CONTAINER FOTO ===")
    children = []

    for index, url in enumerate(urls, start=1):
        print(f"Membuat container foto {index}/{len(urls)}...")

        container_id = create_image_container(url)
        children.append(container_id)

        print("Container berhasil dibuat:", container_id)

    # Buat container carousel
    print("\n=== MEMBUAT CONTAINER CAROUSEL ===")

    carousel_id = create_carousel_container(
        children,
        caption
    )

    print("Carousel container:", carousel_id)

    # Tunggu sampai siap
    print("\n=== MEMERIKSA STATUS CAROUSEL ===")
    wait_until_ready(carousel_id)

    print("\n=== RINGKASAN POSTINGAN ===")
    print("Akun Instagram: 666thrift_id")
    print("Produk:", data.get("title", ""))
    print("Jumlah foto:", len(files))
    print("Caption:", caption)
    print("Status: Siap dipublikasikan")

    # Konfirmasi pengguna
    confirmation = input(
        "\nPublikasikan carousel ke Instagram sekarang? (y/n): "
    ).strip().lower()

    if confirmation != "y":
        print("\nPublikasi Instagram dibatalkan.")
        print("Container tidak diterbitkan.")
        return False

    # Publish
    print("\n=== MEMPUBLIKASIKAN INSTAGRAM ===")

    media_id = publish_carousel(carousel_id)

    print("\n=== INSTAGRAM BERHASIL DIPUBLIKASIKAN ===")
    print("Instagram Media ID:", media_id)

    return True
