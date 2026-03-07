from fastapi import FastAPI
from app.core.config import get_settings
from app.core.lifespan import lifespan
from app.common.exception_handlers import register_exception_handlers
from app.core.routes import router as core_router
from app.components.auth.auth_router import router as auth_router
from app.components.user.user_router import router as user_router
from app.components.session.session_router import router as session_router
from app.components.chat.chat_router import router as chat_router
from app.components.document.document_router import router as document_router

API_V1_PREFIX = "/api/v1"


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
        lifespan=lifespan,
        description=settings.APP_DESCRIPTION,
    )

    register_exception_handlers(app)

    app.include_router(core_router)
    app.include_router(auth_router, prefix=API_V1_PREFIX)
    app.include_router(user_router, prefix=API_V1_PREFIX)
    app.include_router(session_router, prefix=API_V1_PREFIX)
    app.include_router(chat_router, prefix=API_V1_PREFIX)
    app.include_router(document_router, prefix=API_V1_PREFIX)

    return app
