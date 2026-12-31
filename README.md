# Age Calculator

Calculate your **exact age in years, months, and days** from a date of birth —
accurately handling leap years and months of different lengths.

Two interfaces are included; they share the same calculation logic and always agree:

| Interface | File | How to run |
|---|---|---|
| CLI (interactive + one-shot) | `age_calculator.py` | `python age_calculator.py` |
| Web GUI (no server needed) | `index.html` | Open the file in any browser |

Standard library only for the CLI — nothing to install. Python 3.9+.

## Quick start

### Interactive CLI

```bash
python age_calculator.py
```

```
====================================================
  AGE CALCULATOR — exact years, months and days
====================================================
Enter dates as YYYY-MM-DD (e.g. 1990-05-15). Press Ctrl+C to quit.

Date of birth: 1990-05-15
Calculate age as of [blank = 2026-12-31]: 

Date of birth : 1990-05-15 (Tuesday)
As of         : 2026-12-31 (Thursday)

Exact age     : 36 year(s), 7 month(s), 16 day(s)
Total         : 439 months, 1911 week(s) + 2 day(s), 13379 day(s) in all
Next birthday : 2027-05-15 (in 135 day(s))
```

### One-shot CLI

```bash
python age_calculator.py 1990-05-15
python age_calculator.py 1990-05-15 --on 2026-12-31
python age_calculator.py --dob 15/05/1990 --on 2026-12-31
python age_calculator.py --help
```

## Validation

- **Future dates are rejected** — a date of birth after the reference date exits
  with an error (code `2`) and a clear message; interactive mode re-prompts.
- **Invalid calendar dates are rejected** — e.g. `2023-02-29` (2023 is not a
  leap year), `2024-02-30`, `2024-13-01`, `31/04/2020`.
- Accepted formats: `YYYY-MM-DD` (preferred), `DD/MM/YYYY`, `DD-MM-YYYY`,
  `YYYY/MM/DD`, `15 May 1990`, `May 15, 1990`.

## How the calculation works

The age is built up from the largest whole units that fit:

1. **Years** — largest whole years such that `birth + years ≤ as-of date`.
2. **Months** — largest additional whole months (0–11) that still fit.
3. **Days** — the remaining whole days.

Calendar addition clamps the day to the target month's length, so it stays
correct at month ends and in leap years:

- Born `2000-02-29` → turns 23 on `2023-02-28`, 24 on `2024-02-29`.
- Born `2023-01-31` → 1 month old on `2023-02-28`, then 1 day on `2023-03-01`.
- `2023-03-01` → `2024-03-01` is exactly 366 days (includes 29 Feb 2024).

## Tests

```bash
python -m unittest -v
```

Covers exact birthdays, leap-day birthdays, month-end birthdays, year
boundaries, future-date rejection, and invalid-date parsing.
