# Web Scraping & Data Extraction — Books Dataset

**Sample / Concept Project by Saad Solutions**

![Cover](images/cover.png)

A Python web scraper that collects public book catalogue data from
[books.toscrape.com](https://books.toscrape.com/) — a public practice site
built specifically for scraping — cleans it, and delivers it as a tidy
CSV + Excel dataset with summary statistics and charts.

> This is an honest sample/concept project created to showcase the Guru
> service **"Web Scraping & Data Extraction"**. It is not client work and
> makes no claims about client results. The dataset in `data/` is real
> output from an actual limited run of this scraper (first 5 catalogue
> pages), not fabricated data.

## What it demonstrates

- Polite, ethical scraping of a public website with pagination
- Extracting structured fields from listing pages **and** product detail pages
- Data cleaning: prices converted to numbers, rating words (`One`–`Five`)
  converted to integers 1–5, duplicates removed
- Client-ready deliverables: CSV, formatted Excel workbook, summary stats,
  and charts
- Offline unit tests using saved HTML fixtures (no network needed)

## Features

- **Pagination support** — scrape any number of catalogue pages (`--pages`)
- **Polite rate limiting** — configurable delay between requests (`--delay`,
  default 0.6s) and an identifiable User-Agent
- **Fields per book:** title, price (GBP, float), availability, rating
  (1–5), category, product URL
- **Category enrichment** — category is read from each product page
  breadcrumb (use `--no-details` for a faster listing-only run)
- **Deduplication** by product URL
- **Summary statistics** — count, average/min/max price, rating
  distribution, category counts (printed, saved to `data/summary.json`,
  and included as a Summary sheet in the Excel file)
- **Formatted Excel output** — styled header, filters, frozen header row,
  currency formatting, sensible column widths

## Tech stack

Python 3 · requests · BeautifulSoup · openpyxl · matplotlib · Pillow · pytest

## How to run

```bash
pip install -r requirements.txt
python main.py --pages 5
```

Useful options:

```bash
python main.py --pages 2 --delay 1.0      # fewer pages, slower requests
python main.py --pages 5 --no-details     # listing pages only (no category)
python scripts/generate_images.py         # regenerate cover/chart/preview
python -m pytest tests/ -q                # offline tests
```

## Outputs

| File | Description |
|---|---|
| `data/books.csv` | Clean dataset, one row per book |
| `data/books.xlsx` | Same data as a formatted Excel workbook (+ Summary sheet) |
| `data/summary.json` | Summary statistics from the run |
| `images/chart-insights.png` | Rating distribution, price histogram, avg price by rating |
| `images/dataset-preview.png` | Preview of the first 10 dataset rows |
| `images/cover.png` | Project cover image |

## Results from the actual sample run

Scraped the first **5 catalogue pages** (20 books per page, with category
from each product page):

- **Books collected:** 100 (after deduplication)
- **Average price:** £34.56
- **Price range:** £10.16 – £58.11
- **Rating distribution:** 1★: 22 · 2★: 19 · 3★: 22 · 4★: 18 · 5★: 19
- **Most common categories:** Sequential Art (14), Nonfiction (12),
  Default (9), Poetry (7), Fiction (5), Food and Drink (5)

Note: a few category labels (for example "Default" and "Add a comment")
are the site's own category names and are reproduced exactly as published
on the source site.

![Chart insights](images/chart-insights.png)

![Dataset preview](images/dataset-preview.png)

## Folder structure

```
.
├── main.py                     # CLI entry point (--pages, --delay, ...)
├── src/
│   └── scraper.py              # fetching, parsing, cleaning, CSV/Excel writers
├── scripts/
│   └── generate_images.py      # cover, chart and dataset-preview images
├── tests/
│   ├── test_scraper.py         # offline pytest tests
│   └── fixtures/               # trimmed HTML fixtures from the public site
├── data/
│   ├── books.csv
│   ├── books.xlsx
│   └── summary.json
├── images/
│   ├── cover.png
│   ├── chart-insights.png
│   └── dataset-preview.png
├── requirements.txt
└── README.md
```

## Ethical / public-data-only scope

This project only collects **publicly available data** from a site built
for scraping practice. The same scope applies to client work:

- Public pages only — **no login, paywall, or account access**
- **No CAPTCHA solving** and **no robots.txt bypass**
- Polite request rates with an identifiable User-Agent
- Data delivered in clean, usable formats (CSV / Excel)

If a source requires permission or has terms that restrict scraping, that
is discussed before any work begins.

## Contact

This sample showcases the Guru service **"Web Scraping & Data Extraction"**
by **Saad Solutions**. Need product, price, directory, or catalogue data
collected into a clean spreadsheet?

Contact via Guru: https://www.guru.com/freelancers/saad-solutions
