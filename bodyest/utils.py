from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable
from loguru import logger
import requests


def ensure_dir(path: str | Path) -> Path:
	p = Path(path)
	p.mkdir(parents=True, exist_ok=True)
	return p


def download_file(url: str, dst_dir: str | Path) -> Path:
	dst_dir = ensure_dir(dst_dir)
	name = url.split("?")[0].rstrip("/").split("/")[-1] or "file"
	path = Path(dst_dir) / name
	try:
		resp = requests.get(url, timeout=20)
		resp.raise_for_status()
		path.write_bytes(resp.content)
		return path
	except Exception as e:
		logger.warning(f"download failed {url}: {e}")
		raise
