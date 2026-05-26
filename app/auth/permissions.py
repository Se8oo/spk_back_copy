from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.papers.models import Paper, PaperEditor, PaperReviewer
from app.reviews.models import Review
from app.users.models import Group, User, User_Group


def user_has_group(db: Session, user: User, group_name: str) -> bool:
    return (
        db.query(User_Group)
        .join(Group, Group.id == User_Group.group_id)
        .filter(
            User_Group.user_id == user.id,
            Group.name == group_name,
        )
        .first()
        is not None
    )


def is_admin(db: Session, user: User) -> bool:
    return user_has_group(db, user, "admin")


def require_admin(db: Session, user: User) -> None:
    if not is_admin(db, user):
        raise HTTPException(status_code=403, detail="Forbidden")


def is_paper_editor(db: Session, user: User, paper_id: int) -> bool:
    return (
        db.query(PaperEditor)
        .filter(
            PaperEditor.user_id == user.id,
            PaperEditor.paper_id == paper_id,
        )
        .first()
        is not None
    )


def is_paper_reviewer(db: Session, user: User, paper_id: int) -> bool:
    return (
        db.query(PaperReviewer)
        .filter(
            PaperReviewer.user_id == user.id,
            PaperReviewer.paper_id == paper_id,
        )
        .first()
        is not None
    )

def visible_papers_query(db: Session, user: User):
    query = db.query(Paper)

    if is_admin(db, user):
        return query

    editor_paper_ids = (
        db.query(PaperEditor.paper_id)
        .filter(PaperEditor.user_id == user.id)
    )

    reviewer_paper_ids = (
        db.query(PaperReviewer.paper_id)
        .filter(PaperReviewer.user_id == user.id)
    )

    return query.filter(
        or_(
            Paper.submitter_id == user.id,
            Paper.id.in_(editor_paper_ids),
            Paper.id.in_(reviewer_paper_ids),
        )
    )

def visible_reviews_query(db: Session, user: User):
    query = db.query(Review).filter(Review.is_archived.is_(False))

    if is_admin(db, user):
        return query

    editor_paper_ids = (
        db.query(PaperEditor.paper_id)
        .filter(PaperEditor.user_id == user.id)
    )

    return query.filter(
        or_(
            Review.reviewer_id == user.id,
            Review.paper_id.in_(editor_paper_ids),
        )
    )


def can_view_paper(db: Session, user: User, paper: Paper) -> bool:
    if is_admin(db, user):
        return True

    if paper.submitter_id == user.id:
        return True

    if is_paper_editor(db, user, paper.id):
        return True

    if is_paper_reviewer(db, user, paper.id):
        return True

    return False


def can_edit_paper(db: Session, user: User, paper: Paper) -> bool:
    if is_admin(db, user):
        return True

    if is_paper_editor(db, user, paper.id):
        return True

    if paper.submitter_id == user.id and not paper.submitted:
        return True

    return False


def can_delete_paper(db: Session, user: User, paper: Paper) -> bool:
    if is_admin(db, user):
        return True

    if paper.submitter_id == user.id and not paper.submitted:
        return True

    return False


def require_paper_view(db: Session, user: User, paper: Paper) -> None:
    if not can_view_paper(db, user, paper):
        raise HTTPException(status_code=403, detail="Forbidden")


def require_paper_edit(db: Session, user: User, paper: Paper) -> None:
    if not can_edit_paper(db, user, paper):
        raise HTTPException(status_code=403, detail="Forbidden")


def require_paper_delete(db: Session, user: User, paper: Paper) -> None:
    if not can_delete_paper(db, user, paper):
        raise HTTPException(status_code=403, detail="Forbidden")


def visible_reviews_query(db: Session, user: User):
    query = db.query(Review).filter(Review.is_archived.is_(False))

    if is_admin(db, user):
        return query

    editor_paper_ids = (
        db.query(PaperEditor.paper_id)
        .filter(PaperEditor.user_id == user.id)
    )

    return query.filter(
        or_(
            Review.reviewer_id == user.id,
            Review.paper_id.in_(editor_paper_ids),
        )
    )


def can_view_review(db: Session, user: User, review: Review) -> bool:
    if is_admin(db, user):
        return True

    if review.reviewer_id == user.id:
        return True

    if is_paper_editor(db, user, review.paper_id):
        return True

    return False


def can_edit_review(db: Session, user: User, review: Review) -> bool:
    if is_admin(db, user):
        return True

    if review.reviewer_id == user.id:
        return True

    if is_paper_editor(db, user, review.paper_id):
        return True

    return False


def require_review_view(db: Session, user: User, review: Review) -> None:
    if not can_view_review(db, user, review):
        raise HTTPException(status_code=403, detail="Forbidden")


def require_review_edit(db: Session, user: User, review: Review) -> None:
    if not can_edit_review(db, user, review):
        raise HTTPException(status_code=403, detail="Forbidden")