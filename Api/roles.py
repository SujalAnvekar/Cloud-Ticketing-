from fastapi import APIRouter, Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from connection.auth import get_current_user, require_admin
from connection.database import get_db
from connection.response import response
from models.table import AccessRights, Login, Menu, Permission, Role
from Schemas.roles import CreateRole, UpdateRole, RoleResponse
from uuid import UUID

router=APIRouter()

def build_role_response(db: Session, role: Role) -> dict:
    data = RoleResponse.model_validate(role).model_dump(mode="json")

    access_rows = (
        db.query(AccessRights)
        .filter(AccessRights.role_id == role.id)
        .all()
    )

    menus = {}
    for access in access_rows:
        menu_id = str(access.menu.id)

        if menu_id not in menus:
            menus[menu_id] = {
                "menu": {
                    "id": menu_id,
                    "name": access.menu.name,
                },
                "permissions": [],
            }

        permission = {
            "id": str(access.permission.id),
            "name": access.permission.name,
        }

        if permission not in menus[menu_id]["permissions"]:
            menus[menu_id]["permissions"].append(permission)

    data["menu_access"] = list(menus.values())
    return data


def validate_menu_access(db: Session, menu_access):
    grants = set()

    for item in menu_access:
        menu = db.query(Menu).filter(Menu.id == item.menu).first()
        if not menu:
            return None, response(
                status=False,
                message=f"Menu ID '{item.menu}' not found",
                data=None,
            )

        for permission_id in item.permissions:
            permission = (
                db.query(Permission)
                .filter(Permission.id == permission_id)
                .first()
            )
            if not permission:
                return None, response(
                    status=False,
                    message=f"Permission ID '{permission_id}' not found",
                    data=None,
                )

            grants.add((menu.id, permission.id))

    return grants, None

@router.post("/roles")
def create_role(
    role_data: CreateRole,
    db: Session = Depends(get_db),
    current_user: Login = Depends(require_admin),
):
    role_name = role_data.role.strip()
    if not role_name:
        return response(status=False, message="Role cannot be empty", data=None)

    if db.query(Role).filter(Role.role == role_name).first():
        return response(status=False, message="Role already exists", data=None)

    grants, error = validate_menu_access(db, role_data.menu_access)
    if error:
        return error

    role = Role(role=role_name)

    try:
        db.add(role)
        db.flush()

        for menu_id, permission_id in grants:
            db.add(
                AccessRights(
                    role_id=role.id,
                    menu_id=menu_id,
                    permission_id=permission_id,
                )
            )

        db.commit()
        db.refresh(role)
    except IntegrityError as err:
        db.rollback()
        print("CREATE ROLE INTEGRITY ERROR:", repr(err))
        return response(status=False, message="Role already exists", data=None)
    except Exception as err:
        db.rollback()
        print("CREATE ROLE ERROR:", repr(err))
        return response(status=False, message="Unable to create role", data=None)

    return response(
        status=True,
        message="Role created successfully",
        data=build_role_response(db, role),
    )


# @router.get("/roles")
# def fetch_roles(
#     db: Session = Depends(get_db),
#     current_user: Login = Depends(require_admin),
# ):
#     roles = (
#         db.query(Role)
#         .filter(Role.is_active.is_(True))
#         .order_by(Role.id.asc())
#         .all()
#     )

#     return response(
#         status=True,
#         message="Roles fetched successfully",
#         data=[build_role_response(db, role) for role in roles],
#     )

@router.get("/roles")
def fetch_roles(
    db: Session = Depends(get_db),
    current_user: Login = Depends(get_current_user),
):
    roles = (
        db.query(Role)
        .filter(Role.is_active.is_(True))
        .order_by(Role.id.asc())
        .all()
    )

    return response(
        status=True,
        message="Roles fetched successfully",
        data=[build_role_response(db, role) for role in roles],
    )


