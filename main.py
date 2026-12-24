"""CLI entry point.

Examples:
    python main.py --pages 5
    python main.py --pages 2 --delay 1.0 --no-details
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.scraper import scrape, summarise, write_csv, write_xlsx


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape books.toscrape.com (public practice site).")
    parser.add_argument("--pages", type=int, default=5, help="Catalogue pages to scrape (default: 5)")
    parser.add_argument("--delay", type=float, default=0.6, help="Seconds between requests (default: 0.6)")
    parser.add_argument("--no-details", action="store_true", help="Skip product pages (category stays empty, faster)")
    parser.add_argument("--out-dir", default="data", help="Output directory (default: data)")
    args = parser.parse_args()

    books = scrape(pages=args.pages, delay=args.delay, fetch_details=not args.no_details)
    out = Path(args.out_dir)
    write_csv(books, out / "books.csv")
    write_xlsx(books, out / "books.xlsx")
    summary = summarise(books)
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Wrote {len(books)} rows to {out / 'books.csv'} and {out / 'books.xlsx'}")


if __name__ == "__main__":
    main()
