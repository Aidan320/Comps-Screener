# Project Context: Comparable Companies Screener

> Paste this whole file at the start of every AI session (Claude, ChatGPT, Gemini, etc.).
> Both partners use the same file. If something changes (a column name, a method name), update it here first, commit it, and tell your partner.

---

## 1. What we're building

A Python app for BTE 320 (pair-programming capstone) that:

1. Loads ~30 public companies from two CSV files and joins them on `ticker`.
2. Turns each row into a `Bank`, `TechCompany`, or `Industrial` object.
3. Values each company with the multiple that fits its sector:
   - Bank → Price / Book (P/B)
   - Tech → EV / Revenue
   - Industrial → EV / EBITDA
4. Ranks, filters, and looks up companies through a text menu.
5. Ends with a pandas report (summary stats, charts, exported CSV).

**Team:** Partner A = Aidan Lal · Partner B = Gus
**Presentation:** final exam date, 5 minutes max, pitch style.

---

## 2. Rules for any code (AI-generated or not)

We have to explain every line on the exams, so:

- **Only use what the course covers:**
  - Basics: variables, `if/elif/else`, `for`/`while` loops, functions, `try/except`, f-strings
  - Data structures: lists, tuples, dicts, sets
  - OOP: classes, `__init__`, `self`, class vs. instance attributes, encapsulation (private `__attributes` + getters/setters)
  - Magic methods: `__str__`, `__repr__`, `__lt__`, `__gt__`, `__eq__`, `__len__`, `__contains__`, `__iter__`, `__getitem__`, `__add__`
  - Inheritance, `super()`, abstract classes (`from abc import ABC, abstractmethod`), polymorphism
  - pandas: `read_csv`, `DataFrame`, `loc`/`iloc`, boolean filtering, sorting, `isna`/`fillna`/`dropna`, `drop_duplicates`, `describe`, `value_counts`, `mean`, `corr`, `apply`, joining two DataFrames, `plot`/`boxplot`, `to_csv`
- **Allowed imports only:** `abc`, `pandas`, `matplotlib`.
- **Not allowed:** external APIs, web scraping, web frameworks, machine learning, databases.
- **Avoid unless we both understand it:** `groupby`, `lambda`, `dataclasses`, nested list comprehensions, decorators other than `@abstractmethod`.
- **Style:** short functions, clear names, a comment above every non-obvious line.

---

## 3. File ownership

Only edit files you own. Need a change in your partner's file? Ask them or open a GitHub Issue.

| File | What it holds | Owner |
| --- | --- | --- |
| `company.py` | Abstract `Company` + 3 subclasses | Partner A |
| `screener.py` | Loading/validating CSVs + `Screener` class | Partner B |
| `main.py` | `run_menu(screener)`: the text menu | Both (take turns) |
| `app.ipynb` | Colab notebook that loads everything and runs the menu (the demo) | Partner A |
| `analysis.ipynb` | pandas report and charts | Partner B |
| `data/companies.csv`, `data/financials.csv` | Input data | Partner A |
| `README.md` | How to run it, design, who built what | Both |
| `PROJECT_CONTEXT.md` | This file | Both |

---

## 4. The contract (don't change without telling your partner)

### CSV columns

`data/companies.csv`
```
ticker,name,sector,price,shares_mm,revenue_growth_pct
```
- `sector` is exactly one of: `Bank`, `Tech`, `Industrial`
- `shares_mm` = shares outstanding in millions

