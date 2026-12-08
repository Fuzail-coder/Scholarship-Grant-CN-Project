import os
import socket

from fastapi import APIRouter, Request

from app.responses import ok

# The database check is optional here, so this file also works
# before app/database.py exists.
try:
    from app.database import database_is_up
except Exception:
    def database_is_up() -> bool:
        return False

router = APIRouter(tags=["system"])


def own_ips() -> set:
    """Every IP address that belongs to this PC (used to decide local vs remote)."""
    ips = {"127.0.0.1", "::1"}

    configured = os.getenv("SERVER_IP")
    if configured:
        ips.add(configured)

    # The IP this PC currently uses on the network (no packet is actually sent).
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("8.8.8.8", 80))
        ips.add(probe.getsockname()[0])
    except OSError:
        pass
    finally:
        probe.close()

    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass

    return ips


@router.get("/health")
def health():
    return ok({
        "hostname": socket.gethostname(),
        "ip": os.getenv("SERVER_IP", "unknown"),
        "database": database_is_up(),
    })


@router.get("/whoami")
def whoami(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    client_port = request.client.port if request.client else None
    verdict = "local" if client_ip in own_ips() else "remote"
    return ok({
        "client_ip": client_ip,
        "client_port": client_port,
        "server_ip": os.getenv("SERVER_IP", "unknown"),
        "connection": verdict,
    })