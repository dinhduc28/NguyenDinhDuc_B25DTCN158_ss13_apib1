from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session

from models import MenuItem
from schemas import MenuItemCreate, MenuItemUpdate


def response(status_code, message, error, data, path):
    return {
        "statusCode": status_code,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }


def create_menu_item(menu: MenuItemCreate, db: Session):

    check = db.query(MenuItem).filter(
        MenuItem.dish_code == menu.dish_code
    ).first()

    if check:
        raise HTTPException(
            status_code=400,
            detail="Dish code already exists"
        )

    new_menu = MenuItem(
        dish_code=menu.dish_code,
        dish_name=menu.dish_name,
        calorie_count=menu.calorie_count,
        price=menu.price,
        status=menu.status
    )

    try:
        db.add(new_menu)
        db.commit()
        db.refresh(new_menu)

        return response(
            201,
            "Thêm món ăn thành công",
            None,
            new_menu,
            "/menu-items"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Internal Server Error"
        )


def get_all_menu_items(db: Session):

    menus = db.query(MenuItem).all()

    return response(
        200,
        "Lấy danh sách món ăn thành công",
        None,
        menus,
        "/menu-items"
    )


def get_menu_item(item_id: int, db: Session):

    menu = db.query(MenuItem).filter(
        MenuItem.id == item_id
    ).first()

    if not menu:
        raise HTTPException(
            status_code=404,
            detail="Menu item not found"
        )

    return response(
        200,
        "Lấy thông tin món ăn thành công",
        None,
        menu,
        f"/menu-items/{item_id}"
    )


def update_menu_item(item_id: int, menu: MenuItemUpdate, db: Session):

    old_menu = db.query(MenuItem).filter(
        MenuItem.id == item_id
    ).first()

    if not old_menu:
        raise HTTPException(
            status_code=404,
            detail="Menu item not found"
        )

    if menu.dish_code:

        check = db.query(MenuItem).filter(
            MenuItem.dish_code == menu.dish_code,
            MenuItem.id != item_id
        ).first()

        if check:
            raise HTTPException(
                status_code=400,
                detail="Dish code already exists"
            )

    data = menu.model_dump(exclude_unset=True)

    for key, value in data.items():
        setattr(old_menu, key, value)

    try:
        db.commit()
        db.refresh(old_menu)

        return response(
            200,
            "Cập nhật món ăn thành công",
            None,
            old_menu,
            f"/menu-items/{item_id}"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Internal Server Error"
        )


def delete_menu_item(item_id: int, db: Session):

    menu = db.query(MenuItem).filter(
        MenuItem.id == item_id
    ).first()

    if not menu:
        raise HTTPException(
            status_code=404,
            detail="Menu item not found"
        )

    try:
        db.delete(menu)
        db.commit()

        return response(
            200,
            "Xóa món ăn thành công",
            None,
            None,
            f"/menu-items/{item_id}"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Internal Server Error"
        )