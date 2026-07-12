from typing import List
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import String, Text, Integer, ForeignKey, Column, Table, JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

DATABASE_URL = "sqlite+aiosqlite:///db.sqlite3"
engine = create_async_engine(DATABASE_URL)
AsyncSessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


mod_authors = Table(
    "mod_authors",
    Base.metadata,
    Column("mod_id", Integer, ForeignKey("mods.id", ondelete="CASCADE"), primary_key=True),
    Column("author_id", Integer, ForeignKey("authors.id", ondelete="CASCADE"), primary_key=True),
)


mod_minecraft_versions = Table(
    "mod_minecraft_versions",
    Base.metadata,
    Column("mod_id", Integer, ForeignKey("mods.id", ondelete="CASCADE"), primary_key=True),
    Column("version_id", Integer, ForeignKey("minecraft_versions.id", ondelete="CASCADE"), primary_key=True),
)


mod_platforms = Table(
    "mod_platforms",
    Base.metadata,
    Column("mod_id", Integer, ForeignKey("mods.id", ondelete="CASCADE"), primary_key=True),
    Column("platform_id", Integer, ForeignKey("platforms.id", ondelete="CASCADE"), primary_key=True),
)


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)


class MinecraftVersion(Base):
    __tablename__ = "minecraft_versions"

    id: Mapped[int] = mapped_column(primary_key=True)
    version: Mapped[str] = mapped_column(String(30), unique=True)

class Platform(Base):
    __tablename__ = "platforms"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)


class Mod(Base):
    __tablename__ = "mods"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150))
    about: Mapped[str] = mapped_column(Text)

    number_of_downloads: Mapped[int] = mapped_column(default=0)
    followers: Mapped[int] = mapped_column(default=0)
    last_update: Mapped[str] = mapped_column(String(50))
    path_to_icon: Mapped[str] = mapped_column(String(255))

    supported_environments: Mapped[List[str]] = mapped_column(JSON)
    tags: Mapped[List[str]] = mapped_column(JSON)

    versions: Mapped[List[dict]] = mapped_column(JSON)

    authors: Mapped[List[Author]] = relationship(
        secondary=mod_authors, backref="mods"
    )
    minecraft_versions: Mapped[List[MinecraftVersion]] = relationship(
        secondary=mod_minecraft_versions, backref="mods"
    )
    platforms: Mapped[List[Platform]] = relationship(
        secondary=mod_platforms, backref="mods"
    )