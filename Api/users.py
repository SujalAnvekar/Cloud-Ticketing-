from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from connection.database import get_db
from connection.security import verify_password,hash_password
from models.table import Login,Role
from Schemas.login import LoginSchema, LoginResponse
from Schemas.users import Create_users,UserResponse,UpdateUser
from sqlalchemy import or_
from connection.response import response
from uuid import UUID
from connection.auth import get_current_user,require_admin,require_admin_or_operator


router=APIRouter()

# Create User
# @router.post("/users")
# def create_users(user: Create_users, db: Session = Depends(get_db),current_user:Login=Depends(require_admin)):

#     # Check username
#     existing_user = db.query(Login).filter(
#         Login.username == user.username
#     ).first()

#     if existing_user:
#         return response(
#             status=False,
#             message="Username already exists",
#             data=None,
#         )

#     assigned_role = db.query(Role).filter(Role.id == user.role_id).first()

#     if not assigned_role:
#         return response(
#             status=False,
#             message="User role not found",
#             data=None,
#         )

#     if assigned_role.role not in {"admin", "user"}:
#     return response(
#         status=False,
#         message="Only admin and user roles are supported",
#         data=None,
#     )

#     new_user = Login(
#     username=user.username,
#     password=hash_password(user.password),
#     name=user.name,
#     phone=user.phone,
#     type=assigned_role.role,
#     role_id=assigned_role.id,
# )

#     try:
#         db.add(new_user)
#         db.commit()
#         db.refresh(new_user)

#     except Exception as e:
#         db.rollback()
#         print("CREATE ERROR:", repr(e))
#         return response(
#         status=False,
#         message="Unable to create users",
#         data=None,
#     )

#     return response(
#         status=True,
#         message="User created successfully",
#         data=LoginResponse.model_validate(new_user).model_dump(mode="json"),
#     )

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

    assigned_role = db.query(Role).filter(
        Role.id == user.role_id
    ).first()

    if not assigned_role:
        return response(
            status=False,
            message="Role not found",
            data=None,
        )

    if assigned_role.role not in {"admin", "user"}:
        return response(
            status=False,
            message="Only admin and user roles are supported",
            data=None,
        )

    new_user = Login(
        username=user.username,
        password=hash_password(user.password),
        name=user.name,
        phone=user.phone,
        type=assigned_role.role,
        role_id=assigned_role.id,
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception as e:
        db.rollback()
        print("CREATE ERROR:", repr(e))
        return response(
            status=False,
            message="Unable to create user",
            data=None,
        )

    return response(
        status=True,
        message="User created successfully",
        data=LoginResponse.model_validate(new_user).model_dump(mode="json"),
    )

    
@router.get("/users")
def fetch_users(
    db: Session = Depends(get_db),
    current_user: Login = Depends(get_current_user)
):
    # Admin gets all active users
    if current_user.type == "admin":
        users = db.query(Login).filter(
            Login.type == "user",
            Login.is_active == True
        ).order_by(Login.id.asc()).all()

        return response(
            status=True,
            message="Users Fetched successfully",
            data=[
                UserResponse.model_validate(user).model_dump(mode="json")
                for user in users
            ]
        )

    # Regular user gets only their own details
    if current_user.type == "user":
        return response(
            status=True,
            message="User details fetched successfully",
            data=UserResponse.model_validate(current_user).model_dump(mode="json")
        )

    # Operator is not allowed
    raise HTTPException(
        status_code=403,
        detail="You are not authorized to access this endpoint"
    )



@router.get("/users/{user_id}")
def fetch_single_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: Login = Depends(get_current_user)
):
    if current_user.type != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own details"
        )

    user = db.query(Login).filter(
        Login.id == user_id,
        Login.is_active == True
    ).first()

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
def delete_user(user_id:UUID,db:Session=Depends(get_db),current_user:Login=Depends(require_admin)):
    user=db.query(Login).filter(
        Login.id==user_id,
        Login.type=="user",
        Login.is_active==True
    ).first()

    if not user:
        return response(
            status=False,
            message="User not found",
            data=None,
        )
    try:
        user.is_active = False
        db.commit()

        return response(
            status=True,
            message="User deleted successfully",
        )
    except Exception as e:
        db.rollback()

        return response(
            status=False,
            message="Unable to delete user",
            data=None,
        )


@router.put("/users/{user_id}")
def update_user(user_id: UUID,user_data: UpdateUser,db: Session = Depends(get_db),current_user:Login=Depends(require_admin)):
    user = db.query(Login).filter(
        Login.id == user_id,
        Login.is_active.is_(True),
        # Login.is_active==True
        ).first()

    if not user:
        return response(
            status=False,
            message="User not found",
            data=None
        )

    if (
        user_data.name is None
        and user_data.phone is None
        and user_data.role_id is None):


        return response(
            status=False,
            message="Please provide at least one field to update",
            data=None,
        )
    assigned_role = None
    if user_data.role_id is not None:
        assigned_role = (
            db.query(Role)
            .filter(Role.id == user_data.role_id)
            .first()
        )

        if not assigned_role:
            return response(
                status=False,
                message="Role not found",
                data=None,
            )

        if assigned_role.role not in {"admin", "user", "operator"}:
            return response(
                status=False,
                message="This role is not supported by Login.type",
                data=None,
            )



    try:
        if user_data.name is not None:
            user.name = user_data.name

        if user_data.phone is not None:
            user.phone = user_data.phone

        if assigned_role is not None:
            user.role_id = assigned_role.id
            user.type = assigned_role.role

        db.commit()

    except IntegrityError:
        db.rollback()
        return response(
            status=False,
            message="Phone number already exists",
            data=None
        )

    except Exception as e:
        db.rollback()
        print("UPDATE ERROR:", repr(e))
        return response(
            status=False,
            message="Unable to update user",
            data=None
        )

    return response(
        status=True,
        message="User updated successfully",
        data=UserResponse.model_validate(user).model_dump(mode="json")
    )
