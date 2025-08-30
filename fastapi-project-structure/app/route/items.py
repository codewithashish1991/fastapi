from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

from app.dependencies import get_token_header

router = APIRouter(
    prefix="/items",
    tags=["Items"],
    dependencies=[Depends(get_token_header)],
    responses={404:{"description": "not found"}},
)

public_router = APIRouter(
    prefix="/item_list",
    tags=["Items"],
)

template = Jinja2Templates(directory="app/templates")

fake_item_db = {
    "plumbs" :{ "name" : "plumbs" },
    "gun": {"name": "Portal Gun"}
}

@router.get("/")
async def read_item() -> dict:
    return fake_item_db

@public_router.get("/",  response_class=HTMLResponse)
async def show_item_list(request: Request) -> HTMLResponse:
    return template.TemplateResponse("items.html", {"request": request, "items" : fake_item_db})

@router.get("/{item_id}")
async def get_item(item_id:str)-> dict:
    if item_id not in fake_item_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="item not found"
        )
    return fake_item_db[item_id]

@router.put(
    '/{item_id}',
    tags=["custom"],
    responses={403: {"description":"Operation forbidden"}},
)
async def update_item(item_id:str)->dict:
    if item_id!="plumbs":

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="you can only update plumbs item"
        )
    return {"item_id": item_id, "name": "The great Plumbus"}