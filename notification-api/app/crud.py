from sqlalchemy.orm import Session
from app.models import Notification
from app.kafka_producer import publish_notification

def create_notification(db: Session, message: str):
    notification = Notification(
        message=message,
        status="PENDING"
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    publish_notification(notification.id)

    return notification


def get_notification(db: Session, notification_id: int):
    return (
        db.query(Notification)
        .filter(Notification.id == notification_id)
        .first()
    )