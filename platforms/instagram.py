
from core.image_hosting import upload_images
from core.instagram_api import (
    create_image_container,
    create_carousel_container,
    wait_until_ready,
    publish_carousel,
)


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

    # Upload foto ke Cloudinary
    print("\n=== UPLOAD KE CLOUDINARY ===")
    urls = upload_images(files)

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
