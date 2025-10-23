from __future__ import annotations

import time
from typing import Iterable, List
import requests
from loguru import logger

from ..config import CONFIG
from ..types import Profile, Filters
from .base import BaseCollector


VK_API = "https://api.vk.com/method"


class VKCollector(BaseCollector):
	name = "vk"

	def __init__(self, filters: Filters):
		super().__init__(filters)
		self.token = CONFIG.vk.api_token
		self.version = CONFIG.vk.api_version

	def _api(self, method: str, params: dict) -> dict:
		params = {"access_token": self.token, "v": self.version, **params}
		resp = requests.post(f"{VK_API}/{method}", data=params, timeout=25)
		resp.raise_for_status()
		data = resp.json()
		if "error" in data:
			raise RuntimeError(data["error"])
		return data["response"]

	def _estimate_age(self, bdate: str | None) -> int | None:
		# bdate formats: DD.MM.YYYY or DD.MM
		try:
			if not bdate:
				return None
			parts = bdate.split(".")
			if len(parts) == 3:
				year = int(parts[2])
				return max(0, time.gmtime().tm_year - year)
		except Exception:
			return None
		return None

	def _profile_url(self, uid: int) -> str:
		return f"https://vk.com/id{uid}"

	def fetch_profiles(self) -> Iterable[Profile]:
		if not self.token:
			logger.warning("VK token not set; skipping VK collection")
			return []
		# Simple strategy: search users by country/region/age/sex via users.search (free but limited)
		params = {
			"count": min(1000, self.filters.limit),
			"has_photo": 1,
		}
		if self.filters.gender == "m":
			params["sex"] = 2
		elif self.filters.gender == "f":
			params["sex"] = 1
		if self.filters.age_min:
			params["age_from"] = self.filters.age_min
		if self.filters.age_max:
			params["age_to"] = self.filters.age_max
		if self.filters.country:
			params["country"] = self.filters.country
		if self.filters.region:
			params["hometown"] = self.filters.region
		fields = "bdate,sex,city,country,relation,photo_max"  # minimal
		resp = self._api("users.search", {**params, "fields": fields})
		items = resp.get("items", [])
		profiles: List[Profile] = []
		for it in items:
			uid = it["id"]
			gender = "m" if it.get("sex") == 2 else ("f" if it.get("sex") == 1 else None)
			age = self._estimate_age(it.get("bdate"))
			status = str(it.get("relation")) if it.get("relation") is not None else None
			country = it.get("country", {}).get("title") if isinstance(it.get("country"), dict) else None
			region = it.get("city", {}).get("title") if isinstance(it.get("city"), dict) else None
			photo_urls: List[str] = []
			# photos.get for user
			try:
				ph_resp = self._api("photos.get", {
					"owner_id": uid,
					"album_id": "profile",
					"rev": 0,
					"extended": 0,
					"count": 50,
				})
				for ph in ph_resp.get("items", []):
					# take largest size
					sizes = ph.get("sizes", [])
					if sizes:
						photo_urls.append(sorted(sizes, key=lambda s: s.get("width", 0)*s.get("height", 0))[-1]["url"])
			except Exception as e:
				logger.debug(f"VK photos.get failed for {uid}: {e}")
			profile = Profile(
				source="vk",
				user_id=str(uid),
				profile_url=self._profile_url(uid),
				first_name=it.get("first_name"),
				last_name=it.get("last_name"),
				gender=gender,
				age=age,
				status=status,
				country=country,
				region=region,
				photo_urls=photo_urls,
			)
			profiles.append(profile)
		return self.apply_filters(profiles)
