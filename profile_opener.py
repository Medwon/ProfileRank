from __future__ import annotations

import argparse
import webbrowser
import pandas as pd


def parse_args() -> argparse.Namespace:
	p = argparse.ArgumentParser(description="Open top profiles by score and confidence")
	p.add_argument("--xlsx", required=True, help="Путь к Excel")
	p.add_argument("--top", type=int, default=20)
	return p.parse_args()


def main() -> None:
	args = parse_args()
	df = pd.read_excel(args.xlsx, sheet_name="Отобранные")
	df = df.sort_values(["body_score_1_10", "confidence_1_10"], ascending=[False, False])
	for url in df["profile_url"].head(args.top).dropna().tolist():
		webbrowser.open_new_tab(str(url))


if __name__ == "__main__":
	main()
