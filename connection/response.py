def response(status: bool, message: str, data=None):
    return {
        "status": status,
        "message": message,
        "data": data
    }