#!/usr/bin/env python3
"""Check an email list before you send to it. Counts only, the file never leaves your machine.

Standard library only. Reads a CSV export from any email tool and reports bad syntax,
duplicates, role addresses, throwaway domains, likely typos, the split by mailbox provider
and, when you name a date column, how long ago each contact last engaged.

    python list_check.py subscribers.csv
    python list_check.py subscribers.csv --email-column Email --last-engaged-column "Last Open" --today 2026-01-15
    python list_check.py subscribers.csv --write-clean clean.csv --write-removed removed.csv

With a date column, the clean file gets an extra "engagement" column, so you can filter it in a
spreadsheet or in your email tool. It does not test whether a mailbox exists. Only a send or a verification service can tell you that.
Exit code 0 means the file was read, 2 means it could not be.
"""
import argparse
import csv
import re
import sys
from collections import Counter
from datetime import date, datetime

SYNTAX = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)+$")
ROLE = {"admin", "administrator", "info", "sales", "support", "contact", "hello", "office", "team", "help",
        "billing", "accounts", "marketing", "noreply", "no-reply", "donotreply", "postmaster", "webmaster",
        "abuse", "hr", "jobs", "careers", "enquiries", "inquiries", "mail", "service", "orders", "press"}
DISPOSABLE = {"mailinator.com", "guerrillamail.com", "10minutemail.com", "tempmail.com", "temp-mail.org",
              "yopmail.com", "trashmail.com", "sharklasers.com", "getnada.com", "maildrop.cc",
              "throwawaymail.com", "dispostable.com", "fakeinbox.com", "mailnesia.com", "tempr.email"}
TYPOS = {"gmial.com": "gmail.com", "gmai.com": "gmail.com", "gamil.com": "gmail.com", "gmail.co": "gmail.com",
         "gmail.con": "gmail.com", "gnail.com": "gmail.com", "gmaill.com": "gmail.com", "gmal.com": "gmail.com",
         "hotmial.com": "hotmail.com", "hotmai.com": "hotmail.com", "hotmal.com": "hotmail.com",
         "hotmail.con": "hotmail.com", "hotmail.co": "hotmail.com", "yaho.com": "yahoo.com",
         "yahooo.com": "yahoo.com", "yahoo.con": "yahoo.com", "yhoo.com": "yahoo.com",
         "outlok.com": "outlook.com", "outloo.com": "outlook.com", "outlook.con": "outlook.com",
         "icloud.con": "icloud.com", "iclould.com": "icloud.com", "icoud.com": "icloud.com"}
RESERVED = ("example.com", "example.org", "example.net", "localhost")
RESERVED_ENDINGS = (".example.com", ".example.org", ".example.net", ".test", ".example", ".invalid", ".localhost")
PROVIDERS = [
    ("Gmail", ("gmail.com", "googlemail.com")),
    ("Microsoft", ("outlook.", "hotmail.", "live.", "msn.com")),
    ("Yahoo and AOL", ("yahoo.", "ymail.com", "rocketmail.com", "aol.com")),
    ("Apple", ("icloud.com", "me.com", "mac.com")),
]
BUCKETS = [(30, "0 to 30 days"), (90, "31 to 90 days"), (180, "91 to 180 days"), (365, "181 to 365 days")]
DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%SZ",
                "%Y-%m-%d %H:%M", "%d %b %Y", "%b %d, %Y")


def provider_of(domain):
    for name, marks in PROVIDERS:
        for mark in marks:
            if domain == mark or (mark.endswith(".") and domain.startswith(mark)):
                return name
    return "Other domains"


def parse_date(value):
    value = value.strip()
    if not value:
        return None
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value[:25], fmt).date()
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        return "unreadable"


def find_column(fieldnames, wanted, guesses):
    lower = {f.strip().lower(): f for f in fieldnames if f}
    if wanted:
        return lower.get(wanted.strip().lower())
    for guess in guesses:
        if guess in lower:
            return lower[guess]
    for key, original in lower.items():
        if "email" in key or "e-mail" in key:
            return original
    return None


