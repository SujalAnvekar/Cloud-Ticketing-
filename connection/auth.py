from fastapi import Depends,HTTPException,status
from fastapi.security import  HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from uuid import UUID
import jwt
from models.table import AccessRights, Login, Menu, Permission, Role
from connection.database import get_db
from connection.security import SECRET_KEY,ALGORITHM

from fastapi import Request
from sqlalchemy import func


# Read Bearer token from request
bearer_scheme=HTTPBearer(auto_error=False)


# Get currently logged-in user
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is missing",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        user_id = payload.get("sub")

        # The role claim must exist, but its value may be None.
        if not user_id or "role" not in payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
                headers={"WWW-Authenticate": "Bearer"},
            )

        user_uuid = UUID(user_id)
        token_role = payload["role"]

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    current_user = db.query(Login).filter(
        Login.id == user_uuid,
        Login.is_active.is_(True),
    ).first()

    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Role-less users may authenticate, but their token must also have no role.
    if current_user.role_id is None:
        if current_user.type is not None or token_role is not None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User role has changed. Please login again.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return current_user

    assigned_role = db.query(Role).filter(
        Role.id == current_user.role_id,
        Role.is_active.is_(True),
    ).first()

    if not assigned_role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User role is inactive. Please contact an administrator.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if current_user.type != assigned_role.role or token_role != assigned_role.role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User role has changed. Please login again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return current_user

# Check allowed roles
def require_roles(*allowed_roles):
    def role_checker(current_user: Login = Depends(get_current_user)):
        if current_user.type not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not authorized to perform this action"
            )

        return current_user

    return role_checker


# Convenient role dependencies
require_admin = require_roles("admin")

require_admin_or_operator = require_roles("admin", "operator")

def require_permission(menu_name: str, permission_name: str):
    def permission_checker(
        current_user: Login = Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        if current_user.type == "admin":
            return current_user

        if current_user.role_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No role is assigned to this user",
            )

        grant = (
            db.query(AccessRights.id)
            .join(Menu, AccessRights.menu_id == Menu.id)
            .join(Permission, AccessRights.permission_id == Permission.id)
            .join(Role, AccessRights.role_id == Role.id)
            .filter(
                AccessRights.role_id == current_user.role_id,
                Role.is_active.is_(True),
                Menu.name == menu_name,
                Permission.name == permission_name,
            )
            .first()
        )

        if not grant:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission for this action",
            )

        return current_user

    return permission_checker


METHOD_PERMISSION = {
    "GET": "read",
    "HEAD": "read",
    "POST": "create",
    "PUT": "update",
    "PATCH": "update",
    "DELETE": "delete",
}


def require_route_permission(
    request: Request,
    current_user: Login = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Admins bypass menu-permission checks.
    if current_user.type == "admin":
        return current_user

    route= request.scope.get("route")
    route_path=getattr(route,"path","")

    if request.method == "GET" and route_path.rstrip("/").endswith("/users"):
        return current_user

    if current_user.role_id is None:
        raise HTTPException(status_code=403, detail="Access denied")

    # route = request.scope.get("route")
    # route_path = getattr(route, "path", "")

    # Example: /api/v1/tickets/{ticket_id} -> ["api", "v1", "tickets"]
    path_segments = [
        part.lower()
        for part in route_path.split("/")
        if part and not part.startswith("{")
    ]

    menu = (
        db.query(Menu)
        .filter(
            func.lower(Menu.name).in_(path_segments),
            Menu.is_active.is_(True),
        )
        .first()
    )

    permission_name = METHOD_PERMISSION.get(request.method)

    if menu is None or permission_name is None:
        raise HTTPException(status_code=403, detail="Access denied")

    permission = (
        db.query(Permission)
        .filter(func.lower(Permission.name) == permission_name)
        .first()
    )

    if permission is None:
        raise HTTPException(status_code=403, detail="Access denied")

    grant = (
        db.query(AccessRights.id)
        .join(Role, AccessRights.role_id == Role.id)
        .filter(
            AccessRights.role_id == current_user.role_id,
            AccessRights.menu_id == menu.id,
            AccessRights.permission_id == permission.id,
            Role.is_active.is_(True),
        )
        .first()
    )

    if grant is None:
        raise HTTPException(status_code=403, detail="Access denied")

    return current_user