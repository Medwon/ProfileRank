from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
import numpy as np
import cv2
import mediapipe as mp


@dataclass
class PoseResult:
	full_body: bool
	torso_conf: float
	legs_conf: float
	arms_conf: float


class PoseDetector:
	def __init__(self):
		self._mp_pose = mp.solutions.pose
		self._pose = self._mp_pose.Pose(static_image_mode=True)

	def __del__(self):
		try:
			self._pose.close()
		except Exception:
			pass

	def infer(self, image_bgr: np.ndarray) -> PoseResult:
		image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
		res = self._pose.process(image_rgb)
		if not res.pose_landmarks:
			return PoseResult(False, 0.0, 0.0, 0.0)
		lm = res.pose_landmarks.landmark
		# Heuristic coverage: presence of key groups
		idx = self._mp_pose.PoseLandmark
		def vis(i):
			return 1.0 if lm[i].visibility > 0.5 else 0.0
		torso = np.mean([vis(idx.LEFT_SHOULDER), vis(idx.RIGHT_SHOULDER), vis(idx.LEFT_HIP), vis(idx.RIGHT_HIP)])
		legs = np.mean([vis(idx.LEFT_KNEE), vis(idx.RIGHT_KNEE), vis(idx.LEFT_ANKLE), vis(idx.RIGHT_ANKLE)])
		arms = np.mean([vis(idx.LEFT_ELBOW), vis(idx.RIGHT_ELBOW), vis(idx.LEFT_WRIST), vis(idx.RIGHT_WRIST)])
		full_body = torso > 0.5 and legs > 0.4 and arms > 0.4
		return PoseResult(full_body, float(torso), float(legs), float(arms))
