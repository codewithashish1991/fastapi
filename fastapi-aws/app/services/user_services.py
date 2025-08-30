from sqlmodel import Session, select
from app.models.user_model import User

def create_user(
        session: Session, user: User
) ->User:
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def get_users(session : Session):
    return session.exec(select(User)).all()

def get_user(session:Session, user_id: int):
    return session.get(User, user_id)

def update_user(
        session: Session,
        user_id:int,
        new_data: dict
):
    user = session.get(User, user_id)
    if not user:
        return None
    for key, value in new_data.items():
        setattr(user, key, value)

    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def delete_user(session:Session, user_id:int)->bool:
    user = session.get(User, user_id)
    if not user:
        return False
    session.delete(user)
    session.commit()
    return True
