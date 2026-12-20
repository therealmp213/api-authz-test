# SecureNotes – aplikacja treningowa do testów autoryzacji API

Projekt zespołowy, temat 10.1 „Test autoryzacji API”. Celowo podatne REST API
(FastAPI + SQLite + JWT) z przełącznikiem trybu `VULNERABLE`:

| Tryb | Polecenie | Co się dzieje |
|---|---|---|
| podatny | `VULNERABLE=1 docker compose up --build` | błędy kontroli dostępu włączone |
| poprawiony | `VULNERABLE=0 docker compose up --build` | wszystkie poprawki włączone |

Dokumentacja API (Swagger): http://localhost:8000/docs

**Tylko dane fikcyjne. Uruchamiać wyłącznie lokalnie.**

## Konta testowe

| Login | Hasło | Rola |
|---|---|---|
| alice | alice123 | user |
| bob | bob123 | user |
| admin | admin123 | admin |

## Endpointy i podatności

| Endpoint | Kto powinien mieć dostęp | Błąd w trybie podatnym | OWASP |
|---|---|---|---|
| `POST /auth/login` | każdy | token bez `exp`, brak weryfikacji podpisu | API2 |
| `GET/PUT/DELETE /notes/{id}` | właściciel notatki | brak sprawdzenia właściciela | API1 |
| `GET/PATCH /users/me` | zalogowany | można ustawić `role`, odpowiedź ujawnia `password_hash` | API3 |
| `GET /admin/users`, `DELETE /admin/users/{id}` | rola admin | wystarczy być zalogowanym | API5 |

Wszystkie poprawki są w kodzie oznaczone komentarzem `POPRAWKA`, a błędy komentarzem `BŁĄD`
(`grep -rn "POPRAWKA\|BŁĄD" app/`).

## Uruchomienie w Dockerze (zalecane)

```bash
VULNERABLE=1 docker compose up --build -d   # start w tle
./scripts/sprawdz.sh                         # szybki test ręczny
docker compose exec api python -m app.seed   # reset danych do stanu początkowego
docker compose down                          # zatrzymanie
docker compose down -v                       # zatrzymanie + usunięcie bazy
```

## Uruchomienie bez Dockera (do programowania i testów)

```bash
python3 -m venv .venv
source .venv/bin/activate            # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m app.seed
VULNERABLE=1 uvicorn app.main:app --reload
```

## Testy

```bash
VULNERABLE=1 pytest -v     # wersja podatna
VULNERABLE=0 pytest -v     # wersja poprawiona
```

Fixtures do testów (`client`, `token_alice`, `token_bob`, `token_admin`, `alice_note_id`,
`bob_note_id`, `bob_user_id`) są w `tests/conftest.py`.

## Struktura

```
app/
  main.py        aplikacja FastAPI, start i seed bazy
  config.py      VULNERABLE, SECRET_KEY, DATABASE_URL
  database.py    połączenie z SQLite
  models.py      User, Note (SQLAlchemy)
  schemas.py     modele wejścia/wyjścia (Pydantic)
  auth.py        hasła, JWT, get_current_user, require_role
  seed.py        fikcyjne dane
  routers/       auth.py, notes.py, users.py, admin.py
tests/           conftest.py, test_smoke.py (+ testy Osoby B)
scripts/         sprawdz.sh
```
