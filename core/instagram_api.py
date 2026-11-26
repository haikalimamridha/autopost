import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / ".env"

load_dotenv()
token = os.getenv("INSTAGRAM_ACCESS_TOKEN", "")

API_VERSION = os.getenv("INSTAGRAM_API_VERSION", "v25.0")
BASE_URL = f"https://graph.facebook.com/{API_VERSION}"


def get_config():
    account_id = os.getenv("INSTAGRAM_ACCOUNT_ID")
    access_token = os.getenv("INSTAGRAM_ACCESS_TOKEN")

    if not account_id:
        raise ValueError("INSTAGRAM_ACCOUNT_ID belum diatur di .env")

    if not access_token:
        raise ValueError("INSTAGRAM_ACCESS_TOKEN belum diatur di .env")

    return account_id, access_token


def create_image_container(image_url):
    """Membuat container untuk satu foto carousel."""

    account_id, token = get_config()

    response = requests.post(
        f"{BASE_URL}/{account_id}/media",
        data={
            "image_url": image_url,
            "is_carousel_item": "true",
            "access_token": token,
        },
        timeout=60,
    )

    result = response.json()

    if not response.ok or "id" not in result:
        raise RuntimeError(
            f"Gagal membuat container foto: {result}"
        )

    return result["id"]


def create_carousel_container(children, caption):
    """Membuat satu container carousel dari ID foto."""

    account_id, token = get_config()

    if not 2 <= len(children) <= 10:
        raise ValueError(
            "Carousel Instagram harus berisi 2 sampai 10 foto."
        )

    response = requests.post(
        f"{BASE_URL}/{account_id}/media",
        data={
            "media_type": "CAROUSEL",
            "children": ",".join(children),
            "caption": caption,
            "access_token": token,
        },
        timeout=60,
    )

    result = response.json()

    if not response.ok or "id" not in result:
        raise RuntimeError(
            f"Gagal membuat container carousel: {result}"
        )

    return result["id"]


def wait_until_ready(container_id, max_attempts=20):
    """Menunggu sampai container siap dipublikasikan."""

    _, token = get_config()

    for attempt in range(max_attempts):
        response = requests.get(
            f"{BASE_URL}/{container_id}",
            params={
                "fields": "status_code",
                "access_token": token,
            },
            timeout=30,
        )

        result = response.json()

        if not response.ok:
            raise RuntimeError(
                f"Gagal memeriksa status container: {result}"
            )

        status = result.get("status_code")

        print(
            f"Status container: {status} "
            f"({attempt + 1}/{max_attempts})"
        )

        if status == "FINISHED":
            return True

        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(
                f"Container tidak dapat dipublikasikan: {result}"
            )

        time.sleep(3)

    raise TimeoutError(
        "Container belum siap setelah menunggu."
    )


def publish_carousel(container_id):
    """Menerbitkan carousel ke Instagram."""

    account_id, token = get_config()

    response = requests.post(
        f"{BASE_URL}/{account_id}/media_publish",
        data={
            "creation_id": container_id,
            "access_token": token,
        },
        timeout=60,
    )

    result = response.json()

    if not response.ok or "id" not in result:
        raise RuntimeError(
            f"Gagal memublikasikan carousel: {result}"
        )

    return result["id"]


def test_connection():
    _, token = get_config()

    response = requests.get(
        f"{BASE_URL}/me/assigned_instagram_accounts",
        params={
            "fields": "id,username",
            "access_token": token,
        },
        timeout=30,
    )

    result = response.json()

    if not response.ok:
        raise RuntimeError(
            f"Gagal mengambil akun Instagram: {result}"
        )

    accounts = result.get("data", [])

    print("\n=== KONEKSI UNIFIED LOGIN BERHASIL ===")

    if not accounts:
        print("Belum ada akun Instagram yang diberikan ke aplikasi.")
        return result

    for account in accounts:
        print("Username:", account.get("username"))
        print("Instagram Account ID:", account.get("id"))

    return result
