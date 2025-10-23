from __future__ import annotations

from typing import List
import pandas as pd
from pathlib import Path
from ..types import Profile, ScoredProfile
from ..utils import ensure_dir


ALL_COLUMNS = [
	"source", "user_id", "profile_url",
	"body_score_1_10", "confidence_1_10", "full_body",
	"waist_score", "hip_score", "shoulder_score", "leg_score", "wrist_score", "hand_score", "face_score", "notes"
]


class ExcelExporter:
	def __init__(self, out_path: str):
		self.out_path = Path(out_path)
		ensure_dir(self.out_path.parent)

	def save(self, all_profiles: List[ScoredProfile], selected_profiles: List[ScoredProfile]) -> None:
		df_all = pd.DataFrame([p.model_dump() for p in all_profiles], columns=ALL_COLUMNS)
		df_sel = pd.DataFrame([p.model_dump() for p in selected_profiles], columns=ALL_COLUMNS)
		with pd.ExcelWriter(self.out_path, engine="openpyxl") as writer:
			df_all.to_excel(writer, index=False, sheet_name="Все анкеты")
			df_sel.to_excel(writer, index=False, sheet_name="Отобранные")
