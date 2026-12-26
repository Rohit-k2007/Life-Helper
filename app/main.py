from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import chat, colleges, ingest
from app.config import settings


app = FastAPI(
    title="Multi-Mode College & Business AI Chatbot API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(ingest.router)
app.include_router(colleges.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
