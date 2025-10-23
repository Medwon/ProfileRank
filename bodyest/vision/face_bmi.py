from __future__ import annotations

from typing import Optional
import numpy as np
import cv2


class FaceBMI:
	def __init__(self):
		pass

	def estimate(self, image_bgr: np.ndarray) -> Optional[float]:
		# Stub: use face size ratio heuristic as placeholder
		gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
		face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
		faces = face_cascade.detectMultiScale(gray, 1.2, 5)
		if len(faces) == 0:
			return None
		h, w = image_bgr.shape[:2]
		areas = [(fw*fh)/(w*h) for (x, y, fw, fh) in faces]
		r = float(min(0.2, max(0.02, np.mean(areas))))
		# Map area ratio to 1..10 arbitrarily
		bmi = 1.0 + 9.0 * ((r - 0.02) / (0.18))
		return float(max(1.0, min(10.0, bmi)))
