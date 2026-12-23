#!/usr/bin/env python3
"""Check the email authentication records of a domain: SPF, DKIM, DMARC, MX and BIMI.

Standard library only. DNS answers come over HTTPS from a public resolver, so no
dig, nslookup or extra package is needed. Only the domain name is sent.

    python check_email_auth.py example.com
    python check_email_auth.py example.com --selector k1 --selector s2
    python check_email_auth.py example.com --offline \
        --spf-record "v=spf1 include:_spf.example.net ~all" \
        --dmarc-record "v=DMARC1; p=none; rua=mailto:dmarc@example.com"

Pasted records. Repeat --spf-record when the domain has more than one SPF record. Write
"none" for a record the domain does not have, for example --dmarc-record none. Leave out
--offline to have the lookups inside a pasted SPF record counted over DNS, which is how to
test a new record before you publish it.

Exit code 0 means no FAIL line, 1 means at least one FAIL line, 2 means the check could not run.
"""
import argparse
import base64
import json
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

RESOLVERS = [
    ("https://dns.google/resolve", {}),
    ("https://cloudflare-dns.com/dns-query", {"accept": "application/dns-json"}),
]
TYPE_NUM = {"TXT": 16, "MX": 15}
COMMON_SELECTORS = [
    "google", "selector1", "selector2", "k1", "k2", "k3", "s1", "s2", "default", "dkim",
    "mail", "smtp", "mandrill", "kl", "kl2", "fm1", "fm2", "fm3", "protonmail", "protonmail2",
    "protonmail3", "sig1", "zoho", "mailjet", "resend", "brevo1", "brevo2", "cm", "pm", "em",
]
SECOND_LEVEL = {"co", "com", "org", "net", "gov", "ac", "edu"}


class DnsError(Exception):
    pass


def clean_txt(data):
    """Join the quoted chunks of a TXT answer into one string."""
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', data)
    return "".join(parts) if parts else data.strip()


def dns_query(name, rtype):
    """Return the records of one type for a name. An empty list means there are none."""
    last = None
    for base, headers in RESOLVERS:
        url = base + "?" + urllib.parse.urlencode({"name": name, "type": rtype})
        req = urllib.request.Request(url, headers={"user-agent": "check-email-auth", **headers})
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.load(resp)
        except Exception as exc:  # network trouble, try the next resolver
            last = exc
            continue
        if data.get("Status") not in (0, 3):  # 0 is an answer, 3 is no such name
            last = DnsError("resolver status %s" % data.get("Status"))
            continue
        out = []
        for answer in data.get("Answer") or []:
            if answer.get("type") != TYPE_NUM[rtype]:
                continue
            value = answer.get("data", "")
            out.append(clean_txt(value) if rtype == "TXT" else value.strip())
        return out
    raise DnsError("no DNS answer for %s (%s)" % (name, last))


def org_domain(domain):
    """A simple guess at the registered domain. Good enough to tell own from outside."""
    labels = domain.lower().strip(".").split(".")
    if len(labels) >= 3 and len(labels[-1]) == 2 and labels[-2] in SECOND_LEVEL:
        return ".".join(labels[-3:])
    return ".".join(labels[-2:])


def tags(record):
    """Parse 'k=v; k=v' into a dict with lowercase keys."""
    out = {}
    for part in record.split(";"):
        if "=" in part:
            key, value = part.split("=", 1)
            out[key.strip().lower()] = value.strip()
    return out


def rsa_bits(p_value):
    """Key length in bits of an RSA public key in a DKIM p= tag, or None."""
    def tlv(buf, i):
        tag = buf[i]
        length = buf[i + 1]
        i += 2
        if length & 0x80:
            n = length & 0x7F
            length = int.from_bytes(buf[i:i + n], "big")
            i += n
        return tag, i, i + length

    try:
        text = re.sub(r"\s+", "", p_value)
        der = base64.b64decode(text + "=" * (-len(text) % 4))
        tag, start, _ = tlv(der, 0)
        if tag != 0x30:
            return None
        tag2, start2, end2 = tlv(der, start)
        if tag2 == 0x30:  # SubjectPublicKeyInfo
            tag3, start3, end3 = tlv(der, end2)
            if tag3 != 0x03:
                return None
            inner = der[start3 + 1:end3]
            tag4, start4, _ = tlv(inner, 0)
            if tag4 != 0x30:
                return None
            _, start5, end5 = tlv(inner, start4)
            modulus = inner[start5:end5]
        elif tag2 == 0x02:  # bare RSA key
            modulus = der[start2:end2]
        else:
            return None
        return int.from_bytes(modulus, "big").bit_length()
    except Exception:
        return None


