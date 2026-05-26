import os

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.permissions import require_paper_edit, require_paper_view
from app.db import get_db
from app.notifications.logic import send_notification
from app.papers.models import Paper
from app.statements.models import ArchivedStatementFile, StatementFile
from app.statements.schemas import ArchivedStatementFileResponse, StatementFileResponse
from app.users.models import User

router = APIRouter(prefix="/papers", tags=["Statements"])


@router.post("/{paper_id}/statement", response_model=StatementFileResponse)
async def upload_statement(
    paper_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    require_paper_edit(db, current_user, paper)

    existing = (
        db.query(StatementFile).filter(StatementFile.paper_id == paper_id).first()
    )
    if existing:
        archive_entry = ArchivedStatementFile(file=existing.file, paper_id=paper_id)
        db.delete(existing)
        db.add(archive_entry)
        db.flush()

    os.makedirs("storage/statements", exist_ok=True)
    file_path = f"storage/statements/{paper_id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    new_file = StatementFile(file=file_path, paper_id=paper_id)
    db.add(new_file)
    setattr(paper, "statement_provided", True)
    db.commit()
    db.refresh(new_file)

    send_notification(
        int(paper.submitter_id),
        "PAPER_STATUS",
        title=paper.title,
        status="Oświadczenie przesłane",
    )

    return new_file


@router.get("/{paper_id}/statement", response_model=StatementFileResponse)
def get_statement(
    paper_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    require_paper_view(db, current_user, paper)

    statement = (
        db.query(StatementFile).filter(StatementFile.paper_id == paper_id).first()
    )
    if not statement:
        raise HTTPException(status_code=404, detail="Statement not found")

    return statement


@router.delete("/{paper_id}/statement")
def archive_statement(
    paper_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    require_paper_edit(db, current_user, paper)

    statement = (
        db.query(StatementFile).filter(StatementFile.paper_id == paper_id).first()
    )
    if not statement:
        raise HTTPException(status_code=404, detail="Statement not found")

    archive_entry = ArchivedStatementFile(file=statement.file, paper_id=paper_id)
    db.delete(statement)
    db.add(archive_entry)
    setattr(paper, "statement_provided", False)
    db.commit()

    send_notification(
        int(paper.submitter_id),
        "PAPER_STATUS",
        title=paper.title,
        status="Oświadczenie usunięte",
    )

    return {"message": "Statement archived successfully", "file_id": archive_entry.id}


@router.get(
    "/{paper_id}/statement/archive", response_model=list[ArchivedStatementFileResponse]
)
def get_statement_archive(
    paper_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    require_paper_view(db, current_user, paper)

    archived = (
        db.query(ArchivedStatementFile)
        .filter(ArchivedStatementFile.paper_id == paper_id)
        .order_by(ArchivedStatementFile.archived_at.desc())
        .all()
    )
    return archived
