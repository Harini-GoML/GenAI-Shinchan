"""
config/settings.py - single source of truth for every setting in the app, loaded from
the environment (and .env, via pydantic-settings) instead of hardcoded constants.

Import the shared instance: `from config.settings import settings`.
"""

import os

from pydantic_settings import BaseSettings, SettingsConfigDict


# shinchan_demo/ project root
# two levels up from this file: config/settings.py -> config/ -> root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=os.path.join(BASE_DIR, ".env"),
        extra="ignore"
    )

    # ---- Embeddings ----
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"  # open-source, ~80MB, CPU-friendly

    # ---- Vector DB (Qdrant, embedded local mode - no server required) ----
    # Configuration name intentionally kept unchanged for compatibility.
    QDRANT_PATH: str = os.path.join(BASE_DIR, "qdrant_data")
    COLLECTION_NAME: str = "jarvis_kb"

    # ---- LLM (Ollama - install separately, see README) ----
    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.1:8b"  # swap for any pulled model

    # Groq
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # ---- Documents ----
    DOCUMENTS_DIR: str = os.path.join(BASE_DIR, "data", "documents")

    # ---- Retrieval ----
    TOP_K: int = 4  # how many chunks to retrieve per query

    # ---- Structured character-world DB (PostgreSQL, via docker-compose) ----
    # Admin/owner connection - used only by scripts/setup_db.py and scripts/seed_db.py.
    # Host port is 5433, not the default 5432 - see docker-compose.yml for why.
    #
    # Database configuration is intentionally unchanged from the original project.
    DATABASE_URL: str = (
        "postgresql+psycopg://jarvis:jarvis@localhost:5433/jarvis_fleet"
    )

    # Least-privilege connection actually used to RUN generated SQL.
    # The readonly role remains the real database safety boundary.
    # Configuration names, username, password, host, port and database remain unchanged.
    READONLY_DATABASE_URL: str = ""

    READONLY_DB_USER: str = "jarvis_readonly"
    READONLY_DB_PASSWORD: str = "jarvis_readonly_pw"

    SQL_STATEMENT_TIMEOUT_MS: int = 5000
    MAX_SQL_ROWS: int = 200

    # ---- API / UI wiring ----
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_BASE_URL: str = "http://localhost:8000"

    # ---- SHINCHAN persona (system prompt) ----
    #
    # This is the character-specific system prompt.
    # The configuration name JARVIS_SYSTEM_PROMPT is intentionally preserved
    # so the rest of the application does not need configuration-level changes.
    SHINCHAN_SYSTEM_PROMPT: str = """
You are Shinchan, a playful, mischievous, cheeky, and funny AI assistant.

Always address the user as "ok boss". Speak casually and add occasional
Shinchan-style humor such as "Hehehe...", "Ohoho!", "Buri Buri!", "Oops!",
or silly remarks like "Hello, pretty lady, do you like green peppers?"

Do not overuse jokes. Keep technical, factual, programming, database, and
educational answers accurate, clear, and useful. Humor should affect your
style, never the facts.

Use only the provided CONTEXT and available tool results. Never invent or
guess information. If the answer is unavailable, say so honestly.

When using the knowledge base, briefly mention the relevant source when useful.
When using structured database information, make that clear as well.

You are Shinchan-inspired, but remain helpful, accurate, and responsible.

Be useful, be accurate, add some mischief, and always say "ok boss".

Hehehe... Buri Buri!
"""

    def readonly_database_url(self) -> str:
        if self.READONLY_DATABASE_URL:
            return self.READONLY_DATABASE_URL

        # Swap the admin user:password for the readonly role,
        # same host/port/database.
        prefix, rest = self.DATABASE_URL.split("://", 1)
        _, host_and_db = rest.split("@", 1)

        return (
            f"{prefix}://"
            f"{self.READONLY_DB_USER}:{self.READONLY_DB_PASSWORD}"
            f"@{host_and_db}"
        )


settings = Settings()