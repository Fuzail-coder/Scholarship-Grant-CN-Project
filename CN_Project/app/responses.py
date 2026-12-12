def ok(data=None):
    return {"success": True, "data": data, "error": None}


def fail(code: int, message: str):
    return {"success": False, "data": None, "error": {"code": code, "message": message}}