def main():
    parser = argparse.ArgumentParser(description="Check an email list CSV before sending.")
    parser.add_argument("csv_file")
    parser.add_argument("--email-column", help="name of the email column (found by itself when it contains 'email')")
    parser.add_argument("--last-engaged-column", help="column with the date of the last open, click or purchase")
    parser.add_argument("--today", help="date to count from as YYYY-MM-DD (default is today)")
    parser.add_argument("--keep-test-domains", action="store_true", help="keep addresses at example.com and other reserved test domains (for trying the script on made up data)")
    parser.add_argument("--write-clean", help="write the rows that are safe to keep to this CSV")
    parser.add_argument("--write-removed", help="write the removed rows and the reason to this CSV")
    args = parser.parse_args()

    try:
        today = datetime.strptime(args.today, "%Y-%m-%d").date() if args.today else date.today()
    except ValueError:
        print("--today must look like 2026-01-15")
        return 2
    try:
        handle = open(args.csv_file, newline="", encoding="utf-8-sig")
    except OSError as exc:
        print("Could not open the file: %s" % exc)
        return 2
    with handle:
        sample = handle.read(4096)
        handle.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(handle, dialect=dialect)
        fields = reader.fieldnames or []
        email_col = find_column(fields, args.email_column, ("email", "email address", "e-mail", "emailaddress"))
        if not email_col:
            print("No email column found. Columns are: %s" % ", ".join(fields))
            print("Name it with --email-column.")
            return 2
        date_col = None
        if args.last_engaged_column:
            date_col = find_column(fields, args.last_engaged_column, ())
            if not date_col:
                print("Column not found: %s. Columns are: %s" % (args.last_engaged_column, ", ".join(fields)))
                return 2
        rows = list(reader)

    seen = set()
    reasons = Counter()
    typo_counts = Counter()
    providers = Counter()
    domains = Counter()
    buckets = Counter()
    bad_examples = []
    clean, removed = [], []
    flagged_role = 0
    unreadable_dates = 0

    for row in rows:
        raw = (row.get(email_col) or "").strip()
        address = raw.lower()
        reason = None
        if not address:
            reason = "empty"
        elif not SYNTAX.match(address) or ".." in address or len(address) > 254:
            reason = "bad syntax"
            if len(bad_examples) < 5:
                bad_examples.append(raw[:40])
        elif address in seen:
            reason = "duplicate"
        else:
            local, domain = address.rsplit("@", 1)
            if domain in TYPOS:
                reason = "likely typo"
                typo_counts[(domain, TYPOS[domain])] += 1
            elif domain in DISPOSABLE:
                reason = "throwaway domain"
            elif not args.keep_test_domains and (domain in RESERVED or domain.endswith(RESERVED_ENDINGS)):
                reason = "test domain"
        if reason:
            reasons[reason] += 1
            removed.append((row, reason))
            continue
        seen.add(address)
        local, domain = address.rsplit("@", 1)
        if local in ROLE:
            flagged_role += 1
        providers[provider_of(domain)] += 1
        domains[domain] += 1
        if date_col:
            when = parse_date(row.get(date_col) or "")
            if when is None:
                label = "never"
                buckets["never"] += 1
            elif when == "unreadable":
                label = "date not readable"
                unreadable_dates += 1
            else:
                age = (today - when).days
                label = "over 365 days"
                for limit, name in BUCKETS:
                    if age <= limit:
                        label = name
                        break
                buckets[label] += 1
            row = dict(row)
            row["engagement"] = label
        clean.append(row)

    total = len(rows)
    kept = len(clean)

    def pct(n, d):
        return "%.1f%%" % (100.0 * n / d) if d else "n/a"

    print("Email list check for %s" % args.csv_file.replace("\\", "/").split("/")[-1])
    print("Rows read                 %s (email column '%s')" % (format(total, ","), email_col))
    print("Safe to keep              %s (%s)" % (format(kept, ","), pct(kept, total)))
    print("Remove before sending     %s (%s)" % (format(total - kept, ","), pct(total - kept, total)))
    for name in ("empty", "bad syntax", "duplicate", "likely typo", "throwaway domain", "test domain"):
        if reasons[name]:
            print("  %-23s %s" % (name, format(reasons[name], ",")))
    if bad_examples:
        print("  bad syntax examples     %s" % " | ".join(bad_examples))
    for (wrong, right), n in typo_counts.most_common(8):
        print("  typo %-18s %s, probably %s (ask the person, do not rewrite it yourself)" % (wrong, format(n, ","), right))
    print("Role addresses kept       %s (%s). Shared inboxes such as info@ complain more. Suppress or watch them" % (
        format(flagged_role, ","), pct(flagged_role, kept)))
    print()
    print("Mailbox providers in the kept list")
    for name, n in providers.most_common():
        print("  %-23s %s (%s)" % (name, format(n, ","), pct(n, kept)))
    top = [d for d in domains.most_common(5)]
    print("  top domains             %s" % ", ".join("%s %s" % (d, format(n, ",")) for d, n in top))
    if date_col:
        print()
        print("Last engaged (column '%s', counted from %s)" % (date_col, today.isoformat()))
        for _, name in BUCKETS:
            print("  %-23s %s (%s)" % (name, format(buckets[name], ","), pct(buckets[name], kept)))
        print("  %-23s %s (%s)" % ("over 365 days", format(buckets["over 365 days"], ","), pct(buckets["over 365 days"], kept)))
        print("  %-23s %s (%s)" % ("never", format(buckets["never"], ","), pct(buckets["never"], kept)))
        if unreadable_dates:
            print("  %-23s %s (use dates like 2026-01-15)" % ("date not readable", format(unreadable_dates, ",")))
        stale = buckets["181 to 365 days"] + buckets["over 365 days"] + buckets["never"]
        print("Sunset candidates         %s (%s) have not engaged in 180 days or ever. Send them a last" % (format(stale, ","), pct(stale, kept)))
        print("                          win back series, then stop mailing the ones who stay silent.")
    else:
        print()
        print("Engagement                not checked. Add --last-engaged-column to see who has gone quiet.")
    print()
    print("Not checked               whether each mailbox exists, spam traps, and consent. This is a syntax and")
    print("                          list shape check only.")

    if args.write_clean:
        with open(args.write_clean, "w", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=fields + (["engagement"] if date_col else []), extrasaction="ignore")
            writer.writeheader()
            writer.writerows(clean)
        print("Wrote %s rows to %s" % (format(kept, ","), args.write_clean))
    if args.write_removed:
        with open(args.write_removed, "w", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=fields + ["removed_reason"], extrasaction="ignore")
            writer.writeheader()
            for row, reason in removed:
                row = dict(row)
                row["removed_reason"] = reason
                writer.writerow(row)
        print("Wrote %s rows to %s" % (format(len(removed), ","), args.write_removed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
