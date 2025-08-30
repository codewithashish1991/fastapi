from markdown_it.rules_block import table
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .user_model import User

class Product(SQLModel, table= True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    price: float

    owner_id: Optional[int] = Field(default=None, foreign_key="user.id")
    owner: "User" = Relationship(back_populates="products")
