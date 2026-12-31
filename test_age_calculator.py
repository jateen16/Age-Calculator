"""Tests for age_calculator. Run: python -m unittest -v"""

import unittest
from datetime import date

from age_calculator import add_months, calculate_age, parse_date


class TestCalculateAge(unittest.TestCase):
    def age(self, birth, on):
        r = calculate_age(birth, on)
        return (r.years, r.months, r.days)

    def test_simple(self):
        self.assertEqual(self.age(date(1990, 5, 15), date(2026, 12, 31)), (36, 7, 16))

    def test_exact_birthday(self):
        self.assertEqual(self.age(date(2000, 6, 1), date(2026, 6, 1)), (26, 0, 0))

    def test_born_today(self):
        self.assertEqual(self.age(date(2026, 12, 31), date(2026, 12, 31)), (0, 0, 0))

    def test_day_before_birthday(self):
        self.assertEqual(self.age(date(2000, 6, 2), date(2026, 6, 1)), (25, 11, 30))

    def test_leap_day_birthday_in_non_leap_year(self):
        # Born 29 Feb 2000 -> turns 23 on 28 Feb 2023 (clamped), 22y 11m 30d the day before.
        self.assertEqual(self.age(date(2000, 2, 29), date(2023, 2, 28)), (23, 0, 0))
        self.assertEqual(self.age(date(2000, 2, 29), date(2024, 2, 29)), (24, 0, 0))

    def test_leap_year_span_total_days(self):
        # 2023-03-01 -> 2024-03-01 includes 29 Feb 2024.
        r = calculate_age(date(2023, 3, 1), date(2024, 3, 1))
        self.assertEqual((r.years, r.months, r.days), (1, 0, 0))
        self.assertEqual(r.total_days, 366)

    def test_month_end_birthday(self):
        # Born Jan 31: one clamped month later is Feb 28 in a non-leap year.
        self.assertEqual(self.age(date(2023, 1, 31), date(2023, 2, 28)), (0, 1, 0))
        self.assertEqual(self.age(date(2023, 1, 31), date(2023, 3, 1)), (0, 1, 1))
        self.assertEqual(self.age(date(2023, 1, 31), date(2023, 3, 31)), (0, 2, 0))

    def test_crosses_year_boundary(self):
        self.assertEqual(self.age(date(2020, 12, 25), date(2021, 1, 1)), (0, 0, 7))

    def test_future_date_rejected(self):
        with self.assertRaises(ValueError):
            calculate_age(date(2030, 1, 1), date(2026, 12, 31))

    def test_next_birthday(self):
        r = calculate_age(date(1990, 5, 15), date(2026, 12, 31))
        self.assertEqual(r.next_birthday(), date(2027, 5, 15))
        r = calculate_age(date(1990, 5, 15), date(2026, 5, 15))
        self.assertEqual(r.next_birthday(), date(2026, 5, 15))


class TestParseDate(unittest.TestCase):
    def test_iso(self):
        self.assertEqual(parse_date("1990-05-15"), date(1990, 5, 15))

    def test_other_formats(self):
        self.assertEqual(parse_date("15/05/1990"), date(1990, 5, 15))
        self.assertEqual(parse_date("May 15, 1990"), date(1990, 5, 15))

    def test_invalid_calendar_dates_rejected(self):
        for bad in ("2023-02-29", "2024-02-30", "2024-13-01", "31/04/2020", "hello", ""):
            with self.assertRaises(ValueError, msg=bad):
                parse_date(bad)

    def test_leap_day_valid_in_leap_year(self):
        self.assertEqual(parse_date("2024-02-29"), date(2024, 2, 29))


class TestAddMonths(unittest.TestCase):
    def test_clamping(self):
        self.assertEqual(add_months(date(2023, 1, 31), 1), date(2023, 2, 28))
        self.assertEqual(add_months(date(2024, 1, 31), 1), date(2024, 2, 29))


if __name__ == "__main__":
    unittest.main()
