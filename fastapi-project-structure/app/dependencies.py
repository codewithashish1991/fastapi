from fastapi import Header, HTTPException, status
from typing_extensions import Annotated

async def get_token_header(
    x_token: Annotated[str, Header()]
) -> None:
    if x_token != "fake-super-secret-token":
        raise  HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="X-Token header invalid"
        )

async def get_query_token(token:str) -> None:
    if token != "jessica":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No Jessica token provided"
        )
