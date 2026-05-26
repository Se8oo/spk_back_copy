from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db import get_db
from app.notifications import models, schemas
from app.notifications.logic import send_notification, TEMPLATES

router = APIRouter(prefix="/notifications", tags=["Notifications"])

@router.post("/direct", status_code=201)
def create_direct_notification(payload: schemas.NotificationDirectCreate, db: Session = Depends(get_db)):
    """
    Najprostsze powiadomienie: Podajesz komu i co chcesz napisać.
    """
    new_notif = models.Notification(
        user_id=payload.user_id,
        text=payload.text
    )
    db.add(new_notif)
    db.commit()
    db.refresh(new_notif)
    return {"status": "Wysłano", "odbiorca": payload.user_id, "treść": payload.text}

@router.put("/{notification_id}/read", status_code=200)
def mark_notification_as_read(notification_id: int, db: Session = Depends(get_db)):
    """Przełącza status powiadomienia na przeczytane (is_read = True)."""
    
    notification = db.query(models.Notification).filter(models.Notification.id == notification_id).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Nie znaleziono powiadomienia o tym ID")
    
    notification.is_read = True
    
    db.commit()
    db.refresh(notification)
    
    return {"status": "Powiadomienie oznaczone jako przeczytane", "id": notification_id}

@router.get("/user/{user_id}", response_model=List[schemas.NotificationResponse])
def get_user_notifications(user_id: int, db: Session = Depends(get_db)):
    """Pobiera historię powiadomień użytkownika wraz ze statusem is_read."""
    notifications = db.query(models.Notification).filter(
        models.Notification.user_id == user_id
    ).order_by(models.Notification.created_at.desc()).all()
    
    return notifications

@router.delete("/{notification_id}")
def delete_notification(notification_id: int, db: Session = Depends(get_db)):
    """Usuwa konkretne powiadomienie."""
    target = db.query(models.Notification).filter(models.Notification.id == notification_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Nie znaleziono powiadomienia")
    db.delete(target)
    db.commit()
    return {"status": "Powiadomienie usunięte"}

@router.get("/announcements/all", response_model=List[schemas.AnnouncementResponse])
def get_all_announcements(db: Session = Depends(get_db)):
    """Pobiera wszystkie ogłoszenia systemowe."""
    return db.query(models.Announcement).all()

@router.post("/announcements/", response_model=schemas.AnnouncementResponse)
def create_announcement(text: str, show_until: str, db: Session = Depends(get_db)):
    """Tworzy nowe ogłoszenie widoczne dla wszystkich."""
    from datetime import datetime
    new_ann = models.Announcement(
        text=text,
        show_date=datetime.fromisoformat(show_until)
    )
    db.add(new_ann)
    db.commit()
    db.refresh(new_ann)
    return new_ann

# @router.post("/test-trigger-v2")
# def test_notification_with_response(user_id: int, template_code: str):
#     """
#     Testuje szablon i OD RAZU zwraca sformatowany tekst w odpowiedzi.
#     """
#     test_data = {
#         'title': "Systemy Rozproszone",
#         'status': "Zatwierdzony",
#         'type': "Finansowe",
#         'message': "Uwaga! System zostanie wyłączony za 5 minut."
#     }

#     template = TEMPLATES.get(template_code, "BŁĄD: Nie znaleziono takiego kodu!")
#     try:
#         rendered_text = template.format(**test_data)
#     except Exception as e:
#         rendered_text = f"Błąd formatowania: {str(e)}"

#     send_notification(user_id=user_id, template_code=template_code, **test_data)


#     return {
#         "status": "Sukces",
#         "user_id": user_id,
#         "template_used": template_code,
#         "final_message_in_db": rendered_text
#     }