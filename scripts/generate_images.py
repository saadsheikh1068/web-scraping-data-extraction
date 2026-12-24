"""Generate cover, chart and dataset-preview images from data/books.csv.

Run after scraping:  python scripts/generate_images.py
"""
from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
NAVY = "#0B1F3A"
GOLD = "#C9A227"
TEAL = "#1B7F79"


def font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def load_rows() -> list[dict]:
    with (ROOT / "data" / "books.csv").open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def cover(rows: list[dict]) -> None:
    img = Image.new("RGB", (1600, 1200), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1600, 18], fill=GOLD)
    d.rectangle([90, 110, 190, 122], fill=GOLD)
    d.text((90, 150), "WEB SCRAPING &", font=font(92, True), fill="white")
    d.text((90, 260), "DATA EXTRACTION", font=font(92, True), fill=GOLD)
    d.text((90, 400), "Python scraper for books.toscrape.com", font=font(44), fill="#D7E3F4")
    d.text((90, 465), "Clean CSV + Excel dataset  •  Charts  •  Tests", font=font(38), fill="#D7E3F4")
    avg = mean(float(r["price_gbp"]) for r in rows)
    stats = [(f"{len(rows)}", "books scraped\n(5 pages)"), (f"£{avg:.2f}", "average price"), ("6", "clean fields\nper book")]
    x = 90
    for value, label in stats:
        d.rounded_rectangle([x, 620, x + 420, 850], radius=24, fill="#12294D", outline=GOLD, width=3)
        d.text((x + 36, 650), value, font=font(76, True), fill=GOLD)
        d.multiline_text((x + 36, 745), label, font=font(32), fill="white", spacing=6)
        x += 470
    d.text((90, 950), "Saad Solutions", font=font(54, True), fill="white")
    d.text((90, 1025), "Sample / Concept Project  •  Public data only", font=font(36), fill=GOLD)
    d.rectangle([0, 1182, 1600, 1200], fill=GOLD)
    img.save(ROOT / "images" / "cover.png")


def chart(rows: list[dict]) -> None:
    ratings = Counter(int(r["rating"]) for r in rows)
    prices = [float(r["price_gbp"]) for r in rows]
    by_rating = defaultdict(list)
    for r in rows:
        by_rating[int(r["rating"])].append(float(r["price_gbp"]))
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.2))
    fig.patch.set_facecolor("white")
    axes[0].bar([str(k) for k in range(1, 6)], [ratings.get(k, 0) for k in range(1, 6)], color=NAVY, edgecolor=GOLD)
    axes[0].set_title("Rating distribution", fontsize=13, fontweight="bold")
    axes[0].set_xlabel("Star rating"); axes[0].set_ylabel("Books")
    axes[1].hist(prices, bins=12, color=TEAL, edgecolor="white")
    axes[1].axvline(mean(prices), color=GOLD, linewidth=2.5, label=f"Average £{mean(prices):.2f}")
    axes[1].set_title("Price distribution (GBP)", fontsize=13, fontweight="bold")
    axes[1].set_xlabel("Price (£)"); axes[1].set_ylabel("Books"); axes[1].legend()
    axes[2].bar([str(k) for k in range(1, 6)], [mean(by_rating[k]) if by_rating[k] else 0 for k in range(1, 6)], color=GOLD, edgecolor=NAVY)
    axes[2].set_title("Average price by rating", fontsize=13, fontweight="bold")
    axes[2].set_xlabel("Star rating"); axes[2].set_ylabel("Avg price (£)")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.25)
    fig.suptitle(f"Books dataset insights — {len(rows)} books from books.toscrape.com (sample scrape)", fontsize=15, fontweight="bold", color=NAVY)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig(ROOT / "images" / "chart-insights.png", dpi=130)
    plt.close(fig)


def preview(rows: list[dict]) -> None:
    cols = ["title", "price_gbp", "availability", "rating", "category"]
    headers = ["Title", "Price (£)", "Availability", "Rating", "Category"]
    data = []
    for r in rows[:10]:
        title = r["title"] if len(r["title"]) <= 44 else r["title"][:41] + "..."
        data.append([title, f"{float(r['price_gbp']):.2f}", r["availability"], r["rating"], r["category"]])
    fig, ax = plt.subplots(figsize=(16, 6.4))
    ax.axis("off")
    ax.set_title(f"Dataset preview — first 10 of {len(rows)} rows (data/books.csv / books.xlsx)", fontsize=15, fontweight="bold", color=NAVY, pad=18)
    table = ax.table(cellText=data, colLabels=headers, colWidths=[0.46, 0.12, 0.16, 0.10, 0.16], loc="center", cellLoc="left")
    table.auto_set_font_size(False); table.set_fontsize(11); table.scale(1, 1.9)
    for (row, col), cell in table.get_celld().items():
        if row == 0:
            cell.set_facecolor(NAVY); cell.set_text_props(color="white", fontweight="bold")
        elif row % 2 == 0:
            cell.set_facecolor("#EEF3FA")
        cell.set_edgecolor("#C9D4E6")
    fig.tight_layout()
    fig.savefig(ROOT / "images" / "dataset-preview.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    rows = load_rows()
    (ROOT / "images").mkdir(exist_ok=True)
    cover(rows); chart(rows); preview(rows)
    print(f"Generated images from {len(rows)} rows")
