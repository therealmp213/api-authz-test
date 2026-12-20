from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.routers import admin, auth, notes, users
from app.seed import seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed(reset=False)  # przy pierwszym starcie tworzy bazę z fikcyjnymi danymi
    mode = "PODATNY (VULNERABLE=1)" if settings.VULNERABLE else "POPRAWIONY (VULNERABLE=0)"
    print(f"*** SecureNotes uruchomione w trybie: {mode} ***")
    yield


app = FastAPI(title="SecureNotes", version="1.0", lifespan=lifespan,
              description="Aplikacja treningowa do testów autoryzacji API. Tylko dane fikcyjne.")

app.include_router(auth.router)
app.include_router(notes.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok", "vulnerable": settings.VULNERABLE}
