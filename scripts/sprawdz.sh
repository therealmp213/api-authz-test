#!/usr/bin/env bash
# Szybkie ręczne sprawdzenie podatności (aplikacja musi działać na porcie 8000).
# Użycie: ./scripts/sprawdz.sh
URL=${URL:-http://localhost:8000}

token() {
  curl -s -X POST "$URL/auth/login" -d "username=$1&password=$2" |
    python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])"
}

echo "Tryb aplikacji: $(curl -s "$URL/health")"
ALICE=$(token alice alice123)
BOB=$(token bob bob123)
BOB_NOTE=$(curl -s -H "Authorization: Bearer $BOB" "$URL/notes" |
  python3 -c "import sys, json; print(json.load(sys.stdin)[0]['id'])")

echo "--- API1 BOLA: alice czyta notatkę boba (id=$BOB_NOTE)"
curl -s -w "  -> HTTP %{http_code}\n" -H "Authorization: Bearer $ALICE" "$URL/notes/$BOB_NOTE"

echo "--- API5 BFLA: alice wywołuje GET /admin/users"
curl -s -w "  -> HTTP %{http_code}\n" -H "Authorization: Bearer $ALICE" "$URL/admin/users"

echo "--- API3: GET /users/me (czy jest password_hash?)"
curl -s -w "  -> HTTP %{http_code}\n" -H "Authorization: Bearer $ALICE" "$URL/users/me"

echo "--- API2: token z podpisem zmienionym na śmieci"
FAKE="${ALICE%.*}.AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
curl -s -w "  -> HTTP %{http_code}\n" -H "Authorization: Bearer $FAKE" "$URL/notes"