class Report:
    def __init__(self):
        self.lines = []
        self.sends_nothing = False  # SPF lists no sender at all

    def add(self, status, area, text):
        self.lines.append((status, area, text))

    def has(self, status, area=None):
        return any(s == status and (area is None or a == area) for s, a, _ in self.lines)

    def show(self):
        for status, area, text in self.lines:
            print("[%-4s] %-6s %s" % (status, area, text))


def find_spf(records):
    return [r for r in records if r.lower().startswith("v=spf1")]


def count_spf_lookups(record, offline, seen, notes, depth=0):
    """Count the DNS lookups an SPF check needs. The limit in the standard is 10."""
    total = 0
    for term in record.split()[1:]:
        bare = term.lstrip("+-~?").lower()
        target = None
        if bare.startswith("include:"):
            total += 1
            target = bare.split(":", 1)[1]
        elif bare.startswith("redirect="):
            total += 1
            target = bare.split("=", 1)[1]
        elif bare.startswith("exists:"):
            total += 1
        elif bare == "ptr" or bare.startswith("ptr:"):
            total += 1
            notes.add("uses ptr, which the standard says not to use")
        elif re.match(r"^(a|mx)([:/].*)?$", bare):
            total += 1
        if not target:
            continue
        if "%" in target:
            notes.add("uses a macro (%s), nested lookups not counted" % target)
            continue
        if offline:
            notes.add("offline, lookups inside %s not counted" % target)
            continue
        if target in seen or depth >= 10:
            continue
        seen.add(target)
        try:
            nested = find_spf(dns_query(target, "TXT"))
        except DnsError:
            notes.add("could not read %s" % target)
            continue
        if not nested:
            notes.add("%s has no SPF record (a wasted lookup)" % target)
            continue
        total += count_spf_lookups(nested[0], offline, seen, notes, depth + 1)
    return total


def check_spf(domain, given, offline, rep):
    if given:
        records = [g.strip() for g in given if g.strip().lower() != "none"]
    elif offline:
        rep.add("INFO", "SPF", "not checked (offline and no --spf-record given)")
        return None
    else:
        records = find_spf(dns_query(domain, "TXT"))
    if not records:
        rep.add("FAIL", "SPF", "no SPF record on %s" % domain)
        return False
    for bad in [r for r in records if not r.lower().startswith("v=spf1")]:
        rep.add("FAIL", "SPF", "does not start with v=spf1, so it is not an SPF record: %s" % bad[:60])
        return False
    if len(records) > 1:
        for r in records:
            rep.add("INFO", "SPF", r if len(r) <= 160 else r[:157] + "...")
        rep.add("FAIL", "SPF", "%d SPF records found. Only one is allowed, so receivers treat SPF as broken. Merge them" % len(records))
        return False
    record = records[0]
    rep.add("INFO", "SPF", record if len(record) <= 160 else record[:157] + "...")
    ok = True
    notes = set()
    lookups = count_spf_lookups(record, offline, {domain}, notes)
    if lookups > 10:
        rep.add("FAIL", "SPF", "%d DNS lookups. The limit is 10, so SPF fails for some or all mail. Remove unused senders" % lookups)
        ok = False
    elif lookups >= 8:
        rep.add("WARN", "SPF", "%d of 10 DNS lookups used. One more sender may break SPF" % lookups)
    elif any("not counted" in n for n in notes):
        rep.add("INFO", "SPF", "at least %d of 10 DNS lookups used (nested lookups not counted)" % lookups)
    else:
        rep.add("PASS", "SPF", "%d of 10 DNS lookups used" % lookups)
    for note in sorted(notes):
        rep.add("WARN", "SPF", note)
    terms = [t.lower() for t in record.split()[1:]]
    rep.sends_nothing = terms == ["-all"]
    has_redirect = any(t.startswith("redirect=") for t in terms)
    all_terms = [t for t in terms if t.lstrip("+-~?") == "all"]
    if not all_terms and not has_redirect:
        rep.add("WARN", "SPF", "no 'all' at the end, so the record gives no verdict on other senders")
    elif all_terms:
        last = all_terms[-1]
        if last in ("+all", "all"):
            rep.add("FAIL", "SPF", "ends in +all, which lets anyone send as this domain. Change to ~all or -all")
            ok = False
        elif last == "?all":
            rep.add("WARN", "SPF", "ends in ?all (neutral), which protects nothing. Change to ~all or -all")
        elif last == "~all":
            rep.add("PASS", "SPF", "ends in ~all (soft fail). Fine once DMARC is enforced")
        else:
            rep.add("PASS", "SPF", "ends in -all (hard fail)")
        if terms and terms[-1].lstrip("+-~?") != "all" and not has_redirect:
            rep.add("WARN", "SPF", "terms after 'all' are ignored. Move 'all' to the end")
    if len(record) > 450:
        rep.add("WARN", "SPF", "record is %d characters. Long records can fail over DNS. Trim it" % len(record))
    return ok


