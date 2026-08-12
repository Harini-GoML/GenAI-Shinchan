"""
src/db/models.py - structured Shinchan knowledge schema.

The database stores structured information about:
- characters
- school activities
- adventures

This is the structured-data counterpart to the Shinchan RAG knowledge base.
"""

from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey
from sqlalchemy.orm import declarative_base, relationship


Base = declarative_base()


class Character(Base):
    __tablename__ = "characters"

    id = Column(Integer, primary_key=True)

    name = Column(String, unique=True, nullable=False)

    role = Column(String, nullable=False)

    relation = Column(String, nullable=False)

    personality = Column(Text, nullable=False)

    school_activities = relationship(
        "SchoolActivity",
        back_populates="character",
    )

    adventures = relationship(
        "Adventure",
        back_populates="character",
    )


class SchoolActivity(Base):
    __tablename__ = "school_activities"

    id = Column(Integer, primary_key=True)

    character_id = Column(
        Integer,
        ForeignKey("characters.id"),
        nullable=False,
    )

    activity_date = Column(Date, nullable=False)

    activity = Column(String, nullable=False)

    location = Column(String, nullable=False)

    participants = Column(Text, nullable=False)

    outcome = Column(Text, nullable=False)

    character = relationship(
        "Character",
        back_populates="school_activities",
    )


class Adventure(Base):
    __tablename__ = "adventures"

    id = Column(Integer, primary_key=True)

    character_id = Column(
        Integer,
        ForeignKey("characters.id"),
        nullable=False,
    )

    adventure_date = Column(Date, nullable=False)

    title = Column(String, nullable=False)

    location = Column(String, nullable=False)

    participants = Column(Text, nullable=False)

    outcome = Column(Text, nullable=False)

    character = relationship(
        "Character",
        back_populates="adventures",
    )