from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app import crud, schemas

from fastapi import HTTPException
from app.redis_client import redis_client

from app.metrics import notifications_created

router = APIRouter()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.post(
    "/notifications",
    response_model=schemas.NotificationResponse
)
def create_notification(
    request: schemas.NotificationCreate,
    db: Session = Depends(get_db)
):

    user_id = "user_101"

    request_count = redis_client.get(user_id)

    if request_count and int(request_count) >= 5:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded"
        )

    pipe = redis_client.pipeline()

    pipe.incr(user_id, 1)
    pipe.expire(user_id, 60)

    pipe.execute()

    notifications_created.inc()

    return crud.create_notification(db, request.message)


@router.get(
    "/notifications/{notification_id}",
    response_model=schemas.NotificationResponse
)
def get_notification(
    notification_id: int,
    db: Session = Depends(get_db)
):
    notification = crud.get_notification(db, notification_id)

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found"
        )

    return notification

@router.post("/bulk-notifications")
def create_bulk_notifications(
    request: schemas.BulkNotificationCreate,
    db: Session = Depends(get_db)
):

    created_notifications = []

    for message in request.messages:

        notification = crud.create_notification(
            db,
            message
        )

        created_notifications.append({
            "id": notification.id,
            "message": notification.message,
            "status": notification.status
        })

    return {
        "total": len(created_notifications),
        "notifications": created_notifications
    }