from app.db import SessionLocal
from app.notifications.models import Notification

TEMPLATES = {
    'PAPER_SUBMITTED': "Twój artykuł '{title}' został pomyślnie przesłany.",
    'PAPER_STATUS': "Status Twojego artykułu '{title}' zmienił się na: {status}.",
    'REVIEW_ASSIGNED': "Zostałeś przypisany do nowej recenzji: {title}.",
    'STATEMENT_SIGNED': "Twoje oświadczenie ({type}) zostało wygenerowane i zapisane.",
    'USER_WELCOME': "Witaj w systemie! Twoje konto zostało utworzone.",
    'SYSTEM_ALERT': "{message}"
}

def send_notification(user_id: int, template_code: str, **kwargs):
    db = SessionLocal()
    try:
        template = TEMPLATES.get(template_code, "Nowe powiadomienie")
        final_content = template.format(**kwargs)

        new_notif = Notification(
            user_id=user_id,
            text=final_content
        )
        db.add(new_notif)
        db.commit()
    except Exception as e:
        print(f"Error sending notification: {e}")
        db.rollback()
    finally:
        db.close()