from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.models import Note, User
from app.schemas import NoteIn, NoteOut

router = APIRouter(prefix="/notes", tags=["notes"])


def load_note(note_id: int, user: User, db: Session) -> Note:
    """Wspólne miejsce kontroli dostępu do notatki (API1 / BOLA)."""
    note = db.get(Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Not found")
    # POPRAWKA (API1): obiekt musi należeć do zalogowanego użytkownika.
    # 404 zamiast 403, żeby nie zdradzać, że notatka o tym ID istnieje.
    if not settings.VULNERABLE and note.owner_id != user.id:
        raise HTTPException(status_code=404, detail="Not found")
    return note


@router.get("", response_model=list[NoteOut])
def list_my_notes(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Note).where(Note.owner_id == user.id)).all()


@router.post("", response_model=NoteOut, status_code=201)
def create_note(data: NoteIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    note = Note(title=data.title, content=data.content, owner_id=user.id)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get("/{note_id}", response_model=NoteOut)
def get_note(note_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return load_note(note_id, user, db)


@router.put("/{note_id}", response_model=NoteOut)
def update_note(note_id: int, data: NoteIn, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    note = load_note(note_id, user, db)
    note.title, note.content = data.title, data.content
    db.commit()
    db.refresh(note)
    return note


@router.delete("/{note_id}", status_code=204)
def delete_note(note_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    note = load_note(note_id, user, db)
    db.delete(note)
    db.commit()
    return Response(status_code=204)
