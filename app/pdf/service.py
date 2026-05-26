import httpx

from app.config import settings


async def convert_html_to_pdf(html: str) -> bytes:
    files = {
        "files": ("index.html", html.encode("utf-8"), "text/html"),
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{settings.GOTENBERG_URL}/forms/chromium/convert/html",
            files=files,
        )

    response.raise_for_status()
    return response.content
