from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

FAKE_PDF_BYTES = b"%PDF-1.4 fake pdf content"
SIMPLE_HTML = "<h1>Hello World</h1>"


def _make_mock_http_response(status_code: int = 200, content: bytes = FAKE_PDF_BYTES):
    mock_response = MagicMock(spec=httpx.Response)
    mock_response.content = content
    mock_response.status_code = status_code

    if status_code >= 400:
        mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            message=f"Error {status_code}",
            request=MagicMock(),
            response=MagicMock(status_code=status_code),
        )
    else:
        mock_response.raise_for_status.return_value = None

    return mock_response


def _patch_async_client(mock_response):
    mock_client = AsyncMock()
    mock_client.post = AsyncMock(return_value=mock_response)

    patcher = patch("app.pdf.service.httpx.AsyncClient")
    mock_class = patcher.start()
    mock_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
    mock_class.return_value.__aexit__ = AsyncMock(return_value=False)

    return patcher, mock_client


@pytest.mark.anyio
async def test_convert_html_to_pdf_returns_bytes():
    from app.pdf.service import convert_html_to_pdf

    mock_response = _make_mock_http_response(200, FAKE_PDF_BYTES)
    patcher, _ = _patch_async_client(mock_response)

    try:
        result = await convert_html_to_pdf(SIMPLE_HTML)
    finally:
        patcher.stop()

    assert result == FAKE_PDF_BYTES
    assert isinstance(result, bytes)


@pytest.mark.anyio
async def test_convert_html_to_pdf_posts_to_gotenberg():
    from app.config import settings
    from app.pdf.service import convert_html_to_pdf

    mock_response = _make_mock_http_response(200, FAKE_PDF_BYTES)
    patcher, mock_client = _patch_async_client(mock_response)

    try:
        await convert_html_to_pdf(SIMPLE_HTML)
    finally:
        patcher.stop()

    mock_client.post.assert_called_once()
    call_url = mock_client.post.call_args[0][0]
    assert call_url == f"{settings.GOTENBERG_URL}/forms/chromium/convert/html"


@pytest.mark.anyio
async def test_convert_html_to_pdf_sends_html_as_file():
    from app.pdf.service import convert_html_to_pdf

    html = "<p>Custom content</p>"
    mock_response = _make_mock_http_response(200, b"pdf-data")
    patcher, mock_client = _patch_async_client(mock_response)

    try:
        await convert_html_to_pdf(html)
    finally:
        patcher.stop()

    call_kwargs = mock_client.post.call_args[1]
    files = call_kwargs["files"]

    filename, content, mime = files["files"]
    assert filename == "index.html"
    assert content == html.encode("utf-8")
    assert mime == "text/html"


@pytest.mark.anyio
async def test_convert_html_to_pdf_raises_on_http_error():
    from app.pdf.service import convert_html_to_pdf

    mock_response = _make_mock_http_response(500)
    patcher, _ = _patch_async_client(mock_response)

    try:
        with pytest.raises(httpx.HTTPStatusError):
            await convert_html_to_pdf(SIMPLE_HTML)
    finally:
        patcher.stop()


@pytest.mark.anyio
async def test_convert_html_to_pdf_uses_120s_timeout():
    from app.pdf.service import convert_html_to_pdf

    mock_response = _make_mock_http_response(200, FAKE_PDF_BYTES)

    with patch("app.pdf.service.httpx.AsyncClient") as mock_class:
        mock_client = AsyncMock()
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_class.return_value.__aenter__ = AsyncMock(return_value=mock_client)
        mock_class.return_value.__aexit__ = AsyncMock(return_value=False)

        await convert_html_to_pdf(SIMPLE_HTML)

        mock_class.assert_called_once_with(timeout=120.0)


def test_pdf_endpoint_rejects_empty_string(client):
    response = client.post("/pdf/from-html", json={"html": ""})
    assert response.status_code == 400
    assert response.json()["detail"] == "Field 'html' is required"


def test_pdf_endpoint_rejects_whitespace_only_html(client):
    response = client.post("/pdf/from-html", json={"html": "   \n\t  "})
    assert response.status_code == 400
    assert response.json()["detail"] == "Field 'html' is required"


def test_pdf_endpoint_missing_html_field_returns_422(client):
    response = client.post("/pdf/from-html", json={})
    assert response.status_code == 422


def test_pdf_endpoint_returns_200_on_valid_html(client):
    with patch(
        "app.pdf.router.convert_html_to_pdf",
        new=AsyncMock(return_value=FAKE_PDF_BYTES),
    ):
        response = client.post("/pdf/from-html", json={"html": SIMPLE_HTML})

    assert response.status_code == 200


def test_pdf_endpoint_content_type_is_pdf(client):
    with patch(
        "app.pdf.router.convert_html_to_pdf",
        new=AsyncMock(return_value=FAKE_PDF_BYTES),
    ):
        response = client.post("/pdf/from-html", json={"html": SIMPLE_HTML})

    assert response.headers["content-type"] == "application/pdf"


def test_pdf_endpoint_content_disposition_attachment(client):
    with patch(
        "app.pdf.router.convert_html_to_pdf",
        new=AsyncMock(return_value=FAKE_PDF_BYTES),
    ):
        response = client.post("/pdf/from-html", json={"html": SIMPLE_HTML})

    cd = response.headers.get("content-disposition", "")
    assert "attachment" in cd
    assert "document.pdf" in cd


def test_pdf_endpoint_body_equals_service_output(client):
    expected = b"%PDF-1.4 specific-content-xyz"

    with patch(
        "app.pdf.router.convert_html_to_pdf",
        new=AsyncMock(return_value=expected),
    ):
        response = client.post("/pdf/from-html", json={"html": SIMPLE_HTML})

    assert response.content == expected


def test_pdf_endpoint_passes_html_to_service(client):
    html_sent = "<article><p>Specific content to trace</p></article>"
    mock_service = AsyncMock(return_value=FAKE_PDF_BYTES)

    with patch("app.pdf.router.convert_html_to_pdf", new=mock_service):
        client.post("/pdf/from-html", json={"html": html_sent})

    mock_service.assert_called_once_with(html_sent)
