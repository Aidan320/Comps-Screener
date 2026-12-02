from abc import ABC, abstractmethod


def check_positive(ticker, label, value):
    """Turn value into a float and make sure it is greater than 0.

    Raises ValueError (naming the ticker) if value is text, missing, zero, or negative.
    """
    # float() fails on text like "N/A", so we catch that and raise a clearer message
    try:
        value = float(value)
    except (ValueError, TypeError):
        raise ValueError(f"{ticker}: {label} must be a number, got {value!r}")

    # "not value > 0" catches negatives, zero, AND missing values (NaN),
    # because any comparison with NaN is False
    if not value > 0:
        raise ValueError(f"{ticker}: {label} must be positive, got {value}")
    return value


def check_number(ticker, label, value):
    """Turn value into a float. It can be negative, but not text or missing.

    Used for things like net debt and growth, which can be below zero.
    """
    try:
        value = float(value)
    except (ValueError, TypeError):
        raise ValueError(f"{ticker}: {label} must be a number, got {value!r}")

    # A missing value from pandas (NaN) is the only number that is
    # not equal to itself, so this line catches blank cells
    if value != value:
        raise ValueError(f"{ticker}: {label} is missing")
    return value


class Company(ABC):
    """Abstract parent class. Every company has these attributes and methods,
    but each sector decides how to calculate its own valuation multiple."""

    # Class attribute: the name of the multiple. Each subclass overrides it.
    multiple_name = "Multiple"

    def __init__(self, ticker, name, sector, price, shares, growth):
        self.ticker = ticker
        self.name = name
        self.sector = sector
        self.__price = None              # private: only changed through set_price()
        self.set_price(price)
        self.shares = check_positive(ticker, "shares", shares)   # in millions
        self.growth = check_number(ticker, "growth", growth)      # revenue growth in %, can be negative

    # ----- getter and setter for the private price -----
    def get_price(self):
        return self.__price

    def set_price(self, price):
        self.__price = check_positive(self.ticker, "price", price)

    # ----- shared calculations (same for every sector) -----
    def market_cap(self):
        # price ($) x shares (millions) = market cap in $ millions
        return self.__price * self.shares

    def enterprise_value(self, net_debt):
        # EV = market cap + net debt (both in $ millions)
        return self.market_cap() + net_debt

    # ----- each subclass MUST define this (polymorphism) -----
    @abstractmethod
    def valuation_multiple(self):
        pass

    # ----- magic methods -----
    def __lt__(self, other):
        # lets us use < and sorted() to rank companies by their multiple
        return self.valuation_multiple() < other.valuation_multiple()

    def __eq__(self, other):
        # two companies are "equal" if they have the same ticker
        return self.ticker == other.ticker

    def __str__(self):
        return (f"{self.ticker} | {self.name} | {self.sector} | "
                f"{self.multiple_name}: {self.valuation_multiple():.2f}x")


class Bank(Company):
    """Banks are valued on Price / Book value."""

    multiple_name = "P/B"

    def __init__(self, ticker, name, price, shares, growth, book_value):
        # the parent sets up ticker, name, price, shares, growth;
        # sector is always "Bank" for this class
        super().__init__(ticker, name, "Bank", price, shares, growth)
        self.book_value = check_positive(ticker, "book value", book_value)  # $ millions

    def valuation_multiple(self):
        # P/B = market cap / book value
        return self.market_cap() / self.book_value


class TechCompany(Company):
    """Tech companies are valued on EV / Revenue (many have little or no profit yet)."""

    multiple_name = "EV/Revenue"

    def __init__(self, ticker, name, price, shares, growth, revenue, net_debt):
        super().__init__(ticker, name, "Tech", price, shares, growth)
        self.revenue = check_positive(ticker, "revenue", revenue)     # $ millions
        self.net_debt = check_number(ticker, "net debt", net_debt)    # $ millions, can be negative

    def valuation_multiple(self):
        # EV / Revenue
        return self.enterprise_value(self.net_debt) / self.revenue


class Industrial(Company):
    """Industrial companies are valued on EV / EBITDA."""

    multiple_name = "EV/EBITDA"

    def __init__(self, ticker, name, price, shares, growth, ebitda, net_debt):
        super().__init__(ticker, name, "Industrial", price, shares, growth)
        self.ebitda = check_positive(ticker, "EBITDA", ebitda)        # $ millions
        self.net_debt = check_number(ticker, "net debt", net_debt)    # $ millions, can be negative

    def valuation_multiple(self):
        # EV / EBITDA
        return self.enterprise_value(self.net_debt) / self.ebitda
