#!/usr/bin/env python3
"""Group customers by recency, frequency and money (RFM) from an orders export.

Standard library only. The file never leaves your machine. One row per order with a customer
column (email or id), an order date and an amount.

    python rfm_segments.py orders.csv --today 2026-01-15
    python rfm_segments.py orders.csv --customer-column Email --date-column "Created at" --amount-column Total
    python rfm_segments.py orders.csv --recency-days 14,30,60,120 --write segments.csv

Recency bands default to 30, 90, 180 and 365 days. Set them to fit how often people rebuy your product.
Exit code 0 means segments were printed, 2 means the file could not be used.
"""
import argparse
import csv
import statistics
import sys
from collections import defaultdict
from datetime import date, datetime

DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M")
SEGMENTS = [
    ("Champions", "Early access, referral ask, review ask. No discounts"),
    ("Loyal", "Cross sell, loyalty perks, ask what they want next"),
    ("New", "Welcome and how to use it, then the second purchase nudge"),
    ("Promising", "Second or third order nudge, bundles, replenishment reminder"),
    ("Cooling", "One reason to come back before they lapse"),
    ("At risk", "Win back series now, they were your regulars"),
    ("Lapsed", "One win back series, then stop mailing the silent ones"),
]


def parse_date(value):
    value = (value or "").strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value[:19], fmt).date()
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        return None


def parse_amount(value):
    cleaned = "".join(ch for ch in (value or "") if ch.isdigit() or ch in ".-")
    try:
        return float(cleaned)
    except ValueError:
        return None


def pick(fields, wanted, guesses):
    lower = {f.strip().lower(): f for f in fields if f}
    if wanted:
        return lower.get(wanted.strip().lower())
    for g in guesses:
        if g in lower:
            return lower[g]
    return None


def frequency_score(orders):
    if orders >= 6:
        return 5
    if orders >= 4:
        return 4
    return orders  # 1, 2 or 3


def segment(r, f):
    if r >= 4:
        return "Champions" if f >= 4 else "Loyal" if f == 3 else "Promising" if f == 2 else "New"
    if r == 3:
        return "Loyal" if f >= 3 else "Promising" if f == 2 else "Cooling"
    return "At risk" if f >= 3 else "Lapsed"


def main():
    parser = argparse.ArgumentParser(description="RFM customer segments from an orders CSV.")
    parser.add_argument("csv_file")
    parser.add_argument("--customer-column")
    parser.add_argument("--date-column")
    parser.add_argument("--amount-column")
    parser.add_argument("--today", help="date to count from as YYYY-MM-DD (default is today)")
    parser.add_argument("--recency-days", default="30,90,180,365", help="four rising day limits for recency scores 5, 4, 3 and 2")
    parser.add_argument("--write", help="write one row per customer with its segment to this CSV")
    args = parser.parse_args()

    try:
        today = datetime.strptime(args.today, "%Y-%m-%d").date() if args.today else date.today()
        bands = [int(x) for x in args.recency_days.split(",")]
        if len(bands) != 4 or bands != sorted(bands) or bands[0] < 1:
            raise ValueError
    except ValueError:
        print("--today must look like 2026-01-15 and --recency-days like 30,90,180,365.")
        return 2
    try:
        handle = open(args.csv_file, newline="", encoding="utf-8-sig")
    except OSError as exc:
        print("Could not open the file: %s" % exc)
        return 2
    with handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        c_col = pick(fields, args.customer_column, ("email", "customer email", "customer_email", "customer", "customer id", "customer_id"))
        d_col = pick(fields, args.date_column, ("order date", "order_date", "created at", "created_at", "date"))
        a_col = pick(fields, args.amount_column, ("total", "amount", "order total", "order_total", "revenue"))
        if not (c_col and d_col and a_col):
            print("Need a customer, a date and an amount column. Columns are: %s" % ", ".join(fields))
            print("Name them with --customer-column, --date-column and --amount-column.")
            return 2
        customers = defaultdict(lambda: {"orders": 0, "money": 0.0, "last": None})
        skipped = 0
        for row in reader:
            who = (row.get(c_col) or "").strip().lower()
            when = parse_date(row.get(d_col))
            amount = parse_amount(row.get(a_col))
            if not who or when is None or amount is None or when > today:
                skipped += 1
                continue
            c = customers[who]
            c["orders"] += 1
            c["money"] += amount
            c["last"] = when if c["last"] is None or when > c["last"] else c["last"]

    if not customers:
        print("No usable orders found (%d rows skipped). Check the column names and the date format." % skipped)
        return 2

    groups = defaultdict(list)
    rows_out = []
    for who, c in customers.items():
        days = (today - c["last"]).days
        r = 1
        for score, limit in zip((5, 4, 3, 2), bands):
            if days <= limit:
                r = score
                break
        f = frequency_score(c["orders"])
        name = segment(r, f)
        groups[name].append((days, c["orders"], c["money"]))
        rows_out.append((who, name, r, f, days, c["orders"], round(c["money"], 2)))

    n_all = len(customers)
    money_all = sum(c["money"] for c in customers.values())
    orders_all = sum(c["orders"] for c in customers.values())
    print("RFM segments for %s" % args.csv_file.replace("\\", "/").split("/")[-1])
    print("Customers %s, orders %s, revenue %s, counted from %s%s" % (
        format(n_all, ","), format(orders_all, ","), format(round(money_all), ","), today.isoformat(),
        ", %d rows skipped" % skipped if skipped else ""))
    print("Recency bands (days)  5 is up to %d, 4 up to %d, 3 up to %d, 2 up to %d, 1 is older" % tuple(bands))
    print("Frequency bands       1, 2 and 3 orders score 1, 2 and 3. 4 or 5 orders score 4. 6 or more score 5")
    print()
    head = ("Segment", "Customers", "Share", "Revenue", "Rev share", "Orders each", "Days since last", "Send them")
    print("%-10s %9s %6s %10s %9s %11s %15s  %s" % head)
    for name, action in SEGMENTS:
        members = groups.get(name, [])
        if not members:
            print("%-10s %9s %6s %10s %9s %11s %15s  %s" % (name, "0", "0.0%", "0", "0.0%", "n/a", "n/a", action))
            continue
        money = sum(m[2] for m in members)
        print("%-10s %9s %6s %10s %9s %11s %15s  %s" % (
            name, format(len(members), ","), "%.1f%%" % (100.0 * len(members) / n_all),
            format(round(money), ","), "%.1f%%" % (100.0 * money / money_all if money_all else 0),
            "%.1f" % (sum(m[1] for m in members) / len(members)),
            "%d (median)" % statistics.median(m[0] for m in members), action))
    print()
    print("How the grid works    Recency 4 or 5 with 4 plus orders is Champions, 3 orders Loyal, 2 Promising, 1 New.")
    print("                      Recency 3 with 3 plus orders is Loyal, 2 Promising, 1 Cooling.")
    print("                      Recency 1 or 2 with 3 plus orders is At risk, fewer is Lapsed.")
    if args.write:
        with open(args.write, "w", newline="", encoding="utf-8") as out:
            writer = csv.writer(out)
            writer.writerow(["customer", "segment", "recency_score", "frequency_score", "days_since_last_order", "orders", "revenue"])
            writer.writerows(sorted(rows_out))
        print("Wrote %s customers to %s" % (format(len(rows_out), ","), args.write))
    return 0


if __name__ == "__main__":
    sys.exit(main())
