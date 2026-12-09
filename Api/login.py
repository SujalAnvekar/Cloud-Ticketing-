
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from connection.database import get_db
from connection.security import verify_password,hash_password,create_access_token
from models.table import Login
from Schemas.login import LoginSchema, LoginResponse
from Schemas.users import Create_users
from connection.response import response

router = APIRouter()

# User / Operator Login
@router.post("/login")
def login_user(data: LoginSchema, db: Session = Depends(get_db)):

    user = db.query(Login).filter(
        Login.username == data.username,
        Login.is_active == True
    ).first()

    if not user or not verify_password(data.password,user.password):
        return response(
            status=False,
            message="Invalid username or password",
            data=None
        )

    if user.type not in [None,"user", "operator"]:
        return response(
            status=False,
            message="admin cannot access through this",
            data=None
        )

    access_token=create_access_token(
        user_id=user.id,
        role=user.type
    )

    return response(
        status=True,
        message="Login successful",
        data={
            "access_token":access_token,
            "token_type":"bearer",
            "user":LoginResponse.model_validate(user).model_dump(mode="json")
        }
    )


# Admin Login
@router.post("/admin/login")
def admin_login(data: LoginSchema, db: Session = Depends(get_db)):

    admin = db.query(Login).filter(
        Login.username == data.username,
        Login.is_active == True
    ).first()

    if not admin or not verify_password(data.password,admin.password):
        return response(
            status=False,
            message="Invalid username or password",
            data=None
        )

    if admin.type != "admin":
        return response(
            status=False,
            message="Access denied",
            data=None
        )


    access_token=create_access_token(
        user_id=admin.id,
        role=admin.type
    )

    return response (
    status= True,
    message= "Admin login successful",
    data= {
        "access_token":access_token,
        "token_type":"bearer",
        "user":LoginResponse.model_validate(admin).model_dump(mode="json")
        }
    )



# Welcome
@router.get("/welcome")
def welcome_user():
    return {"message": "Welcome user!"}
