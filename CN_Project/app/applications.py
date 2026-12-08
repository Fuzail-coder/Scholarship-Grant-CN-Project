from fastapi import APIRouter
from app.responses import ok

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("")
def list_applications():
    return ok([])