from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
import os

from app.db import get_db
from app.reviews.models import Review, ReviewFile, ArchivedReviewFile
from app.reviews.schemas import ReviewCreate, ReviewResponse, ReviewUpdate, ReviewFileResponse, ArchivedReviewFileResponse
from app.notifications.logic import send_notification

from app.auth.dependencies import get_current_user
from app.auth.permissions import (
    is_admin,
    is_paper_editor,
    is_paper_reviewer,
    require_review_edit,
    require_review_view,
    visible_reviews_query,
)
from app.users.models import User
from app.papers.models import Paper

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.post("", response_model=ReviewResponse)
def create_review(
    review: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    paper = db.query(Paper).filter(Paper.id == review.paper_id).first()

    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")

    allowed = (
        is_admin(db, current_user)
        or is_paper_editor(db, current_user, paper.id)
        or is_paper_reviewer(db, current_user, paper.id)
    )

    if not allowed:
        raise HTTPException(status_code=403, detail="Forbidden")

    data = review.model_dump()
    data["reviewer_id"] = current_user.id

    db_review = Review(**data)
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    
    send_notification(db_review.reviewer_id, 'REVIEW_ASSIGNED', title=f"Recenzja ID: {db_review.id}")
    
    return db_review


@router.get("", response_model=list[ReviewResponse])
def get_reviews(db: Session = Depends(get_db)):
    return db.query(Review).filter(Review.is_archived == False).all()


@router.get("/{review_id}", response_model=ReviewResponse)
def get_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    return review


@router.put("/{review_id}", response_model=ReviewResponse)
def update_review(review_id: int, updated: ReviewUpdate, db: Session = Depends(get_db)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    for key, value in updated.dict(exclude_unset=True).items():
        setattr(review, key, value)

    db.commit()
    db.refresh(review)
    
    send_notification(review.reviewer_id, 'PAPER_STATUS', title=f"Recenzja ID: {review.id}", status="Zaktualizowana")
    
    return review


@router.delete("/{review_id}")
def archive_review(review_id: int, db: Session = Depends(get_db)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    setattr(review, "is_archived", True)
    
    db.commit()
    return {"message": "Review archived"}

@router.get("/archive/list", response_model=list[ReviewResponse])
def get_review_archives(db: Session = Depends(get_db)):
    return db.query(Review).filter(Review.is_archived == True).all()


@router.post("/{review_id}/files")
async def upload_review_file(
    review_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)
):
    review = db.query(Review).filter(Review.id == review_id).first()

    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    os.makedirs("storage/reviews", exist_ok=True)
    file_path = f"storage/reviews/{review_id}_{file.filename}"
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    new_file = ReviewFile(file=file_path, review_id=review_id)

    db.add(new_file)
    db.commit()
    
    send_notification(review.reviewer_id, 'SYSTEM_ALERT', message=f"Dodano plik do recenzji ID: {review_id}")

    return {"message": "Review uploaded successfully", "file_id": new_file.id}


@router.get("/{review_id}/files", response_model=list[ReviewFileResponse])
def get_review_files(review_id: int, db: Session = Depends(get_db)):
    review = db.query(Review).filter(Review.id == review_id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    reviewfiles = (
        db.query(ReviewFile)
        .filter(ReviewFile.review_id == review_id)
        .all()
    )
    if not reviewfiles:
        raise HTTPException(status_code=404, detail="Review files not found")
    return reviewfiles

@router.get("/files/{file_id}", response_model=ReviewFileResponse)
def get_review_file(file_id: int, db: Session = Depends(get_db)):
    reviewfile = db.query(ReviewFile).filter(ReviewFile.id == file_id).first()
    if not reviewfile:
        raise HTTPException(status_code=404, detail="Review file not found")
    return reviewfile


@router.delete("/files/{file_id}")
def archive_review_file(file_id: int, db: Session = Depends(get_db)):
    file_record = (
        db.query(ReviewFile)
        .filter(ReviewFile.id == file_id)
        .first()
    )

    if not file_record:
        raise HTTPException(status_code=404, detail="Review file not found")

    review_id = file_record.review_id
    file_path = str(file_record.file)
    archive_file = ArchivedReviewFile(file=file_path, review_id=review_id)
    db.delete(file_record)
    db.add(archive_file)
    db.commit()

    return {"message": "Review file archived successfully", "file_id": archive_file.id}


@router.get("/{review_id}/archives", response_model=list[ArchivedReviewFileResponse])
def get_review_file_archives(review_id: int, db: Session = Depends(get_db)):
    archivedreviewfiles = (
        db.query(ArchivedReviewFile)
        .filter(ArchivedReviewFile.review_id == review_id)
        .all()
    )
    return archivedreviewfiles