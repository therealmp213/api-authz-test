from pydantic import BaseModel, ConfigDict


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class NoteIn(BaseModel):
    title: str
    content: str


class NoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    content: str
    owner_id: int


class UserOut(BaseModel):
    """POPRAWKA (API3): odpowiedź zawiera tylko bezpieczne pola."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    display_name: str | None
    role: str


class UserUpdate(BaseModel):
    """POPRAWKA (API3): użytkownik może zmienić tylko display_name.
    extra="forbid" -> nieznane pola (np. "role") dają błąd 422."""
    model_config = ConfigDict(extra="forbid")
    display_name: str | None = None