def check_dmarc(domain, given, offline, rep):
    source = domain
    if given:
        records = [] if given.strip().lower() == "none" else [given.strip()]
    elif offline:
        rep.add("INFO", "DMARC", "not checked (offline and no --dmarc-record given)")
        return None
    else:
        records = [r for r in dns_query("_dmarc." + domain, "TXT") if r.lower().startswith("v=dmarc1")]
        parent = org_domain(domain)
        if not records and parent != domain.lower():
            records = [r for r in dns_query("_dmarc." + parent, "TXT") if r.lower().startswith("v=dmarc1")]
            source = parent
    if not records:
        rep.add("FAIL", "DMARC", "no DMARC record at _dmarc.%s" % domain)
        return False
    if len(records) > 1:
        rep.add("FAIL", "DMARC", "%d DMARC records found. Only one is allowed. Delete the extra" % len(records))
        return False
    record = records[0]
    rep.add("INFO", "DMARC", record if len(record) <= 160 else record[:157] + "...")
    if source != domain:
        rep.add("INFO", "DMARC", "inherited from %s" % source)
    t = tags(record)
    policy = t.get("p", "").lower()
    if source != domain and t.get("sp"):
        policy = t["sp"].lower()
    if policy not in ("none", "quarantine", "reject"):
        rep.add("FAIL", "DMARC", "the p tag is missing or not one of none, quarantine, reject")
        return False
    if policy == "none":
        rep.add("WARN", "DMARC", "policy is none. Reports only, spoofed mail is still delivered. Meets the bulk sender minimum")
    else:
        rep.add("PASS", "DMARC", "policy is %s, so failing mail is %s" % (policy, "sent to spam" if policy == "quarantine" else "refused"))
    pct = t.get("pct")
    if pct and pct != "100" and policy != "none":
        rep.add("WARN", "DMARC", "pct=%s, so the policy covers only part of the failing mail" % pct)
    sp = t.get("sp", "").lower()
    if source == domain and sp and sp != policy:
        rep.add("INFO", "DMARC", "subdomains use sp=%s" % sp)
    for key, label in (("adkim", "DKIM"), ("aspf", "SPF")):
        if t.get(key, "r").lower() == "s":
            rep.add("INFO", "DMARC", "%s alignment is strict, so subdomains must match exactly" % label)
    rua = re.findall(r"mailto:([^,;!\s]+)", t.get("rua", ""), flags=re.I)
    if not rua:
        rep.add("WARN", "DMARC", "no rua address, so you receive no reports and cannot see who sends as you")
    for address in rua:
        rua_domain = address.split("@")[-1].lower()
        if org_domain(rua_domain) == org_domain(domain):
            rep.add("PASS", "DMARC", "reports go to an address on your own domain")
        elif offline:
            rep.add("INFO", "DMARC", "reports go to %s. Its permission record was not checked (offline)" % rua_domain)
        else:
            name = "%s._report._dmarc.%s" % (source, rua_domain)
            try:
                allowed = any(r.lower().startswith("v=dmarc1") for r in dns_query(name, "TXT"))
            except DnsError:
                allowed = None
            if allowed:
                rep.add("PASS", "DMARC", "reports go to %s, which accepts them" % rua_domain)
            elif allowed is None:
                rep.add("INFO", "DMARC", "reports go to %s. Its permission record could not be read" % rua_domain)
            else:
                rep.add("WARN", "DMARC", "reports go to %s, which has no permission record (%s). Reports may be dropped" % (rua_domain, name))
    return True


