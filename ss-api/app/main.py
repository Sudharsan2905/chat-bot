from app.core.factory import create_app
from app.core.config import get_settings
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s : %(asctime)s - %(name)s : %(message)s",
)

app = create_app()

if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run("app.main:app", port=settings.PORT, reload=settings.DEBUG)
