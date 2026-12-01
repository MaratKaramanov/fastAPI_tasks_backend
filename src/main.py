import logging

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from src.api.router import api_router
from src.core.config import get_settings
from src.core.logging import configure_logging

configure_logging()


settings = get_settings()
app = FastAPI()
logger = logging.getLogger("app.middleware")


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)


app.state.request_count = 0


@app.middleware("http")
async def log_request(request: Request, call_next) -> Response:
    app.state.request_count += 1
    current_num = app.state.request_count

    try:
        response: Response = await call_next(request)
    except Exception:
        logger.exception(
            "[#%d] Request failed %s %s", current_num, request.method, request.url.path
        )
        raise
    response.headers["X-Request-Number"] = str(current_num)

    logger.info(
        "[#%d] %s %s -> %s",
        current_num,
        request.method,
        request.url.path,
        response.status_code,
    )
    return response


app.include_router(api_router)