@router.get("/roles/{role_id}")
def fetch_role(
    role_id: UUID,
    db: Session = Depends(get_db),
    current_user: Login = Depends(get_current_user),
):
    role = (
        db.query(Role)
        .filter(
            Role.id == role_id,
            Role.is_active.is_(True),
        )
        .first()
    )

    if not role:
        return response(
            status=False,
            message="Role not found",
            data=None,
        )

    return response(
        status=True,
        message="Role fetched successfully",
        data=build_role_response(db, role),
    )

# @router.get("/roles/{role_id}")
# def fetch_role(
#     role_id: UUID,
#     db: Session = Depends(get_db),
#     current_user: Login = Depends(require_admin),
# ):
#     role = (
#         db.query(Role)
#         .filter(Role.id == role_id, Role.is_active.is_(True))
#         .first()
#     )
#     if not role:
#         return response(status=False, message="Role not found", data=None)

#     return response(
#         status=True,
#         message="Role fetched successfully",
#         data=build_role_response(db, role),
    # )

@router.put("/roles/{role_id}")
def update_role(
    role_id: UUID,
    role_data: UpdateRole,
    db: Session = Depends(get_db),
    current_user: Login = Depends(require_admin),
):
    role = (
        db.query(Role)
        .filter(Role.id == role_id, Role.is_active.is_(True))
        .first()
    )
    if not role:
        return response(status=False, message="Role not found", data=None)

    if role_data.role is None and role_data.menu_access is None:
        return response(
            status=False,
            message="Please provide at least one field to update",
            data=None,
        )

    role_name = None
    if role_data.role is not None:
        role_name = role_data.role.strip()
        if not role_name:
            return response(
                status=False,
                message="Role cannot be empty",
                data=None,
            )

        duplicate = db.query(Role).filter(
            Role.role == role_name,
            Role.id != role_id,
        ).first()
        if duplicate:
            return response(
                status=False,
                message="Role already exists",
                data=None,
            )

    grants = set()
    if role_data.menu_access is not None:
        grants, error = validate_menu_access(db, role_data.menu_access)
        if error:
            return error

    try:
        if role_name is not None:
            role.role = role_name
            db.query(Login).filter(
            Login.role_id == role.id
            ).update(
                {Login.type: role_name},
                synchronize_session=False,
            )

        if role_data.menu_access is not None:
            existing_grants = {
                (menu_id, permission_id)
                for menu_id, permission_id in db.query(
                    AccessRights.menu_id,
                    AccessRights.permission_id,
                )
                .filter(AccessRights.role_id == role.id)
                .all()
            }

            for menu_id, permission_id in grants:
                if (menu_id, permission_id) not in existing_grants:
                    db.add(
                        AccessRights(
                            role_id=role.id,
                            menu_id=menu_id,
                            permission_id=permission_id,
                        )
                    )

        db.commit()
        db.refresh(role)
    except IntegrityError as err:
        db.rollback()
        print("UPDATE ROLE INTEGRITY ERROR:", repr(err))
        return response(
            status=False,
            message="Unable to update role",
            data=None,
        )
    except Exception as err:
        db.rollback()
        print("UPDATE ROLE ERROR:", repr(err))
        return response(
            status=False,
            message="Unable to update role",
            data=None,
        )

    return response(
        status=True,
        message="Role updated successfully",
        data=build_role_response(db, role),
    )

@router.delete("/roles/{role_id}")
def delete_role(
    role_id: UUID,
    db: Session = Depends(get_db),
    current_user: Login = Depends(require_admin),
):
    role = (
        db.query(Role)
        .filter(Role.id == role_id, Role.is_active.is_(True))
        .first()
    )
    if not role:
        return response(status=False, message="Role not found", data=None)

    try:
        db.query(AccessRights).filter(
            AccessRights.role_id == role.id
        ).delete(synchronize_session=False)

        role.is_active = False
        db.commit()
    except Exception as err:
        db.rollback()
        print("DELETE ROLE ERROR:", repr(err))
        return response(
            status=False,
            message="Unable to delete role",
            data=None,
        )

    return response(
        status=True,
        message="Role deactivated and its permissions removed",
        data=None,
    )