from fastapi import Depends,HTTPException,status
from fastapi.security import  HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from uuid import UUID
import jwt

from connection.database import get_db
from connection.security import SECRET_KEY,ALGORITHM
from models.table import Login


# Read Bearer token from request
bearer_scheme=HTTPBearer(auto_error=False)


# Get currently logged-in user
def get_current_user(
    credentials:HTTPAuthorizationCredentials=Depends(bearer_scheme),
    db:Session=Depends(get_db)):
    

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Token is missing',
            headers={"WWW-Authenticate": "Bearer"}
        )

    token=credentials.credentials

    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
    
        user_id=payload.get("sub")
        token_role=payload.get("role")

        if not user_id or not token_role:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"}
            )

        user_uuid=UUID(user_id)

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    
    # Find active user in database
    current_user=db.query(Login).filter(
        Login.id==user_uuid,
        Login.is_active==True
    ).first()

    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"}
        )

     # Check whether the role has changed since token creation

    if current_user.type != token_role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User role has changed. Please login again.",
            headers={"WWW-Authenticate": "Bearer"}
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