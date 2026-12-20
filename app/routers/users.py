from fastapi import APIRouter, Body, Depends
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.models import User
from app.schemas import UserOut, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


def user_view(user: User) -> dict:
    data = UserOut.model_validate(user).model_dump()
    if settings.VULNERABLE:
        # BŁĄD (API3): odpowiedź ujawnia hash hasła
        data["password_hash"] = user.password_hash
    return data


@router.get("/me")
def read_me(user: User = Depends(get_current_user)):
    return user_view(user)


@router.patch("/me")
def update_me(payload: dict = Body(..., examples=[{"display_name": "Ala"}]),
              user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if settings.VULNERABLE:
        # BŁĄD (API3, mass assignment): kopiujemy WSZYSTKIE pola z żądania,
        # łącznie z "role" -> zwykły użytkownik może zostać adminem
        for key, value in payload.items():
            if key != "id" and hasattr(User, key):
                setattr(user, key, value)
    else:
        # POPRAWKA (API3): tylko pola z listy dozwolonych (schemat UserUpdate)
        try:
            data = UserUpdate.model_validate(payload)
        except ValidationError as e:
            raise RequestValidationError(e.errors())
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(user, key, value)
    db.commit()
    db.refresh(user)
    return user_view(user)
