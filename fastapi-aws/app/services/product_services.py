from typing import Optional

from sqlmodel import Session, select
from app.models.product_model import Product

def create_product(session: Session, product: Product) -> Product:
    session.add(product)
    session.commit()
    session.refresh(product)
    return product

def get_products(session: Session, limit: int = 10, offset: int = 0):
    statement = select(Product).offset(offset).limit(limit)
    products = session.exec(statement).all()
    return  products

def get_products_by_user(session: Session, user_id:int):
    statement = select(Product).where(Product.owner_id == user_id)
    result =  session.exec(statement).all() # type: ignore
    return result

def search_product(
        session:Session,
        title: Optional[str] = None,
        min_price: Optional[float]= None,
        max_price: Optional[float] = None,
        owner_id: Optional[float] = None
)-> list[Product]:
    statement = select(Product)
    if title:
        statement = statement.where(Product.title.contains(title))  # type: ignore
    if min_price:
        statement = statement.where(Product.price >= min_price)
    if max_price:
        statement = statement.where(Product.price <= max_price)
    if owner_id is not None:
        statement = statement.where(Product.owner_id == owner_id)

    return session.exec(statement).all() # type: ignore

