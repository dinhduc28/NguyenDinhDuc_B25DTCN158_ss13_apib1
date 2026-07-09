from datetime import datetime

from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import MenuItem
from schemas import MenuItemCreate, MenuItemUpdate
from userService import (
    create_menu_item,
    get_all_menu_items,
    get_menu_item,
    update_menu_item,
    delete_menu_item,
)

app = FastAPI()

Base.metadata.create_all(bind=engine)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    error = "Error"

    if exc.status_code == 404:
        error = "Not Found"
    elif exc.status_code == 400:
        error = "Bad Request"
    elif exc.status_code == 500:
        error = "Internal Server Error"

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "message": exc.detail,
            "error": error,
            "data": None,
            "path": request.url.path,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        },
    )


@app.post("/menu-items")
def create_item(
    menu: MenuItemCreate,
    db: Session = Depends(get_db),
):
    return create_menu_item(menu, db)


@app.get("/menu-items")
def get_items(
    db: Session = Depends(get_db),
):
    return get_all_menu_items(db)


@app.get("/menu-items/{item_id}")
def get_item(
    item_id: int,
    db: Session = Depends(get_db),
):
    return get_menu_item(item_id, db)


@app.put("/menu-items/{item_id}")
def update_item(
    item_id: int,
    menu: MenuItemUpdate,
    db: Session = Depends(get_db),
):
    return update_menu_item(item_id, menu, db)


@app.delete("/menu-items/{item_id}")
def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
):
    return delete_menu_item(item_id, db)