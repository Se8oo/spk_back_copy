from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_,and_
from app import db
from app.db import get_db
from app.users.models import User
from app.users.schemas import UserResponse
from app.papers.models import Paper,PaperMessage,PaperEditor,PaperReviewer,Author
from app.clubs.models import StudentClub
from app.papers.schemas import PaperCreate, PaperResponse, PaperUpdate,PMessageCreate,PMessageResponse,PMessageUpdate
from app.notifications.logic import send_notification

from app.auth.dependencies import get_current_user
from app.auth.permissions import (
    require_paper_delete,
    require_paper_edit,
    require_paper_view,
    visible_papers_query,
)
from app.users.models import User

router = APIRouter(prefix="/papers", tags=["Papers"])


@router.post("", response_model=PaperResponse)
def create_paper(paper: PaperCreate, db: Session = Depends(get_db)):
    db_paper = Paper(**paper.dict())

    submitter = db.query(User).filter(User.id == paper.submitter_id).first()
    if not submitter:
        raise HTTPException(status_code=404, detail="Submitter not found")

    club = db.query(StudentClub).filter(StudentClub.id == paper.club_id).first()
    if not club:
        raise HTTPException(status_code=404, detail="Club not found")
    
    db.add(db_paper)
    db.commit()
    db.refresh(db_paper)
    send_notification(paper.submitter_id, 'PAPER_SUBMITTED', title=db_paper.title)
    return db_paper


@router.get("", response_model=list[PaperResponse])
def get_papers(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return visible_papers_query(db, current_user).all()

@router.get("/search", response_model=list[PaperResponse])
def get_papers_by_keyword(
    keyword: str = Query(min_length=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    keyword = keyword.strip()

    if not keyword:
        raise HTTPException(status_code=400, detail="Keyword cannot be empty")

    return (
        visible_papers_query(db, current_user)
        .filter(Paper.keywords.ilike(f"%{keyword}%"))
        .all()
    )


@router.get("/{paper_id}", response_model=PaperResponse)
def get_paper(paper_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    require_paper_view(db, current_user, paper)

    return paper


@router.put("/{paper_id}", response_model=PaperResponse)
def update_paper(paper_id: int, updated: PaperUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()


    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    require_paper_edit(db, current_user, paper)

    for key, value in updated.dict(exclude_unset=True).items():
        setattr(paper, key, value)

    db.commit()
    db.refresh(paper)
    send_notification(paper.submitter_id, 'PAPER_STATUS', title=paper.title, status="Zaktualizowany")
    return paper


@router.delete("/{paper_id}")
def delete_paper(paper_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    paper = db.query(Paper).filter(Paper.id == paper_id).first()


    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    require_paper_delete(db, current_user, paper)

    submitter_id = paper.submitter_id
    title = paper.title

    db.delete(paper)
    db.commit()
    send_notification(submitter_id, 'PAPER_STATUS', title=title, status="Usunięty")
    return {"message": "Deleted"}
###########################Editors/Reviewers List
@router.get("/{paper_id}/ReviewersList/", response_model=list[UserResponse])
def get_reviewers_list(paper_id:int,db: Session = Depends(get_db)):
    return db.query(User).join(PaperReviewer).filter(PaperReviewer.paper_id==paper_id).all()

@router.get("/{paper_id}/EditorsList/", response_model=list[UserResponse])
def get_editors_list(paper_id:int,db: Session = Depends(get_db)):
    return db.query(User).join(PaperEditor).filter(PaperEditor.paper_id==paper_id).all()
###########################PaperMessages

@router.post("/{paper_id}/PaperMessages/", response_model=PMessageResponse)
def create_paper_message(paper_id:int, pmessage: PMessageCreate, db: Session = Depends(get_db)):
    db_pmessage = PaperMessage(**pmessage.model_dump())
    db_pmessage.paper_id=paper_id
    db.add(db_pmessage)
    db.commit()
    db.refresh(db_pmessage)
    return db_pmessage


@router.get("/{paper_id}/PaperMessages/", response_model=list[PMessageResponse])
def get_paper_messages(paper_id:int,db: Session = Depends(get_db)):
    return db.query(PaperMessage).filter(PaperMessage.paper_id==paper_id).all()


@router.get("/{paper_id}/PaperMessages/{u_id1}/{u_id2}", description="Order doesn't matter",response_model=list[PMessageResponse])
def get_paper_messages(paper_id:int,u_id1: int,u_id2: int, db: Session = Depends(get_db)):
    PMessages = db.query(PaperMessage).filter(or_(
        and_(PaperMessage.paper_id==paper_id,PaperMessage.receiver_id == u_id1,PaperMessage.sender_id == u_id2),
        and_(PaperMessage.paper_id==paper_id,PaperMessage.receiver_id == u_id2,PaperMessage.sender_id == u_id1)
        )).all()
    return PMessages


@router.put("/PaperMessages/{pmessage_id}", response_model=PMessageResponse)
def update_paper_message(pmessage_id: int, updated: PMessageUpdate, db: Session = Depends(get_db)):
    pmessage = db.query(PaperMessage).filter(PaperMessage.id == pmessage_id).first()
    if not pmessage:
        raise HTTPException(status_code=404, detail="Message not found")
    
    setattr(pmessage, "message", updated.message)
    setattr(pmessage, "is_editted", True)
    db.commit()
    db.refresh(pmessage)
    return pmessage


@router.delete("/PaperMessages/{pmessage_id}")
def delete_paper_fmessage(pmessage_id: int, db: Session = Depends(get_db)):
    pmessage = db.query(PaperMessage).filter(PaperMessage.id == pmessage_id).first()
    if not pmessage:
        raise HTTPException(status_code=404, detail="Message not found")
    setattr(pmessage, "is_deleted", True)
    #db.delete(pmessage)
    db.commit()
    return {"message": "Message Deleted"}
