#!/usr/bin/env python3
"""Summarise DMARC aggregate reports: who sends mail as your domain, and what passes.

Standard library only. Reads the XML files mailbox providers send to your rua address,
as plain .xml, .xml.gz, .gz or .zip, one by one or a whole folder. Nothing leaves your machine
unless you add --rdns, which asks DNS for the host name of each sending IP.

    python dmarc_summary.py reports/
    python dmarc_summary.py google.com!example.com!1764547200!1764633599.zip --rdns

Exit code 0 means the reports were read, 2 means nothing could be read.
"""
import argparse
import gzip
import io
import socket
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


def strip_namespaces(root):
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root


def xml_blobs(path):
    """Yield (name, bytes) for every XML document inside a file."""
    data = path.read_bytes()
    if data[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            for name in zf.namelist():
                if name.lower().endswith(".xml"):
                    yield "%s/%s" % (path.name, name), zf.read(name)
    elif data[:2] == b"\x1f\x8b":
        yield path.name, gzip.decompress(data)
    else:
        yield path.name, data


def text(el, path, default=""):
    found = el.find(path) if el is not None else None
    return (found.text or "").strip() if found is not None and found.text else default


def collect_files(inputs):
    files = []
    for item in inputs:
        p = Path(item)
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in (".xml", ".gz", ".zip"))
        elif p.is_file():
            files.append(p)
        else:
            print("Skipped, not found: %s" % item)
    return files


def day(ts):
    try:
        return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d")
    except (ValueError, OSError, OverflowError):
        return "?"


def verdict(row):
    total = row["count"]
    if row["dmarc_pass"] == total:
        if row["spf_aligned"] < total and row["dkim_aligned"] == total:
            return "OK (DKIM carries it)"
        if row["dkim_aligned"] < total:
            return "OK, but add DKIM"
        return "OK"
    if row["raw_auth_pass"] > 0:
        return "Yours? Fix alignment"
    return "Unknown or spoofed"


