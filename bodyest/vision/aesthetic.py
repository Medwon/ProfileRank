from __future__ import annotations

from typing import Optional
import torch
import torch.nn as nn
import torchvision.transforms as T
from PIL import Image
import numpy as np
import open_clip


class AestheticPredictor(nn.Module):
	def __init__(self, device: str | None = None):
		super().__init__()
		self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
		self.model, _, self.preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
		self.model = self.model.to(self.device).eval()
		# Simple linear head baseline (random-init for stub); in production, load open aesthetic head weights
		self.head = nn.Linear(self.model.text_projection.shape[1], 1, bias=True).to(self.device)
		for p in self.head.parameters():
			nn.init.normal_(p, std=0.02)

	@torch.no_grad()
	def predict(self, image_pil: Image.Image) -> float:
		img = self.preprocess(image_pil).unsqueeze(0).to(self.device)
		feat = self.model.encode_image(img)
		feat = feat / feat.norm(dim=-1, keepdim=True)
		score = self.head(feat).squeeze().item()
		# Map roughly to 0-10
		return float(5.0 + 2.0 * score)
