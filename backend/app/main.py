import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.graphs.graph import build_explanation_graph
from app.services.conversation_service import ConversationService

from app.api.routes.health import router as health_router
from app.api.routes.explain import router as explain_router
from app.api.routes.conversations import router as conversations_router

from app.core.config import settings
from app.core.logging_config import setup_logging
from app.core.error_handlers import (
    validation_exception_handler,
    http_exception_handler,
    unexpected_exception_handler,
)

setup_logging()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(
        "%s started in %s mode",
        settings.app_name,
        settings.app_env,
    )

    # Create data directory
    checkpoint_dir = Path(__file__).resolve().parent.parent / "data"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)

    # Initialize conversation database
    conversation_service = ConversationService()
    await conversation_service.initialize()

    app.state.conversation_service = conversation_service

    logger.info("Conversation database initialized")

    # Initialize LangGraph checkpoint database
    checkpoint_db = checkpoint_dir / "checkpoints.sqlite"

    async with AsyncSqliteSaver.from_conn_string(
        str(checkpoint_db)
    ) as checkpointer:

        app.state.explanation_graph = build_explanation_graph(
            checkpointer=checkpointer
        )

        logger.info("LangGraph checkpoint database initialized")
        logger.info("Explanation graph initialized")

        yield

    logger.info("%s shutting down", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API for explaining Python and JavaScript code using AI.",
    lifespan=lifespan,
)


# CORS configuration
allowed_origins = [
    settings.frontend_url,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(health_router)

app.include_router(
    explain_router,
    prefix="/api/v1",
    tags=["Code Explanation"],
)

app.include_router(
    conversations_router,
    prefix="/api/v1",
    tags=["Conversations"],
)


# Register standardised exception handlers
app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

app.add_exception_handler(
    StarletteHTTPException,
    http_exception_handler,
)

app.add_exception_handler(
    Exception,
    unexpected_exception_handler,
)