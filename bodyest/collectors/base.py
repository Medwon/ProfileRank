from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, List
from loguru import logger

from ..types import Profile, Filters


class BaseCollector(ABC):
	name: str

	def __init__(self, filters: Filters):
		self.filters = filters

	@abstractmethod
	def fetch_profiles(self) -> Iterable[Profile]:
		...

	def apply_filters(self, profiles: Iterable[Profile]) -> List[Profile]:
		result: List[Profile] = []
		for p in profiles:
			if self.filters.gender != "any" and p.gender and p.gender != self.filters.gender:
				continue
			if self.filters.age_min is not None and (p.age or 0) < self.filters.age_min:
				continue
			if self.filters.age_max is not None and (p.age or 999) > self.filters.age_max:
				continue
			if self.filters.statuses and p.status and p.status not in self.filters.statuses:
				continue
			if self.filters.country and p.country and p.country != self.filters.country:
				continue
			if self.filters.region and p.region and self.filters.region.lower() not in p.region.lower():
				continue
			result.append(p)
			if len(result) >= self.filters.limit:
				break
		return result
