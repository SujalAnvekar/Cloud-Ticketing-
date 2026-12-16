from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from connection.database import get_db
from connection.security import create_access_token, verify_password
from connection.response import response
from models.table import AccessRights, Login, Menu, Permission, Role
from connection.auth import get_current_user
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

@router.get("/login/access")
def get_access(
    db: Session = Depends(get_db),
    current_user: Login = Depends(get_current_user),
):
    menu_access = {}

    if current_user.role_id is not None:
        rows = (
            db.query(AccessRights)
            .join(Menu, AccessRights.menu_id == Menu.id)
            .join(Permission, AccessRights.permission_id == Permission.id)
            .join(Role, AccessRights.role_id == Role.id)
            .filter(
                AccessRights.role_id == current_user.role_id,
                Menu.is_active.is_(True),
                Role.is_active.is_(True),
            )
            .all()
        )

        for access in rows:
            menu_id = str(access.menu.id)
            item = menu_access.setdefault(
                menu_id,
                {
                    "menu": {
                        "id": menu_id,
                        "name": access.menu.name,
                    },
                    "permissions": [],
                },
            )
            item["permissions"].append({
                "id": str(access.permission.id),
                "name": access.permission.name,
            })

    role_data = None
    if current_user.role:
        role_data = {
            "id": str(current_user.role.id),
            "name": current_user.role.role,
        }

    return response(
        status=True,
        message="User access details fetched successfully",
        data={
            "id": str(current_user.id),
            "username": current_user.username,
            "name": current_user.name,
            "phone": current_user.phone,
            "type": current_user.type,
            "role": role_data,
            "menu_access": list(menu_access.values()),
        },
    )

@router.get("/welcome")
def welcome_user():
    return {"message": "Welcome user!"}