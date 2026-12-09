from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from connection.database import get_db
from connection.security import verify_password,hash_password
from models.table import Login,Role,AccessRights,Menu,Permission
from Schemas.login import LoginSchema, LoginResponse
from Schemas.users import Create_users,UserResponse,UpdateUser
from sqlalchemy import or_
from connection.response import response
from uuid import UUID
from connection.auth import get_current_user,require_admin,require_admin_or_operator


router=APIRouter()

def build_user_response(db: Session, user: Login) -> dict:
    data = LoginResponse.model_validate(user).model_dump(mode="json")

    access_rows = db.query(AccessRights).filter(
        AccessRights.user_id == user.id
    ).all()

    menus = {}

    for access in access_rows:
        menu_id = str(access.menu.id)
        permission = {
            "id": str(access.permission.id),
            "name": access.permission.name,
        }

        if menu_id not in menus:
            menus[menu_id] = {
                "menu": {
                    "id": menu_id,
                    "name": access.menu.name,
                },
                "permissions": [],
            }

        menus[menu_id]["permissions"].append(permission)

    data["menu_access"] = list(menus.values())
    return data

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

    # Use the provided role ID, or default to the "user" role.
    if user.role_id is not None:
        assigned_role = db.query(Role).filter(
            Role.id == user.role_id
        ).first()
    else:
        assigned_role = db.query(Role).filter(
            Role.role == "user"
        ).first()

    if not assigned_role:
        return response(
            status=False,
            message="Role not found",
            data=None,
        )

    # Validate menu and permission IDs before creating the user.
    grants = []
    for item in user.menu_access:
        menu = db.query(Menu).filter(
            Menu.id == item.menu
        ).first()

        if not menu:
            return response(
                status=False,
                message=f"Menu ID '{item.menu}' not found",
                data=None,
            )

        for permission_id in item.permissions:
            permission = db.query(Permission).filter(
                Permission.id == permission_id
            ).first()

            if not permission:
                return response(
                    status=False,
                    message=f"Permission ID '{permission_id}' not found",
                    data=None,
                )

            grants.append((menu.id, permission.id))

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
        db.flush()  # Makes new_user.id available before commit.

        for menu_id, permission_id in grants:
            db.add(AccessRights(
                user_id=new_user.id,
                role_id=assigned_role.id,
                menu_id=menu_id,
                permission_id=permission_id,
            ))

        db.commit()
        db.refresh(new_user)

    except IntegrityError as e:
        db.rollback()
        print("CREATE USER INTEGRITY ERROR:", repr(e))
        return response(
            status=False,
            message="Username or phone number already exists",
            data=None,
        )

    except Exception as e:
        db.rollback()
        print("CREATE USER ERROR:", repr(e))
        return response(
            status=False,
            message="Unable to create user",
            data=None,
        )

    return response(
        status=True,
        message="User created successfully",
        data=build_user_response(db, new_user),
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
            data=[build_user_response(db, user) for user in users]
        )

    # Regular user gets only their own details
    if current_user.type == "user":
        return response(
            status=True,
            message="User details fetched successfully",
           data=build_user_response(db, current_user),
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
        data=build_user_response(db, user),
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

    if (
        user_data.name is None
        and user_data.phone is None
        and user_data.role_id is None
        and user_data.menu_access is None
    ):
        return response(
            status=False,
            message="Please provide at least one field to update",
            data=None,
        )

    assigned_role = user.role
    if user_data.role_id is not None:
        assigned_role = db.query(Role).filter(
            Role.id == user_data.role_id
        ).first()

        if not assigned_role:
            return response(status=False, message="Role not found", data=None)

    # Validate menu and permission IDs before applying changes.
    grants = []
    if user_data.menu_access is not None:
        for item in user_data.menu_access:
            menu = db.query(Menu).filter(Menu.id == item.menu).first()
            if not menu:
                return response(
                    status=False,
                    message=f"Menu ID '{item.menu}' not found",
                    data=None,
                )

            for permission_id in item.permissions:
                permission = db.query(Permission).filter(
                    Permission.id == permission_id
                ).first()
                if not permission:
                    return response(
                        status=False,
                        message=f"Permission ID '{permission_id}' not found",
                        data=None,
                    )

                grants.append((menu.id, permission.id))

    try:
        if user_data.name is not None:
            user.name = user_data.name

        if user_data.phone is not None:
            user.phone = user_data.phone

        if user_data.role_id is not None:
            user.role_id = assigned_role.id
            user.type = assigned_role.role

            # Keep existing access rows aligned with the user's new role.
            for access in user.access_rights:
                access.role_id = assigned_role.id

        if user_data.menu_access is not None:
            existing_grants = {
                (menu_id, permission_id)
                for menu_id, permission_id in db.query(
                    AccessRights.menu_id,
                    AccessRights.permission_id,
                ).filter(
                    AccessRights.user_id == user.id
                ).all()
            }

            for menu_id, permission_id in grants:
                grant = (menu_id, permission_id)

                # Add only grants the user does not already have.
                if grant not in existing_grants:
                    db.add(AccessRights(
                        user_id=user.id,
                        role_id=assigned_role.id,
                        menu_id=menu_id,
                        permission_id=permission_id,
                    ))
                    existing_grants.add(grant)

        db.commit()
        db.refresh(user)

    except IntegrityError as e:
        db.rollback()
        print("UPDATE USER INTEGRITY ERROR:", repr(e))
        return response(
            status=False,
            message="Phone number already exists or duplicate access was provided",
            data=None,
        )

    except Exception as e:
        db.rollback()
        print("UPDATE USER ERROR:", repr(e))
        return response(
            status=False,
            message="Unable to update user",
            data=None,
        )

    return response(
        status=True,
        message="User updated successfully",
        data=build_user_response(db, user),
    )