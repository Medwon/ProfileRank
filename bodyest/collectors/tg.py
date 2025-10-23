from __future__ import annotations

from typing import Iterable, List
from pathlib import Path
from loguru import logger
from telethon import TelegramClient

from ..config import CONFIG
from ..types import Profile, Filters
from .base import BaseCollector
from ..utils import ensure_dir


class TGCollector(BaseCollector):
	name = "tg"

	def __init__(self, filters: Filters):
		super().__init__(filters)
		self.client = TelegramClient(CONFIG.tg.session, CONFIG.tg.api_id, CONFIG.tg.api_hash)
		self.base_dir = ensure_dir(Path(CONFIG.data_dir) / "tg")

	async def _collect_dialogs(self) -> List[Profile]:
		profiles: List[Profile] = []
		async with self.client:
			async for dialog in self.client.iter_dialogs():
				entity = dialog.entity
				# Отбираем только персональные аккаунты, пропуская ботов и каналы
				if getattr(entity, "bot", False):
					continue
				if not hasattr(entity, "id"):
					continue
				user_id = str(entity.id)
				username = getattr(entity, "username", None)
				url = f"https://t.me/{username}" if username else f"https://t.me/{user_id}"

				user_dir = ensure_dir(self.base_dir / user_id)
				photo_urls: List[str] = []
				try:
					idx = 0
					async for ph in self.client.iter_profile_photos(entity, limit=50):
						idx += 1
						out_path = user_dir / f"profile_{idx}.jpg"
						await self.client.download_media(ph, file=str(out_path))
						if out_path.exists():
							photo_urls.append(str(out_path))
				except Exception as e:
					logger.debug(f"TG photos failed for {user_id}: {e}")

				profiles.append(Profile(
					source="tg",
					user_id=user_id,
					profile_url=url,
					first_name=getattr(entity, "first_name", None),
					last_name=getattr(entity, "last_name", None),
					gender=None,
					age=None,
					status=None,
					country=None,
					region=None,
					photo_urls=photo_urls,
					notes="",
				))
		return profiles

	def fetch_profiles(self) -> Iterable[Profile]:
		if CONFIG.tg.api_id == 0 or not CONFIG.tg.api_hash:
			logger.warning("Telegram API credentials not set; skipping TG collection")
			return []
		profiles = self.client.loop.run_until_complete(self._collect_dialogs())
		return self.apply_filters(profiles)
