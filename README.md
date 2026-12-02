# Comps Screener

BTE 320 pair project: a comparable companies screener in Python.

The app loads 30 large U.S. companies from CSV files, values each one with the multiple that fits its sector, ranks them, and ends with a pandas report.

| Sector | Multiple | Formula |
| --- | --- | --- |
| Bank | P/B | Market cap / book value |
| Tech | EV/Revenue | (Market cap + net debt) / revenue |
| Industrial | EV/EBITDA | (Market cap + net debt) / EBITDA |

## How to run it (Google Colab)

1. Open `app.ipynb` in Colab: *File → Open notebook → GitHub* → paste this repo's URL.
2. Run the setup cell (it clones this repo so the `.py` files and data are available).
3. Run the remaining cells to load the companies and start the menu.

## Files

| File | What it holds |
| --- | --- |
| `company.py` | Abstract `Company` class + `Bank`, `TechCompany`, `Industrial` subclasses |
| `screener.py` | Loads and validates the CSVs; `Screener` class |
| `main.py` | Text menu |
| `app.ipynb` | Demo notebook that runs the app |
| `analysis.ipynb` | pandas report and charts |
| `data/` | Input CSVs and `SOURCES.md` |
| `PROJECT_CONTEXT.md` | Project contract and workflow for the team |

## Data

All figures come from [stockanalysis.com](https://stockanalysis.com) and were collected on Dec 2, 2026. See [`data/SOURCES.md`](data/SOURCES.md) for each company's source page and price date.

- **Prices:** last close shown on each company's Statistics page. Dates range from Oct 23 to Nov 27, 2026, because some pages were cached.
- **Shares, EBITDA, net debt:** Statistics page. Net debt = total debt − cash, so a negative value means the company holds more cash than debt.
- **Bank book value:** book value per share × shares outstanding.
- **Revenue and revenue growth:** trailing-twelve-month (TTM) column of each company's Financials page.
- **Units:** all dollar values are in millions of USD.
- **Test rows:** `BAD1`–`BAD3` are deliberately broken rows that check the error handling.

## Team

- Aidan Lal
- Gus
