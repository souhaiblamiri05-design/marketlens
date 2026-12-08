
import logging
from pathlib import Path

from sqlalchemy import text

from src.database.connection import get_engine


logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def initialize_database() -> None:
    """Create the database tables and indexes."""

    schema_path = PROJECT_ROOT / "sql" / "schema.sql"

    schema = schema_path.read_text(encoding="utf-8")

    engine = get_engine()

    try:
        with engine.begin() as connection:

            for statement in schema.split(";"):

                if statement.strip():
                    connection.execute(text(statement))

        logger.info("Database initialized successfully")

    finally:
        engine.dispose()


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    initialize_database()
