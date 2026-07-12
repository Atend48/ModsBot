from typing import List, Optional, Dict, Any
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from bot.data.models import (
    AsyncSessionLocal, engine, Base,
    Mod, Author, MinecraftVersion, Platform
)


class DatabaseManager:
    def __init__(self):
        self.session_maker = AsyncSessionLocal

    async def init_models(self):
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def _get_or_create_helper(self, session: AsyncSession, model, field, value) -> Any:
        query = select(model).where(field == value)
        result = await session.execute(query)
        instance = result.scalar_one_or_none()

        if not instance:
            instance = model(**{field.name: value})
            session.add(instance)
            await session.flush()
        return instance

    async def upsert_mod(self, mod_data: Dict[str, Any]) -> Mod:
        async with self.session_maker() as session:
            async with session.begin():
                db_authors = [
                    await self._get_or_create_helper(session, Author, Author.name, auth_name)
                    for auth_name in mod_data.get("authors", [])
                ]

                db_versions = [
                    await self._get_or_create_helper(session, MinecraftVersion, MinecraftVersion.version, ver)
                    for ver in mod_data.get("minecraft_versions", [])
                ]

                db_platforms = [
                    await self._get_or_create_helper(session, Platform, Platform.name, plat)
                    for plat in mod_data.get("platforms", [])
                ]

                mod_id = mod_data["id"]
                query = select(Mod).where(Mod.id == mod_id).options(
                    selectinload(Mod.authors),
                    selectinload(Mod.minecraft_versions),
                    selectinload(Mod.platforms)
                )
                result = await session.execute(query)
                mod_instance = result.scalar_one_or_none()

                if mod_instance:
                    mod_instance.name = mod_data.get("name", mod_instance.name)
                    mod_instance.about = mod_data.get("about", mod_instance.about)
                    mod_instance.number_of_downloads = mod_data.get("number_of_downloads",
                                                                    mod_instance.number_of_downloads)
                    mod_instance.followers = mod_data.get("followers", mod_instance.followers)
                    mod_instance.last_update = mod_data.get("last_update", mod_instance.last_update)
                    mod_instance.path_to_icon = mod_data.get("path_to_icon", mod_instance.path_to_icon)
                    mod_instance.supported_environments = mod_data.get("supported_environments",
                                                                       mod_instance.supported_environments)
                    mod_instance.tags = mod_data.get("tags", mod_instance.tags)
                    mod_instance.versions = mod_data.get("versions", mod_instance.versions)
                else:
                    mod_instance = Mod(
                        id=mod_id,
                        name=mod_data["name"],
                        about=mod_data["about"],
                        number_of_downloads=mod_data.get("number_of_downloads", 0),
                        followers=mod_data.get("followers", 0),
                        last_update=mod_data["last_update"],
                        path_to_icon=mod_data["path_to_icon"],
                        supported_environments=mod_data.get("supported_environments", []),
                        tags=mod_data.get("tags", []),
                        versions=mod_data.get("versions", [])
                    )
                    session.add(mod_instance)

                mod_instance.authors = db_authors
                mod_instance.minecraft_versions = db_versions
                mod_instance.platforms = db_platforms

                await session.commit()
                return mod_instance

    async def get_filtered_mods(
            self,
            version: Optional[str] = None,
            platform: Optional[str] = None,
            limit: int = 10,
            offset: int = 0
    ) -> List[Mod]:
        async with self.session_maker() as session:
            query = select(Mod).options(
                selectinload(Mod.authors),
                selectinload(Mod.minecraft_versions),
                selectinload(Mod.platforms)
            )

            if version:
                query = query.join(Mod.minecraft_versions).where(MinecraftVersion.version == version)
            if platform:
                query = query.join(Mod.platforms).where(Platform.name == platform)

            query = query.order_by(Mod.number_of_downloads.desc()).limit(limit).offset(offset)

            result = await session.execute(query)
            return list(result.scalars().all())

    async def get_mod_by_id(self, mod_id: int) -> Optional[Mod]:
        async with self.session_maker() as session:
            query = select(Mod).where(Mod.id == mod_id).options(
                selectinload(Mod.authors),
                selectinload(Mod.minecraft_versions),
                selectinload(Mod.platforms)
            )
            result = await session.execute(query)
            return result.scalar_one_or_none()