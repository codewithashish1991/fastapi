from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from typing import Optional

from app.models.db import get_session
from app.models.product_model import Product as ProductModel
from app.services import product_services

router = APIRouter(prefix="/products")

@router.post("/", response_model=ProductModel)
def create_product(
        product: ProductModel,
        session: Session = Depends(get_session)
) -> ProductModel:
    return product_services.create_product(session, product)

@router.get("/", response_model=list[ProductModel])
def get_products(
        session: Session = Depends(get_session),
        limit: int = 10,
        offset: int = 0
)->list[ProductModel]:
    return product_services.get_products(session, limit, offset)

@router.get("/by_user/{user_id}", response_model=list[ProductModel])
def get_product_by_user(
        user_id:int,
        session : Session = Depends(get_session)
)->list[ProductModel]:
    return product_services.get_products_by_user(session, user_id)

@router.get("/search", response_model=list[ProductModel])
def ser_product_route(
        title: Optional[str] = None,
        min_price: Optional[float]= None,
        max_price: Optional[float] = None,
        owner_id: Optional[float] = None,
        session: Session = Depends(get_session)
)->list[ProductModel]:
    return product_services.search_product(session, title, min_price, max_price, owner_id)

