from pydantic import BaseModel, Field

class EmailModel(BaseModel):
    to: str = Field(min_length=5, max_length=200, default="")
    subject: str = Field(min_length=5, max_length=500, default="")
    body_html: str | None = Field(min_length=5, default="")
    body_text: str | None = Field(min_length=5, default="")