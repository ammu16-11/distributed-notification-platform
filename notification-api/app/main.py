from fastapi import FastAPI

from app.database import engine, Base
from app.routes import router

from prometheus_client import make_asgi_app

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Notification API",
    version="1.0.0"
)

metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Register routes
app.include_router(router)