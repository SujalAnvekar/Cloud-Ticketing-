from connection.database import engine, Base
from Api.login import router as login_router
from Api.users import router as user_router
from Api.tickets import router as ticket_router
from Api.roles import router as roles_router
from Api.menus import router as menus_router
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi import FastAPI

from fastapi import Depends,Request
from connection.auth import get_current_user
from models.table import Login

from connection.auth import require_route_permission

app = FastAPI()


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):

    errors = exc.errors()

    if any(error["loc"][-1] == "phone" for error in errors):
        message = "Phone number must be exactly 10 digits"
    else:
        message = "Invalid input"

    return JSONResponse(
        status_code=422,
        content={
            "status": False,
            "message": message,
            "data": None
        }
    )


# Create PostgreSQL table
Base.metadata.create_all(bind=engine)
app.include_router(login_router, tags=["Login"])

app.include_router(user_router,tags=["User"],dependencies=[Depends(require_route_permission)],)
app.include_router(ticket_router,tags=["Tickets"],dependencies=[Depends(require_route_permission)],)
app.include_router(roles_router,tags=["Roles"],dependencies=[Depends(require_route_permission)],)
app.include_router(menus_router,tags=["Menus"],dependencies=[Depends(require_route_permission)],)

# app.include_router(login_router, tags=["Login"])
# app.include_router(user_router,tags=["User"])
# app.include_router(ticket_router, tags=["Tickets"])
# app.include_router(roles_router,tags=["Roles"])
# app.include_router(menus_router,tags=["Menus"])



@app.get("/")
def home():
    return {"message": "FastAPI is running!"}



# @app.get("/test-auth")
# def test_auth(current_user: Login = Depends(get_current_user)):
#     return {
#         "message": "Authentication successful",
#         "username": current_user.username,
#         "role": current_user.type
#     }