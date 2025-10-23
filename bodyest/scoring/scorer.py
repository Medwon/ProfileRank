from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional
import math
import numpy as np
import cv2
from loguru import logger
from pathlib import Path

from ..types import Profile, ScoredProfile
from ..vision.pose import PoseDetector
from ..vision.fragments import estimate_from_pose
from ..vision.face_bmi import FaceBMI
from ..vision.aesthetic import AestheticPredictor


@dataclass
class ScoreParams:
	full_body_weight: float = 0.6
	fragments_weight: float = 0.3
	face_weight: float = 0.1
	min_photos_for_high_conf: int = 3


class BodyScorer:
	def __init__(self):
		self.pose = PoseDetector()
		self.face_bmi = FaceBMI()
		self.aesthetic = AestheticPredictor()
		self.params = ScoreParams()

	def _load_image(self, path_or_url: str) -> Optional[np.ndarray]:
		try:
			p = Path(path_or_url)
			if p.exists():
				img = cv2.imdecode(np.fromfile(str(p), dtype=np.uint8), cv2.IMREAD_COLOR)
				return img
		except Exception:
			pass
		# try URL
		try:
			import requests
			resp = requests.get(path_or_url, timeout=15)
			resp.raise_for_status()
			arr = np.frombuffer(resp.content, np.uint8)
			img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
			return img
		except Exception:
			return None

	def score_profile(self, profile: Profile) -> ScoredProfile:
		fb_scores: List[float] = []
		frag_scores: List[float] = []
		face_scores: List[float] = []
		aesthetic_scores: List[float] = []
		full_body_detected = False

		for url in profile.photo_urls[:50]:
			img = self._load_image(url)
			if img is None:
				continue
			pose_res = self.pose.infer(img)
			full_body_detected = full_body_detected or pose_res.full_body
			fr = estimate_from_pose(img, pose_res)
			if pose_res.full_body:
				vals = [x for x in [fr.waist, fr.hip, fr.leg, fr.shoulder] if x is not None]
				if vals:
					fb_scores.append(float(np.mean(vals)))
			else:
				vals = [x for x in [fr.waist, fr.hip, fr.leg, fr.shoulder] if x is not None]
				if vals:
					frag_scores.append(float(np.mean(vals)))
			# face fallback
			face_bmi = self.face_bmi.estimate(img)
			if face_bmi is not None:
				face_scores.append(face_bmi)
			# aesthetic
			try:
				from PIL import Image
				image_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
				pil = Image.fromarray(image_rgb)
				aesthetic_scores.append(self.aesthetic.predict(pil))
			except Exception:
				pass

		def safe_mean(xs: List[float]) -> Optional[float]:
			xs = [x for x in xs if x is not None and not math.isnan(x)]
			return float(np.mean(xs)) if xs else None

		fb = safe_mean(fb_scores)
		frg = safe_mean(frag_scores)
		face = safe_mean(face_scores)
		aest = safe_mean(aesthetic_scores)

		def map_to_scale(v: Optional[float]) -> Optional[float]:
			if v is None:
				return None
			return float(max(1.0, min(10.0, 1.0 + 9.0 * float(v))))

		fb10 = map_to_scale(fb)
		frg10 = map_to_scale(frg)
		face10 = face

		parts = []
		if fb10 is not None:
			parts.append((fb10, self.params.full_body_weight))
		elif frg10 is not None:
			parts.append((frg10, self.params.fragments_weight))
		elif face10 is not None:
			parts.append((face10, self.params.face_weight))
		else:
			parts.append((5.0, 0.1))

		body_score = float(np.average([v for v, w in parts], weights=[w for v, w in parts]))

		conf = 5.0
		if full_body_detected:
			conf += 2.0
		if (len(profile.photo_urls) or 0) >= self.params.min_photos_for_high_conf:
			conf += 1.5
		if aest is not None:
			conf += (aest - 5.0) * 0.3
		conf = float(max(1.0, min(10.0, conf)))

		return ScoredProfile(
			source=profile.source,
			user_id=profile.user_id,
			profile_url=profile.profile_url,
			body_score_1_10=round(body_score, 2),
			confidence_1_10=round(conf, 2),
			full_body="yes" if full_body_detected else "no",
			waist_score=fb10 if fb10 is not None else frg10,
			hip_score=fb10 if fb10 is not None else frg10,
			shoulder_score=frg10,
			leg_score=frg10,
			wrist_score=frg10,
			hand_score=frg10,
			face_score=face10,
			notes=profile.notes,
		)
