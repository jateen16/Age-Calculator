#!/usr/bin/env python3
"""
Age Calculator
--------------
Calculate exact age in years, months, and days from a date of birth.

Handles leap years and variable month lengths correctly, and validates
input (future dates and invalid calendar dates such as 2023-02-29
or 2024-02-30 are rejected).

Usage:
    # Interactive mode (prompted)
    python age_calculator.py

    # One-shot mode
    python age_calculator.py 1990-05-15
    python age_calculator.py 1990-05-15 --on 2026-12-31
    python age_calculator.py --dob 15/05/1990 --on 2026-12-31

Standard library only — nothing to install.
"""

from __future__ import annotations

import argparse
import calendar
import sys
from dataclasses import dataclass
from datetime import date, datetime


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------

def add_months(d: date, months: int) -> date:
    """Return `d` shifted by `months` calendar months.

    The day is clamped to the last valid day of the target month,
    e.g. 2023-01-31 + 1 month -> 2023-02-28.
    """
    month_index = (d.year * 12 + (d.month - 1)) + months
    year, month_zero = divmod(month_index, 12)
    month = month_zero + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(d.day, last_day))


def add_years(d: date, years: int) -> date:
    """Return `d` shifted by `years` calendar years.

    Feb 29 birthdays fall on Feb 28 in non-leap years
    (via the same clamping as add_months).
    """
    return add_months(d, years * 12)


@dataclass(frozen=True)
class AgeResult:
    years: int
    months: int          # 0-11, remainder after whole years
    days: int            # remainder after whole years + months
    total_days: int
    total_months: int    # whole years*12 + months
    as_of: date
    birth: date

    def next_birthday(self) -> date:
        """Next anniversary on/after `as_of` (today if today is the birthday)."""
        candidate = add_years(self.birth, self.as_of.year - self.birth.year)
        if candidate < self.as_of:
            candidate = add_years(self.birth, self.as_of.year - self.birth.year + 1)
        return candidate

    def __str__(self) -> str:
        return f"{self.years} year(s), {self.months} month(s), {self.days} day(s)"


def calculate_age(birth: date, on: date | None = None) -> AgeResult:
    """Exact age of a person born on `birth`, as of `on` (default: today).

    Algorithm: take the largest whole years, then the largest whole
    months (both via clamped calendar addition), then the remaining
    days. This is accurate across leap years and months of different
    lengths, including month-end birthdays (e.g. born Jan 31).

    Raises ValueError if `birth` is after `on`.
    """
    if on is None:
        on = date.today()
    if birth > on:
        raise ValueError(
            f"Date of birth ({birth.isoformat()}) is in the future "
            f"relative to the reference date ({on.isoformat()})."
        )

    years = on.year - birth.year
    while years > 0 and add_years(birth, years) > on:
        years -= 1
    after_years = add_years(birth, years)

    months = 0
    while months < 11 and add_months(after_years, months + 1) <= on:
        months += 1
    after_months = add_months(after_years, months)

    days = (on - after_months).days

    return AgeResult(
        years=years,
        months=months,
        days=days,
        total_days=(on - birth).days,
        total_months=years * 12 + months,
        as_of=on,
        birth=birth,
    )


# ---------------------------------------------------------------------------
# Parsing / validation
# ---------------------------------------------------------------------------

DATE_FORMATS = (
    "%Y-%m-%d",   # 1990-05-15  (preferred, unambiguous)
    "%d/%m/%Y",   # 15/05/1990
    "%d-%m-%Y",   # 15-05-1990
    "%Y/%m/%d",   # 1990/05/15
    "%d %B %Y",   # 15 May 1990
    "%B %d, %Y",  # May 15, 1990
)


def parse_date(text: str, *, label: str = "date") -> date:
    """Parse a date string, rejecting invalid calendar entries.

    Raises ValueError with a human-readable message for anything that
    is not a real calendar date (e.g. 2023-02-29, 2024-13-01, 31/04/2020).
    """
    cleaned = text.strip()
    if not cleaned:
        raise ValueError(f"Please enter a {label}.")

    # Fast path: strict ISO format.
    try:
        return date.fromisoformat(cleaned)
    except ValueError:
        pass

    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, fmt).date()
        except ValueError:
            continue

    raise ValueError(
        f"'{text}' is not a valid calendar date. "
        "Use YYYY-MM-DD (e.g. 1990-05-15)."
    )


# ---------------------------------------------------------------------------
# Display
# ---------------------------------------------------------------------------

def format_result(result: AgeResult) -> str:
    nxt = result.next_birthday()
    days_to_next = (nxt - result.as_of).days
    weeks, extra_days = divmod(result.total_days, 7)
    lines = [
        f"Date of birth : {result.birth.isoformat()} ({result.birth.strftime('%A')})",
        f"As of         : {result.as_of.isoformat()} ({result.as_of.strftime('%A')})",
        "",
        f"Exact age     : {result}",
        f"Total         : {result.total_months} month(s), "
        f"{weeks} week(s) + {extra_days} day(s), {result.total_days} day(s) in all",
        f"Next birthday : {nxt.isoformat()} "
        + ("(today!)" if days_to_next == 0 else f"(in {days_to_next} day(s))"),
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _prompt_date(prompt: str, *, label: str, allow_blank_default: date | None = None) -> date:
    suffix = f" [blank = {allow_blank_default.isoformat()}]" if allow_blank_default else ""
    while True:
        raw = input(f"{prompt}{suffix}: ").strip()
        if not raw and allow_blank_default is not None:
            return allow_blank_default
        try:
            return parse_date(raw, label=label)
        except ValueError as exc:
            print(f"Invalid input: {exc} Please try again.")


def interactive() -> int:
    print("=" * 52)
    print("  AGE CALCULATOR — exact years, months and days")
    print("=" * 52)
    print("Enter dates as YYYY-MM-DD (e.g. 1990-05-15). Press Ctrl+C to quit.\n")

    while True:
        try:
            birth = _prompt_date("Date of birth", label="date of birth")
            on = _prompt_date(
                "Calculate age as of", label="reference date",
                allow_blank_default=date.today(),
            )
            try:
                result = calculate_age(birth, on)
            except ValueError as exc:
                print(f"\nError: {exc}\n")
                # Loop back and ask again rather than crashing.
                continue
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            return 0

        print()
        print(format_result(result))
        print()

        again = input("Calculate another age? [y/N]: ").strip().lower()
        if again not in ("y", "yes"):
            print("Goodbye!")
            return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Calculate exact age in years, months and days.",
    )
    parser.add_argument(
        "dob", nargs="?", help="date of birth, e.g. 1990-05-15 (omit for interactive mode)",
    )
    parser.add_argument(
        "--dob", dest="dob_option", default=None,
        help="date of birth as an option (alternative to the positional argument)",
    )
    parser.add_argument(
        "--on", dest="on", default=None,
        help="reference date to calculate age as of (default: today), e.g. 2026-12-31",
    )
    args = parser.parse_args(argv)

    dob_text = args.dob_option or args.dob
    if dob_text is None and args.on is None:
        return interactive()
    if dob_text is None:
        parser.error("a date of birth is required (positional argument or --dob)")

    try:
        birth = parse_date(dob_text, label="date of birth")
        on = parse_date(args.on, label="reference date") if args.on else date.today()
        result = calculate_age(birth, on)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    print(format_result(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