def main():
    parser = argparse.ArgumentParser(description="Summarise DMARC aggregate (rua) reports.")
    parser.add_argument("paths", nargs="+", help="report files or folders (.xml, .gz, .zip)")
    parser.add_argument("--domain", help="only count records whose From domain is this domain or a subdomain")
    parser.add_argument("--rdns", action="store_true", help="look up the host name of each sending IP")
    parser.add_argument("--top", type=int, default=20, help="how many sources to list (default 20)")
    args = parser.parse_args()

    reports = 0
    skipped = []
    orgs = set()
    begin_all, end_all = None, None
    policy = {}
    sources = defaultdict(lambda: {"count": 0, "dmarc_pass": 0, "dkim_aligned": 0, "spf_aligned": 0,
                                   "raw_auth_pass": 0, "dispositions": defaultdict(int),
                                   "dkim_domains": set(), "spf_domains": set()})

    for path in collect_files(args.paths):
        try:
            blobs = list(xml_blobs(path))
        except Exception as exc:
            skipped.append("%s (%s)" % (path.name, exc.__class__.__name__))
            continue
        for name, blob in blobs:
            try:
                root = strip_namespaces(ET.fromstring(blob))
            except ET.ParseError:
                skipped.append("%s (not valid XML)" % name)
                continue
            if root.tag != "feedback":
                skipped.append("%s (not a DMARC aggregate report)" % name)
                continue
            reports += 1
            meta = root.find("report_metadata")
            orgs.add(text(meta, "org_name", "unknown"))
            b, e = text(meta, "date_range/begin"), text(meta, "date_range/end")
            if b.isdigit():
                begin_all = int(b) if begin_all is None else min(begin_all, int(b))
            if e.isdigit():
                end_all = int(e) if end_all is None else max(end_all, int(e))
            pub = root.find("policy_published")
            if pub is not None:
                policy = {k: text(pub, k) for k in ("domain", "p", "sp", "pct", "adkim", "aspf") if text(pub, k)}
            for rec in root.findall("record"):
                header_from = text(rec, "identifiers/header_from").lower()
                if args.domain:
                    want = args.domain.lower()
                    if header_from != want and not header_from.endswith("." + want):
                        continue
                try:
                    count = int(text(rec, "row/count", "0"))
                except ValueError:
                    count = 0
                if count <= 0:
                    continue
                ip = text(rec, "row/source_ip", "?")
                dkim_ok = text(rec, "row/policy_evaluated/dkim").lower() == "pass"
                spf_ok = text(rec, "row/policy_evaluated/spf").lower() == "pass"
                row = sources[(ip, header_from)]
                row["count"] += count
                row["dkim_aligned"] += count if dkim_ok else 0
                row["spf_aligned"] += count if spf_ok else 0
                row["dmarc_pass"] += count if (dkim_ok or spf_ok) else 0
                row["dispositions"][text(rec, "row/policy_evaluated/disposition", "none").lower()] += count
                raw_pass = False
                for d in rec.findall("auth_results/dkim"):
                    result = text(d, "result").lower()
                    row["dkim_domains"].add("%s=%s" % (text(d, "domain", "?").lower(), result))
                    raw_pass = raw_pass or result == "pass"
                for s in rec.findall("auth_results/spf"):
                    result = text(s, "result").lower()
                    row["spf_domains"].add("%s=%s" % (text(s, "domain", "?").lower(), result))
                    raw_pass = raw_pass or result == "pass"
                row["raw_auth_pass"] += count if raw_pass else 0

    if reports == 0 or not sources:
        print("No DMARC aggregate records could be read.")
        for s in skipped[:10]:
            print("  skipped %s" % s)
        return 2

    total = sum(r["count"] for r in sources.values())
    passed = sum(r["dmarc_pass"] for r in sources.values())
    dkim = sum(r["dkim_aligned"] for r in sources.values())
    spf = sum(r["spf_aligned"] for r in sources.values())
    disp = defaultdict(int)
    for r in sources.values():
        for k, v in r["dispositions"].items():
            disp[k] += v

    def pct(n, d=total):
        return "%.1f%%" % (100.0 * n / d) if d else "n/a"

    print("DMARC aggregate report summary")
    print("Reports read          %d from %s" % (reports, ", ".join(sorted(orgs))))
    print("Period (UTC)          %s to %s" % (day(begin_all), day(end_all)))
    if policy:
        print("Published policy      %s" % "  ".join("%s=%s" % kv for kv in policy.items()))
    print("Messages              %s" % format(total, ","))
    print("Pass DMARC            %s (%s)" % (format(passed, ","), pct(passed)))
    print("DKIM aligned          %s (%s)" % (format(dkim, ","), pct(dkim)))
    print("SPF aligned           %s (%s)" % (format(spf, ","), pct(spf)))
    print("What receivers did    delivered %s, quarantined %s, rejected %s" % (
        format(disp.get("none", 0), ","), format(disp.get("quarantine", 0), ","), format(disp.get("reject", 0), ",")))
    print()

    ranked = sorted(sources.items(), key=lambda kv: (-kv[1]["count"], kv[0]))
    rows = []
    for (ip, header_from), row in ranked[:args.top]:
        host = ""
        if args.rdns:
            try:
                host = socket.gethostbyaddr(ip)[0]
            except Exception:
                host = "no host name"
        signed = ", ".join(sorted(row["dkim_domains"])) or "none"
        envelope = ", ".join(sorted(row["spf_domains"])) or "none"
        rows.append([ip + (" (%s)" % host if host else ""), header_from, format(row["count"], ","),
                     pct(row["dmarc_pass"], row["count"]), signed, envelope, verdict(row)])
    head = ["Source IP", "From domain", "Msgs", "DMARC", "DKIM signed by", "SPF checked on", "Verdict"]
    widths = [min(max(len(str(r[i])) for r in rows + [head]), 44) for i in range(len(head))]
    for r in [head] + rows:
        print("  ".join(str(c)[:widths[i]].ljust(widths[i]) for i, c in enumerate(r)).rstrip())
    if len(ranked) > args.top:
        rest = sum(r["count"] for _, r in ranked[args.top:])
        print("... and %d more sources with %s messages (raise --top to list them)" % (len(ranked) - args.top, format(rest, ",")))
    print()

    failing = [(k, r) for k, r in ranked if r["dmarc_pass"] < r["count"]]
    fail_msgs = total - passed
    fixable = sum(r["count"] - r["dmarc_pass"] for _, r in failing if r["raw_auth_pass"] > 0)
    if not failing:
        print("Verdict               Every message passed DMARC in this period. If two to four weeks of")
        print("                      reports look like this, the policy can move up one step.")
    else:
        print("Verdict               %s messages from %d sources fail DMARC." % (format(fail_msgs, ","), len(failing)))
        print("                      %s of them passed SPF or DKIM for another domain. Those are likely" % format(fixable, ","))
        print("                      your own tools sending without your domain set up. Fix them first.")
        print("                      The rest is what a quarantine or reject policy will stop.")
        print("                      Do not tighten the policy until every source that is yours passes.")
    if skipped:
        print("Skipped               %d file(s): %s" % (len(skipped), "; ".join(skipped[:5])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
