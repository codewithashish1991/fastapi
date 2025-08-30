from fastapi import  APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.models.db import get_session
from app.models.user_model import User as UserModel
from app.services import user_services

router = APIRouter(
    prefix="/users"
)

@router.post("/", response_model=UserModel)
def create_user(
        user:UserModel,
        session: Session = Depends(get_session)
):
    return user_services.create_user(session, user)

@router.get("/", response_model=list[UserModel])
def get_users(
        session: Session = Depends(get_session)
):
    return user_services.get_users(session)

@router.get("/{user_id}", response_model=UserModel)
def get_user(
        user_id:int,
        session: Session = Depends(get_session)
):
    user = user_services.get_user(session, user_id)
    if not user:
        raise HTTPException(404,"User not found")
    return user

