from pydantic import BaseModel

class NotificationCreate(BaseModel):
    message: str


class NotificationResponse(BaseModel):
    id: int
    message: str
    status: str

    class Config:
        from_attributes = True

class BulkNotificationCreate(BaseModel):
    messages: list[str]
    