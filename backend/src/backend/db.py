from sqlalchemy import MetaData, create_engine
from backend.config import settings

from sqlalchemy.orm import DeclarativeBase, Session
from collections.abc import Iterator

engine = create_engine(settings.database_url)

class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "%(table_name)s_%(column_0_name)s_key",
        "fk": "%(table_name)s_%(column_0_name)s_fkey",
        "pk": "%(table_name)s_pkey",
    })


def get_db() -> Iterator[Session]: 
    with Session(engine) as session:
        yield session
