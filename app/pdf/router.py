from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.pdf.schemas import HTMLToPDFRequest
from app.pdf.service import convert_html_to_pdf
from app.notifications.logic import send_notification
from app.db import get_db

router = APIRouter(prefix="/pdf", tags=["PDF"])


@router.post(
    "/from-html",
)
async def generate_pdf_from_html(payload: HTMLToPDFRequest, db: Session = Depends(get_db)):
    html = payload.html

    if not html.strip():
        raise HTTPException(status_code=400, detail="Field 'html' is required")

    pdf_bytes = await convert_html_to_pdf(html)

    if hasattr(payload, 'user_id') and payload.user_id:
        send_notification(payload.user_id, 'STATEMENT_SIGNED', type='PDF')

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="document.pdf"'},
    )