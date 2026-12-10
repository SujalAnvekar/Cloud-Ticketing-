from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from connection.database import get_db
from connection.security import create_access_token, verify_password
from connection.response import response
from models.table import Login, Role
from Schemas.login import LoginSchema, LoginResponse


router = APIRouter()


@router.post("/login")
def login_user(data: LoginSchema, db: Session = Depends(get_db)):
    user = (
        db.query(Login)
        .filter(
            Login.username == data.username,
            Login.is_active.is_(True),
        )
        .first()
    )

    if not user or not verify_password(data.password, user.password):
        return response(
            status=False,
            message="Invalid username or password",
            data=None,
        )

    assigned_role = (
        db.query(Role)
        .filter(
            Role.id == user.role_id,
            Role.is_active.is_(True),
        )
        .first()
    )

    if not assigned_role:
        return response(
            status=False,
            message="No active role is assigned to this user",
            data=None,
        )

    if assigned_role.role == "admin":
        return response(
            status=False,
            message="Admin accounts must use the admin login route",
            data=None,
        )

    access_token = create_access_token(
        user_id=user.id,
        role=assigned_role.role,
    )

    return response(
        status=True,
        message="Login successful",
        data={
            "access_token": access_token,
            "token_type": "bearer",
            "user": LoginResponse.model_validate(user).model_dump(mode="json"),
        },
    )


@router.post("/admin/login")
def admin_login(data: LoginSchema, db: Session = Depends(get_db)):
    admin = (
        db.query(Login)
        .filter(
            Login.username == data.username,
            Login.is_active.is_(True),
        )
        .first()
    )

    if not admin or not verify_password(data.password, admin.password):
        return response(
            status=False,
            message="Invalid username or password",
            data=None,
        )

    assigned_role = (
        db.query(Role)
        .filter(
            Role.id == admin.role_id,
            Role.is_active.is_(True),
        )
        .first()
    )

    if not assigned_role or assigned_role.role != "admin":
        return response(
            status=False,
            message="Access denied",
            data=None,
        )

    access_token = create_access_token(
        user_id=admin.id,
        role=assigned_role.role,
    )

    return response(
        status=True,
        message="Admin login successful",
        data={
            "access_token": access_token,
            "token_type": "bearer",
            "user": LoginResponse.model_validate(admin).model_dump(mode="json"),
        },
    )


@router.get("/welcome")
def welcome_user():
    return {"message": "Welcome user!"}