def check_one_dkim(record, label, rep):
    t = tags(record)
    key = t.get("p")
    if key is None:
        rep.add("FAIL", "DKIM", "%s has no p tag, so it holds no key" % label)
        return False
    if key == "":
        rep.add("FAIL", "DKIM", "%s is revoked (empty p tag)" % label)
        return False
    ok = True
    kind = t.get("k", "rsa").lower()
    if kind == "ed25519":
        rep.add("PASS", "DKIM", "%s holds an Ed25519 key. Keep an RSA key too, since not every receiver reads Ed25519" % label)
    else:
        bits = rsa_bits(key)
        if bits is None:
            rep.add("WARN", "DKIM", "%s found, but the key could not be read. Check it was pasted whole" % label)
        elif bits < 1024:
            rep.add("FAIL", "DKIM", "%s holds a %d bit key. Receivers ignore keys under 1024 bits" % (label, bits))
            ok = False
        elif bits < 2048:
            rep.add("WARN", "DKIM", "%s holds a %d bit key. It works, 2048 is the current advice" % (label, bits))
        else:
            rep.add("PASS", "DKIM", "%s holds a %d bit key" % (label, bits))
    if "y" in t.get("t", "").lower().split(":"):
        rep.add("WARN", "DKIM", "%s is in test mode (t=y), so receivers may ignore the signature" % label)
    return ok


def check_dkim(domain, selectors, given, offline, rep):
    if given and given.strip().lower() == "none":
        rep.add("FAIL", "DKIM", "no DKIM key published (as stated)")
        return False
    if given:
        return check_one_dkim(given, "the pasted record", rep)
    if offline:
        rep.add("INFO", "DKIM", "not checked (offline and no --dkim-record given)")
        return None
    guessed = not selectors
    names = selectors or COMMON_SELECTORS

    def fetch(selector):
        try:
            found = dns_query("%s._domainkey.%s" % (selector, domain), "TXT")
        except DnsError:
            return selector, None
        return selector, [r for r in found if "p=" in r.replace(" ", "")]

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(fetch, names))
    found_any = False
    all_ok = True
    if guessed:
        empty = [sel for sel, recs in results if recs and tags(recs[0]).get("p") == ""]
        if len(empty) >= 3 and len(empty) == sum(1 for _, recs in results if recs):
            rep.add("INFO", "DKIM", "every selector tried answers with an empty key. A wildcard record says this domain signs no mail")
            return "locked"
        for sel in empty:
            rep.add("INFO", "DKIM", "selector %s is revoked (empty key)" % sel)
        results = [(sel, recs) for sel, recs in results if sel not in empty]
    for selector, records in results:
        if records:
            found_any = True
            all_ok = check_one_dkim(records[0], "selector %s" % selector, rep) and all_ok
        elif not guessed:
            if records is None:
                rep.add("INFO", "DKIM", "selector %s could not be read" % selector)
            else:
                rep.add("FAIL", "DKIM", "no key at %s._domainkey.%s" % (selector, domain))
                all_ok = False
    if not found_any and guessed:
        rep.add("INFO", "DKIM", "no key at %d common selectors. This does not mean DKIM is missing" % len(names))
        rep.add("INFO", "DKIM", "find the selector in a sent email (the s= value of DKIM-Signature), then pass --selector")
        return None
    return found_any and all_ok


