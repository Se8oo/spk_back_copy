from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy import or_,and_
from app.db import get_db
from app.users import models, schemas
from app.notifications.logic import send_notification
from app.auth.dependencies import get_current_user
from app.auth.permissions import require_admin

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=schemas.UserResponse)
def create_user(user_req: schemas.UserCreate, session: Session = Depends(get_db)):
    existing_user = (
        session.query(models.User)
        .filter(
            (models.User.email == user_req.email)
            | (models.User.cas_id == user_req.cas_id)
        )
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=400, detail="Email lub CAS ID są już zajęte"
        )

    new_user = models.User(
        email=user_req.email,
        name=user_req.name,
        surname=user_req.surname,
        is_active=user_req.is_active if user_req.is_active is not None else True,
        cas_id=user_req.cas_id
    )   

    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    
    send_notification(new_user.id, 'USER_WELCOME')
    
    return new_user


@router.get("/", response_model=list[schemas.UserResponse])
def get_users(session: Session = Depends(get_db)):
    return session.query(models.User).all()

@router.get("/current", response_model=schemas.UserResponse)
def get_current(current_user: models.User = Depends(get_current_user)):
    return current_user

@router.get("/{u_id}", response_model=schemas.UserResponse)
def get_user(u_id: int, session: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    target = session.query(models.User).filter(models.User.id == u_id).first()

    if current_user.id != u_id:
        require_admin(session, current_user)

    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    return target



@router.patch("/{u_id}", response_model=schemas.UserResponse)
def update_user(
    u_id: int, user_update: schemas.UserUpdate, session: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)
):
    target = session.query(models.User).filter(models.User.id == u_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    if current_user.id != u_id:
        require_admin(session, current_user)

    update_data = user_update.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(target, key, value)

    try:
        session.commit()
        session.refresh(target)
        
        send_notification(target.id, 'SYSTEM_ALERT', message="Twoje dane profilowe zostały zaktualizowane.")
        
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=400, detail="Wartość narusza unikalność (email/username/cas_id)"
        )

    return target


@router.delete("/{u_id}")
def delete_user(u_id: int, session: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    target = session.query(models.User).filter(models.User.id == u_id).first()
    require_admin(session, current_user)
    if not target:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(target)
    session.commit()
    return {"status": "Usunięto"}

###########################AdminList
@router.get("/AdminList/", response_model=list[schemas.UserResponse])
def get_admin_list(db: Session = Depends(get_db)):
    return db.query(models.User).join(models.User_Group).join(models.Group).filter(models.Group.name=="Admin").all()
###########################AdminMessages

@router.post("/AdminMessages/", response_model=schemas.AMessageResponse)
def create_admin_message(amessage: schemas.AMessageCreate, db: Session = Depends(get_db)):
    db_amessage = models.AdminMessage(**amessage.model_dump())
    db.add(db_amessage)
    db.commit()
    db.refresh(db_amessage)
    return db_amessage


@router.get("/AdminMessages/", response_model=list[schemas.AMessageResponse])
def get_admin_messages(db: Session = Depends(get_db)):
    return db.query(models.AdminMessage).all()


@router.get("/AdminMessages/{u_id1}/{u_id2}", description="Order doesn't matter",response_model=list[schemas.AMessageResponse])
def get_admin_messages(u_id1: int,u_id2: int, db: Session = Depends(get_db)):
    AMessages = db.query(models.AdminMessage).filter(or_(and_(models.AdminMessage.receiver_id == u_id1,models.AdminMessage.sender_id == u_id2),and_(models.AdminMessage.receiver_id == u_id2,models.AdminMessage.sender_id == u_id1))).all()
    return AMessages


@router.put("/AdminMessages/{amessage_id}", response_model=schemas.AMessageResponse)
def update_admin_message(amessage_id: int, updated: schemas.AMessageUpdate, db: Session = Depends(get_db)):
    amessage = db.query(models.AdminMessage).filter(models.AdminMessage.id == amessage_id).first()
    if not amessage:
        raise HTTPException(status_code=404, detail="Message not found")
    
    setattr(amessage, "message", updated.message)
    setattr(amessage, "is_editted", True)
    db.commit()
    db.refresh(amessage)
    return amessage


@router.delete("/AdminMessages/{amessage_id}")
def delete_admin_message(amessage_id: int, db: Session = Depends(get_db)):
    amessage = db.query(models.AdminMessage).filter(models.AdminMessage.id == amessage_id).first()
    if not amessage:
        raise HTTPException(status_code=404, detail="Message not found")
    setattr(amessage, "is_deleted", True)
    #db.delete(amessage)
    db.commit()
    return {"message": "Message Deleted"}
