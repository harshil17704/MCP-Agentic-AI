from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.database.base import init_db

from backend.app.api.v1.auth_router import router as auth_router
from backend.app.api.v1.conversation_router import router as conversation_router
from backend.app.api.v1.messages_router import router as message_router
from backend.app.api.v1.user_router import router as user_router
from backend.app.api.v1.streaming_router import router as streaming_router
from backend.app.api.v1.file_router import router as file_router
from backend.app.api.v1.retrieval_router import router as retrieval_router
from backend.app.api.v1.agent_router import router as agent_router

from backend.app.core.middleware.auth_middleware import AuthMiddleware
from backend.app.core.middleware.logger_middleware import LoggingMiddleware
from backend.app.core.middleware.error_handler import app_exception_handler
from backend.app.core.exceptions import AppException
from backend.app.core.config import settings
from backend.app.core.runtime import AppResources


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    app.state.resources = AppResources.load()
    yield


app = FastAPI(title = settings.APP_NAME, debug = settings.DEBUG, lifespan=lifespan)

# Add Exception Handler
app.add_exception_handler(AppException, app_exception_handler)

# Add Middleware
app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5500",
            "http://127.0.0.1:5500"
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.add_middleware(AuthMiddleware)
app.add_middleware(LoggingMiddleware)

# Include Routers
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(conversation_router)
app.include_router(message_router)
app.include_router(streaming_router)
app.include_router(file_router)
app.include_router(retrieval_router)
app.include_router(agent_router)

# Root Endpoint
@app.get("/", tags=["Root"])
def root():
    return {
        "status": 200,
        "message": "AI ChatBot API is running",
        "docs": "/docs",
        "redoc": "/redoc"
    }
