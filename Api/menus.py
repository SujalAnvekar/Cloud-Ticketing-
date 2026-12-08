from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from connection.database import get_db
from connection.response import response
from models.table import Menu
from Schemas.menus import CreateMenu, MenuResponse,UpdateMenu
from uuid import UUID
from sqlalchemy.exc import IntegrityError

router = APIRouter()

@router.get("/menus")
def fetch_menus(db:Session=Depends(get_db)):
    menus=db.query(Menu).order_by(Menu.name.asc()).all()

    return response(
        status=True,
        message="Menus fetched successfully",
        data=[
            MenuResponse.model_validate(menu).model_dump(mode="json")
            for menu in menus
        ]
    )

@router.post("/menus")
def create_menus(data:CreateMenu,db:Session=Depends(get_db)):
    name=data.name.strip()

    if not name:
        return response(status=False, message="Menu name cannot be empty", data=None)

    menu = Menu(name=name)

    try:
        db.add(menu)
        db.commit()
        db.refresh(menu)
    except Exception as err:
        db.rollback()
        print("CREATE MENU ERROR:", repr(err))
        return response(status=False, message="Unable to create menu", data=None)

    return response(
        status=True,
        message="Menu created successfully",
        data=MenuResponse.model_validate(menu).model_dump(mode="json"),
    )


@router.get("/menus/{menu_id}")
def fetch_single_menu(menu_id:UUID,db:Session=Depends(get_db)):
    menu=db.query(Menu).filter(Menu.id==menu_id).first()

    if not menu:
        return response(
            status=False,
            message="Menus not found",
            data=None
        )
    
    return response(
        status=True,
        message="Menu fetched successfully",
        data=MenuResponse.model_validate(menu).model_dump(mode="json"),
    )


@router.put("/menus/{menu_id}")
def update_menu(menu_id:UUID,data:UpdateMenu,db:Session=Depends(get_db)):
    menu=db.query(Menu).filter(Menu.id==menu_id).first()

    if not menu:
        return response(
            status=False,
            message="Menu not found",
            data=None
        )

    new_name=data.name.strip()
    if not new_name:
        return response(status=False, message="Menu name cannot be empty", data=None)
    try:
        menu.name = new_name
        db.commit()
        db.refresh(menu)
    except IntegrityError:
        db.rollback()
        return response(status=False, message="Menu name already exists", data=None)
    except Exception as err:
        db.rollback()
        print("UPDATE MENU ERROR:", repr(err))
        return response(status=False, message="Unable to update menu", data=None)

    return response(
        status=True,
        message="Menu updated successfully",
        data=MenuResponse.model_validate(menu).model_dump(mode="json"),
    )

@router.delete("/menus/{menu_id}")
def delete_menus(menu_id:UUID,db:Session=Depends(get_db)):
    menu=db.query(Menu).filter(Menu.id==menu_id).first()

    if not menu:
        return response(
            status=False,
            message="Menu not found",
            data=None
        )
    try:
        db.delete(menu)
        db.commit()
    except Exception as err:
        db.rollback()
        print("DELETE MENU ERROR:", repr(err))
        return response(status=False, message="Unable to delete menu", data=None)

    return response(
        status=True,
        message="Menu deleted successfully",
        data=None,
    )