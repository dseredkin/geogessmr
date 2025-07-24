from datetime import datetime
from typing import Dict
import logging

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from Settings import Settings
from model.Account import Account, Role

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s — %(name)s — %(levelname)s — %(message)s',
)
logger = logging.getLogger(__name__)

app = FastAPI()

settings = Settings()


@app.get("/", response_model=Dict[str, str])
async def index() -> Dict[str, str]:
    try:
        user = (Account(
            id="123",
            name="John",
            email="john@mail.com",
            role=Role.USER,
            creation_date=datetime.now(),
            hashed_password="123"
        ))
        logger.info(f"Успешное выполнение маршрута index для пользователя: {user}")
        return {"message": f"Hello world! User: {user}"}
    except Exception as e:
        logger.error(f"Ошибка в маршруте index: {str(e)}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@app.get("/health")
async def health_check() -> Dict[str, str]:
    logger.info("health_check успешно вызван")
    return {"status": "healthy"}


@app.exception_handler(HTTPException)
async def http_exception_handler(
        request: Request, exc: HTTPException
) -> JSONResponse:
    logger.warning(f"HTTPException: {exc.detail} для запроса {request.url}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


if __name__ == "__main__":
    uvicorn.run(
        app=settings.app_name,
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.app_reload,
    )
