from __future__ import annotations

import argparse
from typing import List
from loguru import logger

from bodyest.types import Filters, SelectCriteria, Profile, ScoredProfile
from bodyest.collectors import VKCollector, TGCollector
from bodyest.scoring import BodyScorer
from bodyest.export import ExcelExporter


def parse_args() -> argparse.Namespace:
	p = argparse.ArgumentParser(description="BodyEst pipeline")
	p.add_argument("--sources", nargs="+", choices=["vk", "tg"], default=["vk", "tg"], help="Источники сбора")
	p.add_argument("--gender", choices=["m", "f", "any"], default="any")
	p.add_argument("--age_min", type=int, default=None)
	p.add_argument("--age_max", type=int, default=None)
	p.add_argument("--status", type=str, default="", help="CSV статусов (для VK)")
	p.add_argument("--country", type=str, default=None)
	p.add_argument("--region", type=str, default=None)
	p.add_argument("--limit", type=int, default=300)
	p.add_argument("--min_body", type=float, default=0)
	p.add_argument("--max_body", type=float, default=10)
	p.add_argument("--min_conf", type=float, default=0)
	p.add_argument("--out", type=str, default="data/output.xlsx")
	return p.parse_args()


def main() -> None:
	args = parse_args()
	filters = Filters(
		gender=args.gender,
		age_min=args.age_min,
		age_max=args.age_max,
		statuses=[s.strip() for s in args.status.split(",") if s.strip()],
		country=args.country,
		region=args.region,
		limit=args.limit,
	)
	collectors = []
	if "vk" in args.sources:
		collectors.append(VKCollector(filters))
	if "tg" in args.sources:
		collectors.append(TGCollector(filters))

	profiles: List[Profile] = []
	for c in collectors:
		logger.info(f"Collecting from {c.name}...")
		profiles.extend(list(c.fetch_profiles()))
	logger.info(f"Collected {len(profiles)} profiles")

	scorer = BodyScorer()
	scored: List[ScoredProfile] = []
	for p in profiles:
		try:
			sp = scorer.score_profile(p)
			scored.append(sp)
		except Exception as e:
			logger.warning(f"Score failed for {p.user_id}: {e}")

	crit = SelectCriteria(min_body=args.min_body, max_body=args.max_body, min_conf=args.min_conf)
	selected = [s for s in scored if crit.min_body <= s.body_score_1_10 <= crit.max_body and s.confidence_1_10 >= crit.min_conf]
	selected = sorted(selected, key=lambda x: (x.body_score_1_10, x.confidence_1_10), reverse=True)

	exporter = ExcelExporter(args.out)
	exporter.save(scored, selected)
	logger.info(f"Saved results to {args.out}")


if __name__ == "__main__":
	main()
