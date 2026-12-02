# main.py: the text menu for the Comps Screener.
# app.ipynb loads the data, then calls run_menu(screener).

VALID_SECTORS = {"Bank", "Tech", "Industrial"}   # a set: fast "in" checks, no duplicates


def print_companies(companies):
    """Print a numbered list of companies, one per line."""
    if len(companies) == 0:
        print("  (no companies)")
        return
    rank = 1
    for company in companies:
        print(f"  {rank:>2}. {company}")      # uses Company.__str__
        rank = rank + 1


def show_all_by_sector(screener):
    """Option 1: rank companies inside each sector, cheapest first.

    We rank within a sector because the multiples are different
    (P/B for banks, EV/Revenue for tech, EV/EBITDA for industrials),
    so comparing a bank's 1.2x to a tech company's 8.0x would be meaningless.
    """
    for sector in sorted(VALID_SECTORS):
        print(f"\n{sector} (cheapest first):")
        print_companies(sorted(screener.by_sector(sector)))   # sorted() uses __lt__


def show_one_sector(screener):
    """Option 2: ask for a sector and show it ranked."""
    choice = input("Sector (Bank / Tech / Industrial): ").strip().capitalize()
    if choice not in VALID_SECTORS:
        print(f"'{choice}' is not a sector. Try Bank, Tech, or Industrial.")
        return
    companies = sorted(screener.by_sector(choice))
    print(f"\n{choice}, cheapest to most expensive:")
    print_companies(companies)


def look_up_ticker(screener):
    """Option 3: find one company by its ticker."""
    ticker = input("Ticker (e.g. JPM): ").strip().upper()
    if ticker == "":
        print("No ticker entered.")
        return
    if ticker not in screener:                  # uses Screener.__contains__
        print(f"{ticker} is not in the screener.")
        return
    company = screener.find(ticker)
    print(f"\n{company}")
    print(f"  Price:      ${company.get_price():,.2f}")
    print(f"  Market cap: ${company.market_cap():,.0f} million")
    print(f"  Growth:     {company.growth:.1f}%")


def export_report(screener):
    """Option 4: save every company to a CSV file."""
    file_name = "screen_results.csv"
    try:
        screener.to_dataframe().round(2).to_csv(file_name, index=False)
        print(f"Saved {len(screener)} companies to {file_name}")
    except OSError as error:
        print("Could not save the file:", error)


def run_menu(screener):
    """Show the menu until the user chooses Quit. Bad input never crashes it."""
    print(f"Comps Screener: {len(screener)} companies loaded")   # uses Screener.__len__

    while True:
        print("\n1) Rank all companies (by sector)")
        print("2) Filter by sector")
        print("3) Look up a ticker")
        print("4) Export report to screen_results.csv")
        print("5) Quit")
        choice = input("Choose 1-5: ").strip()

        if choice == "1":
            show_all_by_sector(screener)
        elif choice == "2":
            show_one_sector(screener)
        elif choice == "3":
            look_up_ticker(screener)
        elif choice == "4":
            export_report(screener)
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print(f"'{choice}' is not an option. Please enter a number from 1 to 5.")
