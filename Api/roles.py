from fastapi import APIRouter, Depends
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from connection.auth import require_admin
from connection.database import get_db
from connection.response import response
from models.table import Login, Role
from Schemas.roles import CreateRole, UpdateRole, RoleResponse
from uuid import UUID

router=APIRouter()

@router.post('/roles')
def create_roles(role_data:CreateRole,db:Session=Depends(get_db),current_user:Login=Depends(require_admin)):
    role_name=role_data.role.strip()

    if not role_name:
        return response(
            status=False,
            message="Role cannot be empty",
            data=None
        )
    
    if db.query(Role).filter(Role.role==role_name).first():
        return response(status=False, message="Role already exists", data=None)

    role=Role(role=role_name)


    try:
        db.add(role)
        db.commit()
        db.refresh(role)

    except IntegrityError:
        db.rollback()
        return response(status=False, message="Role already exists", data=None)

    except Exception as err:
        db.rollback()
        print("CREATE ROLE ERROR:", repr(err))
        return response(status=False, message="Unable to create role", data=None)

    return response(
        status=True,
        message="Role created successfully",
        data=RoleResponse.model_validate(role).model_dump(mode="json"),
    )

@router.get("/roles")
def fetch_roles(
    db: Session = Depends(get_db),
    current_user: Login = Depends(require_admin),
):
    roles = db.query(Role).order_by(Role.id.asc()).all()

    return response(
        status=True,
        message="Roles fetched successfully",
        data=[
            RoleResponse.model_validate(role).model_dump(mode="json")
            for role in roles
        ],
    )

@router.get("/roles/{role_id}")
def fetch_role(
    role_id: UUID,
    db: Session = Depends(get_db),
    current_user: Login = Depends(require_admin),
):
    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        return response(status=False, message="Role not found", data=None)

    return response(
        status=True,
        message="Role fetched successfully",
        data=RoleResponse.model_validate(role).model_dump(mode="json"),
    )


@router.put("/roles/{role_id}")
def update_role(
    role_id: UUID,
    role_data: UpdateRole,
    db: Session = Depends(get_db),
    current_user: Login = Depends(require_admin),
):
    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        return response(status=False, message="Role not found", data=None)

    role_name = role_data.role.strip()

    if not role_name:
        return response(status=False, message="Role cannot be empty", data=None)

    duplicate = db.query(Role).filter(
        Role.role == role_name,
        Role.id != role_id,
    ).first()

    if duplicate:
        return response(status=False, message="Role already exists", data=None)

    try:
        role.role = role_name
        db.commit()
        db.refresh(role)
    except Exception as err:
        db.rollback()
        print("UPDATE ROLE ERROR:", repr(err))
        return response(status=False, message="Unable to update role", data=None)

    return response(
        status=True,
        message="Role updated successfully",
        data=RoleResponse.model_validate(role).model_dump(mode="json"),
    )


@router.delete("/roles/{role_id}")
def delete_role(
    role_id: UUID,
    db: Session = Depends(get_db),
    current_user: Login = Depends(require_admin),
):
    role = db.query(Role).filter(Role.id == role_id).first()

    if not role:
        return response(status=False, message="Role not found", data=None)

    assigned_users = db.query(Login).filter(Login.role_id == role_id).first()

    if assigned_users:
        return response(
            status=False,
            message="Cannot delete a role assigned to users",
            data=None,
        )

    try:
        db.delete(role)
        db.commit()
    except Exception as err:
        db.rollback()
        print("DELETE ROLE ERROR:", repr(err))
        return response(status=False, message="Unable to delete role", data=None)

    return response(
        status=True,
        message="Role deleted successfully",
        data=None,
    )