from fastapi import APIRouter, Query, Path, status
from typing import Annotated, Any

from app.schema import User

router = APIRouter()


users = [{"username": "wtit768"}, {"username": "dp1991"}, {"username": "moneynath"}]


@router.get("/users/", response_model=list[User], tags=["Users"])
async def read_users(
        offset: Annotated[int, Query(ge=0, le=100)]= 0,
        limit: Annotated[int, Query(gt=0)]=100
) -> Any:
    return users[offset: offset+limit]

@router.get("/users/me", response_model=User, tags=["Users"])
async def read_user_me() -> dict:
    return users[1]

@router.get("/users/{username}", response_model=User, tags=["Users"])
async def read_user(
        username: Annotated[str | None, Path(title="username", alias="username", description="this should be user's username")]
) -> dict:
    return {"username": username}
