from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from connection.auth import get_current_user, require_admin
from connection.database import get_db
from connection.response import response
from connection.security import hash_password
from models.table import Login, Role,AccessRights,Menu,Permission
from Schemas.users import Create_users, UpdateUser, UserResponse
from uuid import UUID


router=APIRouter()

@router.post("/users")
def create_users(
    user: Create_users,
    db: Session = Depends(get_db),
    current_user: Login = Depends(require_admin),
):
    existing_user = db.query(Login).filter(
        Login.username == user.username
    ).first()

    if existing_user:
        return response(
            status=False,
            message="Username already exists",
            data=None,
        )

    assigned_role = None
    if user.role_id is not None:
        assigned_role = db.query(Role).filter(
            Role.id == user.role_id,
            Role.is_active.is_(True),
        ).first()

        if not assigned_role:
            return response(status=False, message="Role not found", data=None)

    new_user = Login(
        username=user.username,
        password=hash_password(user.password),
        name=user.name,
        phone=user.phone,
        type=assigned_role.role if assigned_role else None,
        role_id=assigned_role.id if assigned_role else None,
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except IntegrityError as err:
        db.rollback()
        print("CREATE USER INTEGRITY ERROR:", repr(err))
        return response(
            status=False,
            message="Username or phone number already exists",
            data=None,
        )
    except Exception as err:
        db.rollback()
        print("CREATE USER ERROR:", repr(err))
        return response(
            status=False,
            message="Unable to create user",
            data=None,
        )

    return response(
        status=True,
        message="User created successfully",
        data=UserResponse.model_validate(new_user).model_dump(mode="json"),
    )



# @router.get("/users")
# def fetch_users(
#     db: Session = Depends(get_db),
#     current_user: Login = Depends(get_current_user),
# ):
#     if current_user.type == "admin":
#         users = (
#             db.query(Login)
#             .filter(
#                 or_(Login.type != "admin", Login.type.is_(None)),
#                 Login.is_active.is_(True),
#             )
#             .order_by(Login.id.asc())
#             .all()
#         )

#         return response(
#             status=True,
#             message="Users fetched successfully",
#             data=[
#                 UserResponse.model_validate(user).model_dump(mode="json")
#                 for user in users
#             ],
#         )

#     if current_user.type in ("user", None):
#         return response(
#             status=True,
#             message="User details fetched successfully",
#             data=UserResponse.model_validate(current_user).model_dump(
#                 mode="json"
#             ),
#         )

#     raise HTTPException(
#         status_code=403,
#         detail="You are not authorized to access this endpoint",
#     )

# @router.get("/users/{user_id}")
# def fetch_single_user(
#     user_id: UUID,
#     db: Session = Depends(get_db),
#     current_user: Login = Depends(get_current_user),
# ):
#     if current_user.type != "admin" and current_user.id != user_id:
#         raise HTTPException(
#             status_code=403,
#             detail="You can only access your own details",
#         )

#     user = db.query(Login).filter(
#         Login.id == user_id,
#         Login.is_active.is_(True),
#     ).first()

#     if not user:
#         return response(status=False, message="User not found", data=None)

#     return response(
#         status=True,
#         message="User details fetched successfully",
#         data=UserResponse.model_validate(user).model_dump(mode="json"),
#     )

@router.get("/users")
def fetch_users(
    db: Session = Depends(get_db),
    current_user: Login = Depends(get_current_user),
):
    if current_user.type == "admin":
        users = (
            db.query(Login)
            .filter(
                or_(Login.type != "admin", Login.type.is_(None)),
                Login.is_active.is_(True),
            )
            .order_by(Login.id.asc())
            .all()
        )

        return response(
            status=True,
            message="Users fetched successfully",
            data=[
                UserResponse.model_validate(user).model_dump(mode="json")
                for user in users
            ],
        )

    return response(
        status=True,
        message="User details fetched successfully",
        data=UserResponse.model_validate(current_user).model_dump(mode="json"),
    )

@router.get("/users/{user_id}")
def fetch_single_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: Login = Depends(get_current_user),
):
    user = (
        db.query(Login)
        .filter(
            Login.id == user_id,
            Login.is_active.is_(True),
        )
        .first()
    )

    if not user:
        return response(
            status=False,
            message="User not found",
            data=None,
        )

    return response(
        status=True,
        message="User details fetched successfully",
        data=UserResponse.model_validate(user).model_dump(mode="json"),
    )


@router.delete("/users/{user_id}")
def delete_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: Login = Depends(require_admin),
):
    user = db.query(Login).filter(
        Login.id == user_id,
        or_(Login.type == "user", Login.type.is_(None)),
        Login.is_active.is_(True),
    ).first()

    if not user:
        return response(status=False, message="User not found", data=None)

    try:
        user.is_active = False
        db.commit()
    except Exception as err:
        db.rollback()
        print("DELETE USER ERROR:", repr(err))
        return response(
            status=False,
            message="Unable to delete user",
            data=None,
        )

    return response(status=True, message="User deleted successfully")


@router.put("/users/{user_id}")
def update_user(
    user_id: UUID,
    user_data: UpdateUser,
    db: Session = Depends(get_db),
    current_user: Login = Depends(require_admin),
):
    user = db.query(Login).filter(
        Login.id == user_id,
        Login.is_active.is_(True),
    ).first()

    if not user:
        return response(status=False, message="User not found", data=None)

    provided_fields = user_data.model_fields_set

    if (
        user_data.name is None
        and user_data.phone is None
        and "role_id" not in provided_fields
    ):
        return response(
            status=False,
            message="Please provide at least one field to update",
            data=None,
        )

    assigned_role = None
    if "role_id" in provided_fields and user_data.role_id is not None:
        assigned_role = db.query(Role).filter(
            Role.id == user_data.role_id,
            Role.is_active.is_(True),
        ).first()

        if not assigned_role:
            return response(status=False, message="Role not found", data=None)

    try:
        if user_data.name is not None:
            user.name = user_data.name

        if user_data.phone is not None:
            user.phone = user_data.phone

        if "role_id" in provided_fields:
            user.role_id = assigned_role.id if assigned_role else None
            user.type = assigned_role.role if assigned_role else None

        db.commit()
        db.refresh(user)
    except IntegrityError as err:
        db.rollback()
        print("UPDATE USER INTEGRITY ERROR:", repr(err))
        return response(
            status=False,
            message="Phone number already exists",
            data=None,
        )
    except Exception as err:
        db.rollback()
        print("UPDATE USER ERROR:", repr(err))
        return response(
            status=False,
            message="Unable to update user",
            data=None,
        )

    return response(
        status=True,
        message="User updated successfully",
        data=UserResponse.model_validate(user).model_dump(mode="json"),
    )