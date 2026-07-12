import asyncio
import logging
import json
import httpx

from database import DatabaseManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

BASE_URL = "https://modrinth.com"

class ModrinthParser:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
        self.headers = {
            "User-Agent": "MyMinecraftParser/1.0 (Junior Python Developer Project)"
        }
        self.semaphore = asyncio.Semaphore(2)

    async def get_mod_links(self, client: httpx.AsyncClient, page: int) -> list[str]:
        limit = 20
        offset = (page - 1) * limit

        url = f"https://api.modrinth.com/v2/search?limit={limit}&offset={offset}&facets=[[%22project_type:mod%22]]"

        try:
            response = await client.get(url, timeout=10.0)
            if response.status_code != 200:
                logging.error(f"Не удалось загрузить API каталога (страница {page}): Статус {response.status_code}")
                return []

            data = response.json()
            slugs = []

            for hit in data.get("hits", []):
                slug = hit.get("slug")
                if slug:
                    slugs.append(slug)

            return slugs
        except Exception as e:
            logging.error(f"Ошибка при сборе ссылок через API со страницы {page}: {e}")
            return []

    async def parse_single_mod(self, client: httpx.AsyncClient, slug: str):
        async with self.semaphore:
            try:
                await asyncio.sleep(1.0)

                url = f"https://api.modrinth.com/v2/project/{slug}"
                response = await client.get(url, timeout=10.0)

                if response.status_code != 200:
                    logging.warning(f"Пропуск мода {slug}: Статус {response.status_code}")
                    return

                data = response.json()

                name = data.get("title", "None")

                raw_id = data.get("id", slug)
                mod_id = abs(hash(raw_id)) % (10 ** 8)

                full_text = data.get("description", "")
                if full_text and len(full_text) > 1000:
                    full_text = full_text[:1000] + "..."

                icon_url = data.get(
                    "icon_url") or "https://i.pinimg.com/736x/0f/c2/b0/0fc2b09b645e3f878ce39232ec3e552e.jpg"

                team_id = data.get("team")
                authors = ["Unknown"]

                if team_id:
                    try:
                        team_url = f"https://api.modrinth.com/v2/team/{team_id}/members"
                        team_response = await client.get(team_url, timeout=5.0)

                        if team_response.status_code == 200:
                            team_data = team_response.json()
                            authors = [
                                member.get("user", {}).get("username")
                                for member in team_data
                                if member.get("user", {}).get("username")
                            ]
                    except Exception as team_err:
                        logging.warning(f"Не удалось подгрузить авторов для {slug}: {team_err}")

                if not authors:
                    authors = ["Unknown"]

                mod_data = {
                    "id": mod_id,
                    "name": name,
                    "about": full_text,
                    "authors": authors,
                    "minecraft_versions": data.get("game_versions", ["None"]),
                    "platforms": data.get("loaders", ["None"]),
                    "number_of_downloads": data.get("downloads", 0),
                    "followers": data.get("followers", 0),
                    "last_update": data.get("updated", "None"),
                    "path_to_icon": icon_url,
                    "supported_environments": data.get("environments", []),
                    "tags": data.get("categories", []),
                    "versions": []
                }

                await self.db.upsert_mod(mod_data)
                logging.info(f"Успешно спарсен через API и обновлен мод: {name}")
                logging.info(f"Собранные данные мода:\n{json.dumps(mod_data, indent=4, ensure_ascii=False)}")

            except Exception as e:
                logging.error(f"Ошибка при обработке мода {slug}: {e}")

    async def start_parsing(self, max_pages: int = 5):
        logging.info("Запуск процесса парсинга Modrinth...")

        async with httpx.AsyncClient(headers=self.headers, follow_redirects=True) as client:
            all_slugs = []
            for page in range(1, max_pages + 1):
                logging.info(f"Сканируем страницу каталога {page}...")
                slugs = await self.get_mod_links(client, page)
                all_slugs.extend(slugs)

            all_slugs = list(set(all_slugs))
            logging.info(f"Всего найдено {len(all_slugs)} уникальных модов для обработки.")

            tasks = [self.parse_single_mod(client, slug) for slug in all_slugs]
            await asyncio.gather(*tasks)

        logging.info("Парсинг успешно завершен!")