`data/financials.csv`
```
ticker,revenue_mm,ebitda_mm,net_debt_mm,book_value_mm
```
- All dollar values in millions of USD
- Blanks are expected (banks have no EBITDA; tech/industrial don't need book value)
- Rows `BAD1`–`BAD3` are deliberately bad (negative price, `N/A` price, missing EBITDA) to test error handling. Note: pandas turns `N/A` into a blank (NaN) automatically, so `BAD2` is rejected as a missing price.

### Data sources
- All figures from stockanalysis.com, collected Dec 2, 2026. Full list with each company's source page and price date: `data/SOURCES.md`.
- Price, shares, EBITDA, net debt (debt − cash): each company's Statistics page. Price dates range Oct 23 – Nov 27, 2026 (some pages were cached).
- Bank book value = book value per share × shares outstanding.
- Revenue and revenue growth: TTM column of each company's Financials page.

### Classes (`company.py`)

```python
class Company(ABC):
    __init__(self, ticker, name, sector, price, shares, growth)
    get_price() / set_price(price)      # private __price, must be > 0
    market_cap() -> float               # price * shares
    enterprise_value(net_debt) -> float # market_cap + net_debt
    valuation_multiple() -> float       # @abstractmethod
    __lt__, __eq__ (by ticker), __str__

class Bank(Company):        Bank(ticker, name, price, shares, growth, book_value)
class TechCompany(Company): TechCompany(ticker, name, price, shares, growth, revenue, net_debt)
class Industrial(Company):  Industrial(ticker, name, price, shares, growth, ebitda, net_debt)
```
- Any invalid input raises `ValueError` with a message naming the ticker.

### Screener (`screener.py`)

```python
SECTOR_CLASSES = {"Bank": Bank, "Tech": TechCompany, "Industrial": Industrial}

load_companies(companies_path, financials_path) -> (Screener, skipped_list)

class Screener:
    __init__(self, companies)
    rank(highest_first=False) -> list
    by_sector(sector) -> list
    find(ticker) -> Company or None
    to_dataframe() -> pandas.DataFrame
    __len__, __contains__ (by ticker), __iter__
```

### Menu (`main.py`)

```
1) Rank all companies
2) Filter by sector
3) Look up a ticker
4) Export report to screen_results.csv
5) Quit
```
Invalid input → print a message and show the menu again (never crash).

---

## 5. How we work (Colab + GitHub)

**Where things live**
- `.py` files and CSVs → edited on **github.com** (pencil icon, or press `.` on the repo page for the browser editor).
- Notebooks → edited in **Colab**, saved with *File → Save a copy in GitHub*.
- Your own **scratch notebook** (in your Google Drive, not the repo) → where you try things out with the AI.

**Every Colab session starts with this cell** (gets the latest code):
```python
%cd /content
!rm -rf comps-screener
!git clone https://github.com/Aidan320/comps-screener.git
%cd /content/comps-screener
```
If you re-clone after already importing, do *Runtime → Restart session* and run it again.

**The loop**
1. Build and test one piece in your scratch notebook.
2. When it works, open the `.py` file on GitHub → pencil → paste → *Commit changes* → **"Create a new branch for this commit and start a pull request"**.
3. Partner reviews the *Files changed* tab and merges.
4. Re-run the setup cell (and restart) to get the merged code.

**Rules**
- Only the owner saves each notebook. *Save a copy in GitHub* overwrites the whole file, so the last save wins.
- Never edit `.py` files in Colab's file panel: those edits disappear when the session ends.
- Never paste a GitHub password or token into a notebook. The repo is public. Saving through Colab's menu handles login.

---

## 6. How to use AI on this project

- Ask for **one class or method at a time**, never the whole app.
- Run it immediately. Test with normal inputs **and** bad ones.
- When it breaks, paste the **full error message** plus the code.
- After it works, ask: "Explain this line by line like I'm studying for an exam" and "Give me 3 multiple-choice questions on this code."
- If the AI uses something not in Section 2, ask for a simpler version.

---

## 7. Status (update as you go)

- [ ] Repo set up, both partners can push
- [ ] Topic approved by professor
- [ ] `company.py` done + reviewed
- [ ] CSVs filled with real data + bad rows
- [ ] `screener.py` done + reviewed
- [ ] `main.py` menu works end to end
- [ ] `analysis.ipynb` done
- [ ] README finished
- [ ] Teach-back session done
- [ ] Pitch rehearsed (5 min)
