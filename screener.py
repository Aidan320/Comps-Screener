import pandas as pd
from company import Bank, TechCompany, Industrial

SECTOR_CLASSES = {
    "Bank": Bank,
    "Tech": TechCompany,
    "Industrial": Industrial
}


class Screener:

    def __init__(self, companies):
        self.companies = companies

    def __len__(self):
        return len(self.companies)

    def __iter__(self):
        return iter(self.companies)

    def __contains__(self, ticker):
        return self.find(ticker) is not None

    def find(self, ticker):
        ticker = ticker.strip().upper()

        for company in self.companies:
            if company.ticker == ticker:
                return company

        return None

    def by_sector(self, sector):
        results = []

        for company in self.companies:
            if company.sector.lower() == sector.strip().lower():
                results.append(company)

        return results

    def rank(self, highest_first=False, sector=None):
        # Multiples are only comparable within one sector, so rank one sector if given.
        # Company.__lt__ handles valuation comparisons.
        if sector is None:
            companies = self.companies
        else:
            companies = self.by_sector(sector)
        return sorted(companies, reverse=highest_first)

    def to_dataframe(self):
        rows = []

        for company in self.companies:
            row = {
                "ticker": company.ticker,
                "name": company.name,
                "sector": company.sector,
                "price": company.get_price(),
                "market_cap_mm": company.market_cap(),
                "revenue_growth_pct": company.growth,
                "multiple_type": company.multiple_name,
                "valuation_multiple": company.valuation_multiple()
            }

            rows.append(row)

        columns = [
            "ticker",
            "name",
            "sector",
            "price",
            "market_cap_mm",
            "revenue_growth_pct",
            "multiple_type",
            "valuation_multiple"
        ]

        return pd.DataFrame(rows, columns=columns)

def load_companies(companies_path, financials_path):

    companies_df = pd.read_csv(companies_path)
    financials_df = pd.read_csv(financials_path)

    # Merge both datasets using their shared ticker column
    merged = pd.merge(
        companies_df,
        financials_df,
        on="ticker",
        how="left"
    )

    companies = []
    skipped = []

    for index, row in merged.iterrows():

        ticker = row["ticker"]
        name = row["name"]
        sector = row["sector"]
        price = row["price"]
        shares = row["shares_mm"]
        growth = row["revenue_growth_pct"]

        try:

            if sector not in SECTOR_CLASSES:
                raise ValueError(f"{ticker}: Invalid sector")

            company_class = SECTOR_CLASSES[sector]

            # Create the appropriate sector-specific object
            if sector == "Bank":
                company = company_class(
                    ticker, name, price, shares, growth,
                    row["book_value_mm"]
                )

            elif sector == "Tech":
                company = company_class(
                    ticker, name, price, shares, growth,
                    row["revenue_mm"],
                    row["net_debt_mm"]
                )

            elif sector == "Industrial":
                company = company_class(
                    ticker, name, price, shares, growth,
                    row["ebitda_mm"],
                    row["net_debt_mm"]
                )

            companies.append(company)

        except ValueError as error:
            skipped.append(str(error))

    return Screener(companies), skipped
