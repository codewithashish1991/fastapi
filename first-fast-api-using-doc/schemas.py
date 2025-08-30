from pydantic import BaseModel, Field, HttpUrl, EmailStr, field_validator, model_validator, create_model
from enum import Enum
from typing import Literal
from datetime import datetime
import re


# noinspection SpellCheckingInspection
class ModelName(str, Enum):
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

class Users(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    age: int = Field(gt=0, lt=100)
    email: EmailStr
    username: str = Field(min_length=3, max_length=100)
    password:str = Field(min_length=8, max_length=100)
    confirm_password: str = Field(min_length=8, max_length=100)
    disabled:bool| None =True
    created_at: datetime = datetime.now()

    # Validate  password
    @field_validator("password")
    def validate_password(cls, v):
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[@$!%*?&]", v):
            raise ValueError("Password must contain at least one special character (@$!%*?&)")
        return v

    # Validate confirm_password matches password
    @model_validator(mode="after")
    def check_passwords_match(self):
        if self.password != self.confirm_password:
            raise ValueError("Password and confirm password do not match")
        return self

UserOut = create_model(
    "UserOut",
    **{
        k: (v.annotation, ...)
        for k, v in Users.model_fields.items()
        if k not in {"password", "confirm_password"}
    }
)

class FilterParams(BaseModel):
    model_config = {"extra": "forbid"} # extra inputs are not allowed

    limit: int = Field(100, gt =0, le=100)
    offset:int = Field(0, ge = 0)
    order_by: Literal["created_at", "updated_at"] = "created_at"
    tags:list[str]=[]

class Image(BaseModel):
    url: HttpUrl
    name: str

class ItemData(BaseModel):
    name: str
    description: str | None = Field(default=None, title="description of item", max_length=300)
    price: float = Field(gt = 0, description="the price must be greater then 0")
    tax: float | None = None
    tags: set[str] = set()
    images: list[Image] | None = None

class Tags(Enum):
    items = "Items"
    users = "Users"
    file_handling = "File Handling"
    products = "Products"
