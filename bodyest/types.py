from __future__ import annotations

from typing import List, Optional, Literal
from pydantic import BaseModel, Field, HttpUrl


Gender = Literal["m", "f", "any"]


class Profile(BaseModel):
	source: Literal["vk", "tg"]
	user_id: str
	profile_url: str
	first_name: Optional[str] = None
	last_name: Optional[str] = None
	gender: Optional[Gender] = None
	age: Optional[int] = None
	status: Optional[str] = None
	country: Optional[str] = None
	region: Optional[str] = None
	photo_urls: List[str] = Field(default_factory=list)
	notes: Optional[str] = None


class PhotoMetrics(BaseModel):
	full_body: bool = False
	waist_score: Optional[float] = None
	hip_score: Optional[float] = None
	shoulder_score: Optional[float] = None
	leg_score: Optional[float] = None
	wrist_score: Optional[float] = None
	hand_score: Optional[float] = None
	face_score: Optional[float] = None
	aesthetic: Optional[float] = None


class ScoredProfile(BaseModel):
	source: Literal["vk", "tg"]
	user_id: str
	profile_url: str
	body_score_1_10: float
	confidence_1_10: float
	full_body: Literal["yes", "no"]
	waist_score: Optional[float] = None
	hip_score: Optional[float] = None
	shoulder_score: Optional[float] = None
	leg_score: Optional[float] = None
	wrist_score: Optional[float] = None
	hand_score: Optional[float] = None
	face_score: Optional[float] = None
	notes: Optional[str] = None


class Filters(BaseModel):
	gender: Gender = "any"
	age_min: Optional[int] = None
	age_max: Optional[int] = None
	statuses: List[str] = Field(default_factory=list)
	country: Optional[str] = None
	region: Optional[str] = None
	limit: int = 300


class SelectCriteria(BaseModel):
	min_body: float = 0
	max_body: float = 10
	min_conf: float = 0
