"""Monthly health challenges: a new shuffled order each month, same for everyone.

Usage: python daily_health_challenge.py          (this month)
       python daily_health_challenge.py 2027-02  (another month)
"""
import calendar
import hashlib
import sys
import urllib.request
from datetime import date
from pathlib import Path

LIST_URL = "https://raw.githubusercontent.com/jbaileyi/Wellness-Calendar/refs/heads/main/challenges.txt"


def load_list():
    text = None
    if LIST_URL:
        try:
            with urllib.request.urlopen(LIST_URL, timeout=10) as reply:
                text = reply.read().decode("utf-8-sig")
        except (OSError, ValueError):
            print("Could not reach GitHub. Using the local list, which may be out of date.")
    if text is None:
        text = Path(__file__).with_name("challenges.txt").read_text(encoding="utf-8-sig")
    return [line.strip() for line in text.splitlines() if line.strip()]


def month_order(items, year, month):
    """Shuffle using only the month, so every computer gets the same result."""
    for attempt in range(1000):
        def key(i):
            seed = f"{year}-{month}-{attempt}-{i}"
            return hashlib.sha256(seed.encode()).hexdigest()

        order = [items[i] for i in sorted(range(len(items)), key=key)]
        if all(a != b for a, b in zip(order, order[1:])):  # no back-to-back repeats
            break
    return order


def main():
    today = date.today()
    if len(sys.argv) > 1:
        year, month = map(int, sys.argv[1].split("-"))
    else:
        year, month = today.year, today.month

    items = load_list()
    order = month_order(items, year, month)
    days = calendar.monthrange(year, month)[1]

    print(f"\n{calendar.month_name[month]} {year}\n")
    for n in range(days):
        day = date(year, month, n + 1)
        marker = ">>" if day == today else "  "
        print(f"{marker} {day:%a %d}  {order[n % len(order)]}")

    print("\nSkip anything that isn't safe for you. Check with a doctor before fasting\n"
          "or intermittent hypoxia, and never hold your breath in water or while driving.")
    if sys.stdin.isatty():
        input("\nPress Enter to close.")


if __name__ == "__main__":
    main()
