"""
scripts/seed_db.py - populates the Shinchan structured knowledge database
from the deterministic rows in src/db/seed_data.py.

Safe to re-run:
- Clears child tables before parent tables.
- Reinserts all records from seed_data.py.
- Keeps the database synchronized with the current seed data.

Run from the project root:

    python -m scripts.seed_db
"""

from src.db.database import SessionLocal

from src.db.models import (
    Adventure,
    Character,
    SchoolActivity,
)

from src.db.seed_data import (
    ADVENTURES,
    CHARACTERS,
    SCHOOL_ACTIVITIES,
)


def main():
    session = SessionLocal()

    try:
        # ---------------------------------------------------------
        # Clear existing data
        # ---------------------------------------------------------
        # Child tables must be cleared before the parent table
        # because they contain foreign keys referencing characters.

        session.query(SchoolActivity).delete()
        session.query(Adventure).delete()
        session.query(Character).delete()

        session.flush()

        # ---------------------------------------------------------
        # Insert characters
        # ---------------------------------------------------------

        characters_by_name = {}

        for row in CHARACTERS:
            character = Character(
                name=row["name"],
                role=row["role"],
                relation=row["relationship"],
                personality=row["personality"],
            )

            session.add(character)

            characters_by_name[row["name"]] = character

        # Flush so that every character receives its database ID.
        session.flush()

        # ---------------------------------------------------------
        # Insert school activities
        # ---------------------------------------------------------

        for row in SCHOOL_ACTIVITIES:

            # School activities currently represent activities
            # involving Shinchan and his classmates.
            character = characters_by_name.get("Shinnosuke Nohara")

            if character is None:
                raise ValueError(
                    "Shinnosuke Nohara must exist in CHARACTERS "
                    "before inserting school activities."
                )

            activity = SchoolActivity(
                character_id=character.id,
                activity_date=row["activity_date"],
                activity=row["activity"],
                location=row["location"],
                participants=row["participants"],
                outcome=row["outcome"],
            )

            session.add(activity)

        # ---------------------------------------------------------
        # Insert adventures
        # ---------------------------------------------------------

        for row in ADVENTURES:

            # Adventures are associated with Shinchan as the
            # primary character.
            character = characters_by_name.get("Shinnosuke Nohara")

            if character is None:
                raise ValueError(
                    "Shinnosuke Nohara must exist in CHARACTERS "
                    "before inserting adventures."
                )

            adventure = Adventure(
                character_id=character.id,
                adventure_date=row["adventure_date"],
                title=row["title"],
                location=row["location"],
                participants=row["participants"],
                outcome=row["outcome"],
            )

            session.add(adventure)

        # ---------------------------------------------------------
        # Commit
        # ---------------------------------------------------------

        session.commit()

        print(
            f"Seeded "
            f"{len(CHARACTERS)} characters, "
            f"{len(SCHOOL_ACTIVITIES)} school activities, "
            f"{len(ADVENTURES)} adventures."
        )

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


if __name__ == "__main__":
    main()