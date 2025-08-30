from rich.table import Column
from sqlmodel import Field, SQLModel, Column
from datetime import datetime
from sqlalchemy import DateTime, func

class Hero(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str | None = Field(index=True)
    age: int | None = Field(default=None, index=True)
    secret_name: str

    #timestamps
    created_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    )
    updated_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    )