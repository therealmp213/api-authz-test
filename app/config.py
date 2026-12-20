import os


class Settings:
    """Ustawienia czytane ze zmiennych środowiskowych przy każdym użyciu,
    dzięki czemu testy mogą przełączać tryb bez restartu Pythona."""

    @property
    def VULNERABLE(self) -> bool:
        # 1 = wersja podatna (domyślnie), 0 = wersja poprawiona
        return os.getenv("VULNERABLE", "1") == "1"

    @property
    def SECRET_KEY(self) -> str:
        return os.getenv("SECRET_KEY", "dev-secret-only-for-tests-change-me-32b")

    @property
    def DATABASE_URL(self) -> str:
        return os.getenv("DATABASE_URL", "sqlite:///./data/securenotes.db")

    TOKEN_MINUTES = 30


settings = Settings()
