from app.models.user import User
from app.utils.responses import success_response

def get_admin_dashboard(current_user: User):
    return success_response(
        message="Welcome Admin",
        data={
            "email": current_user.email
        }
    )

def get_current_user_profile(current_user: User):
    return success_response(
        message="User profile",
        data={
            "id":current_user.id,
            "email": current_user.email,
            "role": current_user.role
        }
    )