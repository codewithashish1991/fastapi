from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List

from .product_model import  Product

class User(SQLModel, table= True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str

    products: List["Product"] = Relationship(back_populates="owner")