from pathlib import Path
from dotenv import load_dotenv

# Always read .env from the folder next to "app", wherever uvicorn is started.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.responses import fail
from app.routers import system, applications

app = FastAPI(title="Scholarship API")

# Routes: /api/v1/health, /api/v1/whoami (system.py) and /api/v1/applications (applications.py)
app.include_router(system.router, prefix="/api/v1")
app.include_router(applications.router, prefix="/api/v1")


# ---------- Error handlers: every error uses the same JSON format ----------
@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    # FastAPI answers 422 by default. The project wants 400.
    msg = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
    return JSONResponse(status_code=400, content=fail(400, msg))


@app.exception_handler(StarletteHTTPException)
async def http_handler(request: Request, exc: StarletteHTTPException):
    # Covers 404 (wrong URL) and any HTTPException raised in the routes
    return JSONResponse(status_code=exc.status_code, content=fail(exc.status_code, str(exc.detail)))


@app.exception_handler(Exception)
async def generic_handler(request: Request, exc: Exception):
    # Covers unexpected crashes
    return JSONResponse(status_code=500, content=fail(500, "Internal server error"))