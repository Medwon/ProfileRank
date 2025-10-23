from __future__ import annotations

import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass
class VKConfig:
	api_token: str = os.getenv("VK_API_TOKEN", "")
	api_version: str = os.getenv("VK_API_VERSION", "5.199")


@dataclass
class TGConfig:
	api_id: int = int(os.getenv("TG_API_ID", "0") or 0)
	api_hash: str = os.getenv("TG_API_HASH", "")
	session: str = os.getenv("TG_SESSION", "bodyest")


@dataclass
class AppConfig:
	vk: VKConfig = field(default_factory=VKConfig)
	tg: TGConfig = field(default_factory=TGConfig)
	data_dir: str = os.getenv("DATA_DIR", "data")


CONFIG = AppConfig()
