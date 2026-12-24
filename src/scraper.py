"""Ethical, public-data-only scraper for books.toscrape.com.

books.toscrape.com is a public practice site built for scraping.
This scraper only reads public catalogue pages: no login, no paywall,
no CAPTCHA solving, and no robots.txt bypass. Requests are rate-limited
and carry an identifiable User-Agent.
"""
from __future__ import annotations

import csv
import re
import time
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

BASE_URL = "https://books.toscrape.com/"
CATALOGUE_URL = urljoin(BASE_URL, "catalogue/page-{page}.html")
USER_AGENT = (
    "SaadSolutions-PortfolioScraper/1.0 "
    "(+https://www.guru.com/freelancers/saad-solutions; public-data demo)"
)
RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


@dataclass
class Book:
    title: str
    price_gbp: float
    availability: str
    rating: int
    category: str
    product_url: str


def clean_price(raw: str) -> float:
    """Convert a price string like '£51.77' to 51.77 (float)."""
    match = re.search(r"[0-9]+(?:\.[0-9]+)?", raw.replace(",", ""))
    if not match:
        raise ValueError(f"Could not parse price from {raw!r}")
    return round(float(match.group()), 2)


def rating_to_int(raw: str) -> int:
    """Convert a rating word ('One'..'Five') to an int 1-5."""
    word = raw.strip().title()
    if word not in RATING_WORDS:
        raise ValueError(f"Unknown rating word: {raw!r}")
    return RATING_WORDS[word]


def parse_listing_page(html: str, page_url: str) -> list[Book]:
    """Parse one catalogue listing page. Category is filled later
    from the product detail page (listing pages do not show it)."""
    soup = BeautifulSoup(html, "html.parser")
    books: list[Book] = []
    for card in soup.select("article.product_pod"):
        link = card.select_one("h3 a")
        if link is None:
            continue
        title = (link.get("title") or link.get_text(strip=True)).strip()
        product_url = urljoin(page_url, link.get("href", ""))
        price_el = card.select_one(".price_color")
        avail_el = card.select_one(".availability")
        rating_el = card.select_one("p.star-rating")
        rating_word = ""
        if rating_el is not None:
            classes = [c for c in rating_el.get("class", []) if c != "star-rating"]
            rating_word = classes[0] if classes else ""
        books.append(
            Book(
                title=title,
                price_gbp=clean_price(price_el.get_text(strip=True) if price_el else ""),
                availability=avail_el.get_text(" ", strip=True) if avail_el else "",
                rating=rating_to_int(rating_word),
                category="",
                product_url=product_url,
            )
        )
    return books


def parse_category(html: str) -> str:
    """Extract category from a product detail page breadcrumb."""
    soup = BeautifulSoup(html, "html.parser")
    crumbs = [li.get_text(" ", strip=True) for li in soup.select("ul.breadcrumb li")]
    # Breadcrumb shape: Home > Books > <Category> > <Title>
    if len(crumbs) >= 3:
        return crumbs[2]
    return ""


def dedupe(books: list[Book]) -> list[Book]:
    """Remove duplicates by product URL, preserving order."""
    seen: set[str] = set()
    unique: list[Book] = []
    for book in books:
        if book.product_url not in seen:
            seen.add(book.product_url)
            unique.append(book)
    return unique


def summarise(books: list[Book]) -> dict:
    ratings = Counter(b.rating for b in books)
    return {
        "count": len(books),
        "average_price_gbp": round(mean([b.price_gbp for b in books]), 2) if books else 0.0,
        "min_price_gbp": min((b.price_gbp for b in books), default=0.0),
        "max_price_gbp": max((b.price_gbp for b in books), default=0.0),
        "rating_distribution": {str(k): ratings.get(k, 0) for k in range(1, 6)},
        "categories": dict(Counter(b.category for b in books if b.category).most_common()),
    }


def fetch(session: requests.Session, url: str) -> str:
    response = session.get(url, timeout=20)
    response.raise_for_status()
    response.encoding = "utf-8"
    return response.text


def scrape(pages: int = 5, delay: float = 0.6, fetch_details: bool = True) -> list[Book]:
    """Scrape the first `pages` catalogue pages politely."""
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en"})
    all_books: list[Book] = []
    for page in range(1, pages + 1):
        url = CATALOGUE_URL.format(page=page)
        print(f"Fetching listing page {page}/{pages}: {url}")
        html = fetch(session, url)
        page_books = parse_listing_page(html, url)
        print(f"  parsed {len(page_books)} books")
        if fetch_details:
            for book in page_books:
                time.sleep(delay)
                try:
                    book.category = parse_category(fetch(session, book.product_url))
                except requests.RequestException as exc:
                    print(f"  warning: category fetch failed for {book.title!r}: {exc}")
                    book.category = ""
        all_books.extend(page_books)
        if page < pages:
            time.sleep(delay)
    return dedupe(all_books)


FIELDS = ["title", "price_gbp", "availability", "rating", "category", "product_url"]


def write_csv(books: list[Book], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for book in books:
            writer.writerow(asdict(book))


def write_xlsx(books: list[Book], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Books"
    header_fill = PatternFill("solid", fgColor="0B1F3A")
    header_font = Font(color="FFFFFF", bold=True)
    ws.append(FIELDS)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
    for book in books:
        ws.append([getattr(book, f) for f in FIELDS])
    widths = [52, 12, 16, 10, 20, 64]
    for i, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for row in ws.iter_rows(min_row=2, min_col=2, max_col=2):
        row[0].number_format = '"£"#,##0.00'
    # Summary sheet
    summary = summarise(books)
    ws2 = wb.create_sheet("Summary")
    ws2.append(["Metric", "Value"])
    for cell in ws2[1]:
        cell.fill = header_fill
        cell.font = header_font
    ws2.append(["Book count", summary["count"]])
    ws2.append(["Average price (GBP)", summary["average_price_gbp"]])
    ws2.append(["Min price (GBP)", summary["min_price_gbp"]])
    ws2.append(["Max price (GBP)", summary["max_price_gbp"]])
    for rating, count in summary["rating_distribution"].items():
        ws2.append([f"Rating {rating} count", count])
    ws2.column_dimensions["A"].width = 28
    ws2.column_dimensions["B"].width = 18
    wb.save(path)
