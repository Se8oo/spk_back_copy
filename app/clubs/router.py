from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.clubs.models import StudentClub
from app.clubs.schemas import StudentClubCreate, StudentClubResponse, StudentClubUpdate
from app.db import get_db

from app.notifications.logic import send_notification

router = APIRouter(prefix="/clubs", tags=["Clubs"])


@router.post("", response_model=StudentClubResponse)
def create_club(club: StudentClubCreate, db: Session = Depends(get_db)):
    
    existing_club = (
        db.query(StudentClub)
        .filter(StudentClub.name == club.name)
        .first()
    )

    if existing_club:
        raise HTTPException(
            status_code=400,
            detail="Club name already exists"
        )
    
    db_club = StudentClub(**club.dict())
    db.add(db_club)
    db.commit()
    db.refresh(db_club)

    if hasattr(db_club, 'creator_id') and db_club.creator_id:
        send_notification(db_club.creator_id, 'CLUB_WELCOME', club=db_club.name)
    
    return db_club


@router.get("", response_model=list[StudentClubResponse])
def get_clubs(db: Session = Depends(get_db)):
    return db.query(StudentClub).all()


@router.get("/{club_id}", response_model=StudentClubResponse)
def get_club(club_id: int, db: Session = Depends(get_db)):
    club = db.query(StudentClub).filter(StudentClub.id == club_id).first()

    if not club:
        raise HTTPException(status_code=404, detail="Club not found")

    return club


@router.put("/{club_id}", response_model=StudentClubResponse)
def update_club(club_id: int, updated: StudentClubUpdate, db: Session = Depends(get_db)):
    club = db.query(StudentClub).filter(StudentClub.id == club_id).first()

    if not club:
        raise HTTPException(status_code=404, detail="Club not found")

    for key, value in updated.dict(exclude_unset=True).items():
        setattr(club, key, value)

    db.commit()
    db.refresh(club)

    if hasattr(club, 'creator_id') and club.creator_id:
        send_notification(club.creator_id, 'SYSTEM_ALERT', message=f"Dane koła {club.name} zostały zaktualizowane.")

    return club


@router.delete("/{club_id}")
def delete_club(club_id: int, db: Session = Depends(get_db)):
    club = db.query(StudentClub).filter(StudentClub.id == club_id).first()

    if not club:
        raise HTTPException(status_code=404, detail="Club not found")

    owner_id = getattr(club, 'creator_id', None)
    club_name = club.name

    db.delete(club)
    db.commit()

    if owner_id:
        send_notification(owner_id, 'SYSTEM_ALERT', message=f"Twoje koło {club_name} zostało usunięte z systemu.")

    return {"message": "Deleted"}