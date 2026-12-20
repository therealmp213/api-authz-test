"""Fikcyjne dane testowe. Uruchomienie: python -m app.seed (kasuje i tworzy bazę od nowa)."""
from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models import Note, User

USERS = [
    # (username, hasło, rola, notatki)
    ("alice", "alice123", "user", [("Lista zakupów", "mleko, chleb"), ("Pomysł", "projekt na zajęcia")]),
    ("bob", "bob123", "user", [("Sekret Boba", "PIN do szafki: 0000 (fikcyjny)"), ("Plan", "spotkanie w piątek")]),
    ("admin", "admin123", "admin", [("Notatka admina", "przegląd kont")]),
]


def seed(reset: bool = True) -> None:
    if reset:
        Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(User).count() > 0:
            return  # baza już ma dane
        for username, password, role, notes in USERS:
            user = User(username=username, display_name=username.capitalize(),
                        password_hash=hash_password(password), role=role)
            user.notes = [Note(title=t, content=c) for t, c in notes]
            db.add(user)
        db.commit()


if __name__ == "__main__":
    seed(reset=True)
    print("Baza utworzona: alice/alice123, bob/bob123, admin/admin123")
