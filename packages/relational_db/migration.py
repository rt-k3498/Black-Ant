from pathlib import Path
import os
from sqlalchemy import create_engine, text

MIGRATIONS_DIR = Path(__file__).parent / "migrations"
DATABASE_URL = os.environ["RELATIONAL_DATABASE_URL"]


def main() -> None:
    engine = create_engine(DATABASE_URL)

    with engine.begin() as connection:
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version text PRIMARY KEY,
                applied_at timestamptz NOT NULL DEFAULT now()
            )
        """))

        applied = set(
            connection.scalars(
                text("SELECT version FROM schema_migrations")
            )
        )

        for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
            version = path.stem
            if version in applied:
                continue

            connection.exec_driver_sql(path.read_text())
            connection.execute(
                text("INSERT INTO schema_migrations (version) VALUES (:version)"),
                {"version": version},
            )
            print(f"Applied {version}")


if __name__ == "__main__":
    main()