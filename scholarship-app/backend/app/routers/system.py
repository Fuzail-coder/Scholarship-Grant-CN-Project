import os
import socket
from fastapi import APIRouter
from app.responses import ok

router = APIRouter(tags=["system"])

@router.get("/health")
def health():
    return ok({
        "hostname": socket.gethostname(),
        "ip": os.getenv("SERVER_IP", "unknown"),
        "database": False,  # real check comes in task 3.2
    })