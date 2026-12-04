from fastapi import APIRouter, HTTPException
from app.responses import ok
from app.schemas import ApplicationCreate, ApplicationUpdate

router = APIRouter(prefix="/applications", tags=["applications"])

DB: list[dict] = []
next_id = 1

def find(app_id: int) -> dict:
    for item in DB:
        if item["id"] == app_id:
            return item
    raise HTTPException(status_code=404, detail="Application not found")

@router.get("")
def list_applications():
    return ok(DB)

@router.get("/{app_id}")
def get_application(app_id: int):
    return ok(find(app_id))

@router.post("", status_code=201)
def create_application(payload: ApplicationCreate):
    global next_id
    item = {"id": next_id, **payload.model_dump(), "status": "pending"}
    next_id += 1
    DB.append(item)
    return ok(item)

@router.patch("/{app_id}")
def update_application(app_id: int, payload: ApplicationUpdate):
    item = find(app_id)
    item.update(payload.model_dump(exclude_none=True))
    return ok(item)

@router.delete("/{app_id}")
def delete_application(app_id: int):
    item = find(app_id)
    DB.remove(item)
    return ok({"deleted": app_id})