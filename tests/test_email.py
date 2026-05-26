from unittest.mock import AsyncMock, patch

import pytest
from fastapi_mail import MessageType


def _patch_fm():
    return patch("app.email.service.fm")


@pytest.mark.anyio
async def test_send_email_calls_send_message_once():
    from app.email.service import send_email

    with _patch_fm() as mock_fm:
        mock_fm.send_message = AsyncMock()
        await send_email(["user@example.com"], "Subject", "<p>Body</p>")

    mock_fm.send_message.assert_called_once()


@pytest.mark.anyio
async def test_send_email_single_recipient():
    from app.email.service import send_email

    with _patch_fm() as mock_fm:
        mock_fm.send_message = AsyncMock()
        await send_email(["solo@example.com"], "Hi", "<p>Hi</p>")

        message = mock_fm.send_message.call_args[0][0]

    assert len(message.recipients) == 1


@pytest.mark.anyio
async def test_send_email_multiple_recipients():
    from app.email.service import send_email

    emails = ["alice@example.com", "bob@example.com", "carol@example.com"]

    with _patch_fm() as mock_fm:
        mock_fm.send_message = AsyncMock()
        await send_email(emails, "Broadcast", "<p>Hello everyone</p>")

        message = mock_fm.send_message.call_args[0][0]

    assert len(message.recipients) == 3


@pytest.mark.anyio
async def test_send_email_recipient_addresses_match():
    from app.email.service import send_email

    emails = ["first@example.com", "second@example.com"]

    with _patch_fm() as mock_fm:
        mock_fm.send_message = AsyncMock()
        await send_email(emails, "Test", "<p>Content</p>")

        message = mock_fm.send_message.call_args[0][0]

    recipient_emails = [str(r.email) for r in message.recipients]
    for addr in emails:
        assert addr in recipient_emails


@pytest.mark.anyio
async def test_send_email_subject_is_set():
    from app.email.service import send_email

    subject = "Unique subject string 42"

    with _patch_fm() as mock_fm:
        mock_fm.send_message = AsyncMock()
        await send_email(["x@example.com"], subject, "<p>body</p>")

        message = mock_fm.send_message.call_args[0][0]

    assert message.subject == subject


@pytest.mark.anyio
async def test_send_email_body_is_set():
    from app.email.service import send_email

    body = "<h1>Custom HTML body</h1><p>paragraph</p>"

    with _patch_fm() as mock_fm:
        mock_fm.send_message = AsyncMock()
        await send_email(["x@example.com"], "Subject", body)

        message = mock_fm.send_message.call_args[0][0]

    assert message.body == body


@pytest.mark.anyio
async def test_send_email_uses_html_subtype():
    from app.email.service import send_email

    with _patch_fm() as mock_fm:
        mock_fm.send_message = AsyncMock()
        await send_email(["x@example.com"], "Subject", "<b>bold</b>")

        message = mock_fm.send_message.call_args[0][0]

    assert message.subtype == MessageType.html


@pytest.mark.anyio
async def test_send_email_empty_body():
    from app.email.service import send_email

    with _patch_fm() as mock_fm:
        mock_fm.send_message = AsyncMock()
        await send_email(["x@example.com"], "Subject", "")

    mock_fm.send_message.assert_called_once()


@pytest.mark.anyio
async def test_send_email_propagates_smtp_error():
    from app.email.service import send_email

    with _patch_fm() as mock_fm:
        mock_fm.send_message = AsyncMock(
            side_effect=ConnectionError("SMTP unavailable")
        )

        with pytest.raises(ConnectionError, match="SMTP unavailable"):
            await send_email(["x@example.com"], "Subject", "<p>body</p>")


@pytest.mark.anyio
async def test_send_email_called_with_message_schema():
    from fastapi_mail import MessageSchema

    from app.email.service import send_email

    with _patch_fm() as mock_fm:
        mock_fm.send_message = AsyncMock()
        await send_email(["x@example.com"], "Schema check", "<p>data</p>")

        message = mock_fm.send_message.call_args[0][0]

    assert isinstance(message, MessageSchema)
