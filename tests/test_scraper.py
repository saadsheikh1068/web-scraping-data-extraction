"""Offline tests using saved HTML fixtures (no network)."""
from pathlib import Path

import pytest

from src.scraper import (
    Book, clean_price, dedupe, parse_category, parse_listing_page,
    rating_to_int, summarise,
)

FIXTURES = Path(__file__).parent / "fixtures"
PAGE_URL = "https://books.toscrape.com/catalogue/page-1.html"


def test_clean_price():
    assert clean_price("£51.77") == 51.77
    assert clean_price("Â£51.77") == 51.77
    assert clean_price(" £1,299.00 ") == 1299.0
    with pytest.raises(ValueError):
        clean_price("free")


def test_rating_to_int():
    assert [rating_to_int(w) for w in ["One", "Two", "Three", "Four", "Five"]] == [1, 2, 3, 4, 5]
    with pytest.raises(ValueError):
        rating_to_int("Six")


def test_parse_listing_fixture():
    html = (FIXTURES / "listing_page.html").read_text(encoding="utf-8")
    books = parse_listing_page(html, PAGE_URL)
    assert len(books) == 2
    first = books[0]
    assert first.title == "A Light in the Attic"
    assert first.price_gbp == 51.77
    assert first.rating == 3
    assert first.availability == "In stock"
    assert first.product_url == "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
    assert books[1].title == "Tipping the Velvet"
    assert books[1].rating == 1


def test_parse_category_fixture():
    html = (FIXTURES / "detail_page.html").read_text(encoding="utf-8")
    assert parse_category(html) == "Poetry"


def test_dedupe_and_summary():
    a = Book("A", 10.0, "In stock", 5, "Fiction", "https://example.com/a")
    b = Book("B", 20.0, "In stock", 3, "Poetry", "https://example.com/b")
    dup = Book("A again", 10.0, "In stock", 5, "Fiction", "https://example.com/a")
    unique = dedupe([a, b, dup])
    assert [x.title for x in unique] == ["A", "B"]
    summary = summarise(unique)
    assert summary["count"] == 2
    assert summary["average_price_gbp"] == 15.0
    assert summary["rating_distribution"] == {"1": 0, "2": 0, "3": 1, "4": 0, "5": 1}
