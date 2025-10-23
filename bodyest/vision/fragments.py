from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
import numpy as np

from .pose import PoseResult


@dataclass
class FragmentScores:
	waist: Optional[float] = None
	hip: Optional[float] = None
	shoulder: Optional[float] = None
	leg: Optional[float] = None
	wrist: Optional[float] = None
	hand: Optional[float] = None


def estimate_from_pose(image: np.ndarray, pose: PoseResult) -> FragmentScores:
	# Placeholder: scale torso/arms/legs confidences to 1-10-like sub-scores (0-1 now)
	return FragmentScores(
		waist=pose.torso_conf,
		hip=pose.torso_conf,
		shoulder=pose.arms_conf,
		leg=pose.legs_conf,
		wrist=pose.arms_conf,
		hand=pose.arms_conf,
	)
