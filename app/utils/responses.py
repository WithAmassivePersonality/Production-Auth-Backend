from app.models.user import User
def success_response(message: str, data= None):
    return {
        "success": True,
        "message": message,
        "data": data,
        "errors": None
    }

def error_response(message:str, errors = None):
    {
        "success": False,
        "message":str,
        "data": None,
        "errors": errors
    }