def check_extras(domain, rep):
    try:
        mx = dns_query(domain, "MX")
    except DnsError:
        mx = None
    if mx is None:
        rep.add("INFO", "MX", "could not be read")
    elif not mx:
        rep.add("WARN", "MX", "no MX record, so replies and bounces to this domain cannot be delivered")
    elif len(mx) == 1 and mx[0].split()[-1] == ".":
        rep.add("INFO", "MX", "null MX, the domain says it receives no mail")
    else:
        hosts = sorted(mx, key=lambda m: int(m.split()[0]) if m.split()[0].isdigit() else 0)
        rep.add("PASS", "MX", "%d mail server(s), first %s" % (len(hosts), hosts[0].split()[-1].rstrip(".")))
    try:
        bimi = [r for r in dns_query("default._bimi." + domain, "TXT") if r.lower().startswith("v=bimi1")]
    except DnsError:
        bimi = []
    if bimi:
        t = tags(bimi[0])
        rep.add("INFO", "BIMI", "logo record found%s" % (" with a certificate" if t.get("a") else ", no certificate (Gmail needs one to show the logo)"))
    else:
        rep.add("INFO", "BIMI", "no logo record (optional, needs DMARC at quarantine or reject first)")


def main():
    parser = argparse.ArgumentParser(description="Check SPF, DKIM, DMARC, MX and BIMI for a sending domain.")
    parser.add_argument("domain", help="the domain in your From address, for example example.com")
    parser.add_argument("--selector", action="append", default=[], help="DKIM selector to check, repeat for more than one")
    parser.add_argument("--spf-record", action="append", help="check this SPF text instead of looking it up. Repeat it when the domain has more than one SPF record. 'none' means it has none")
    parser.add_argument("--dmarc-record", help="check this DMARC text instead of looking it up. 'none' means it has none")
    parser.add_argument("--dkim-record", help="check this DKIM key record instead of looking it up. 'none' means it has none")
    parser.add_argument("--offline", action="store_true", help="make no DNS lookups, check only the pasted records")
    args = parser.parse_args()

    domain = args.domain.strip().lower().rstrip(".")
    domain = re.sub(r"^[a-z]+://", "", domain).split("/")[0].split("@")[-1]
    if not re.match(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$", domain):
        print("That does not look like a domain: %s" % args.domain)
        return 2

    rep = Report()
    try:
        spf = check_spf(domain, args.spf_record, args.offline, rep)
        dkim = check_dkim(domain, args.selector, args.dkim_record, args.offline, rep)
        dmarc = check_dmarc(domain, args.dmarc_record, args.offline, rep)
        if not args.offline:
            check_extras(domain, rep)
    except DnsError as exc:
        print("Could not reach a DNS resolver: %s" % exc)
        print("Check the connection, or paste the records with --offline --spf-record and --dmarc-record.")
        return 2

    print("Email authentication check for %s%s" % (domain, " (offline, pasted records only)" if args.offline else ""))
    print()
    rep.show()
    print()
    if dkim == "locked":
        dkim = None
        locked = rep.sends_nothing and dmarc and rep.has("PASS", "DMARC")
    else:
        locked = False
    if locked:
        verdict = "NOT A SENDING DOMAIN. Every record says it sends no mail"
    elif spf and dkim and dmarc:
        verdict = "MET. SPF, DKIM and DMARC are all in place"
    elif spf is False or dkim is False or dmarc is False:
        missing = [n for n, v in (("SPF", spf), ("DKIM", dkim), ("DMARC", dmarc)) if v is False]
        verdict = "NOT MET. Fix %s" % ", ".join(missing)
    else:
        unknown = [n for n, v in (("SPF", spf), ("DKIM", dkim), ("DMARC", dmarc)) if v is None]
        verdict = "NOT CONFIRMED. %s could not be checked" % ", ".join(unknown)
    print("Bulk sender minimum (Gmail, Yahoo, Outlook)   %s" % verdict)
    print("Not visible in DNS                            alignment. Send yourself an email and read the")
    print("                                              Authentication-Results header. DMARC passes only when the")
    print("                                              SPF or DKIM domain matches the From domain.")
    return 1 if rep.has("FAIL") else 0


if __name__ == "__main__":
    sys.exit(main())
