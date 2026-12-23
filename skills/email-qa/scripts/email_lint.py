#!/usr/bin/env python3
"""Check an HTML email before it is sent. Standard library only, the file never leaves your machine.

Finds the mistakes that are cheap to catch and costly to send: a missing unsubscribe link,
empty or test links, leftover merge tags, images without alt text, a file large enough for
Gmail to clip, and a subject line that will be cut off or that pretends to be a reply.

    python email_lint.py campaign.html
    python email_lint.py campaign.html --subject "Your March order guide" --preview "Three things to plant this week"

It does not render the email. Check how it looks in real inboxes as well.
Exit code 0 means no FAIL line, 1 means at least one FAIL line, 2 means the file could not be read.
"""
import argparse
import re
import sys
from html.parser import HTMLParser

CLIP_BYTES = 102 * 1024
SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "rebrand.ly", "cutt.ly", "shorturl.at")
MERGE_PATTERNS = [r"\{\{[^{}]{1,80}\}\}", r"\{%[^%]{1,80}%\}", r"\*\|[A-Za-z0-9_:]{1,60}\|\*", r"%%[A-Za-z0-9_.]{1,60}%%",
                  r"\[\[[^\[\]]{1,60}\]\]", r"\{\$[A-Za-z0-9_.]{1,60}\}"]
UNSUB_WORDS = ("unsubscribe", "unsub", "opt out", "opt-out", "optout", "manage preferences", "email preferences",
               "manage your preferences", "update preferences", "subscription preferences")
PLACEHOLDERS = ("lorem ipsum", "todo", "tbd", "insert link", "link here", "headline goes here", "xxxx")


class EmailParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []          # (href, text)
        self.images = []         # attrs dict
        self.text = []
        self.banned = []
        self.small_fonts = 0
        self.tables = 0
        self.tables_without_role = 0
        self.html_lang = None
        self.has_title = False
        self.title_text = ""
        self.hidden_preview = ""
        self._link = None
        self._skip = 0
        self._in_title = False
        self._hidden = 0
        self._stack = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        style = a.get("style", "").replace(" ", "").lower()
        hidden = "display:none" in style or "mso-hide:all" in style or "preheader" in a.get("class", "").lower()
        if tag not in ("br", "img", "hr", "meta", "link", "input"):
            self._stack.append((tag, hidden))
            if hidden:
                self._hidden += 1
        if tag == "html":
            self.html_lang = a.get("lang")
        elif tag == "title":
            self.has_title = True
            self._in_title = True
        elif tag in ("script", "style"):
            self._skip += 1
            if tag == "script":
                self.banned.append("script")
        elif tag in ("form", "iframe", "video", "embed", "object"):
            self.banned.append(tag)
        elif tag == "a":
            self._link = [a.get("href", ""), ""]
        elif tag == "img":
            self.images.append(a)
            if self._link is not None:
                self._link[1] += " " + a.get("alt", "")
        elif tag == "table":
            self.tables += 1
            if a.get("role", "").lower() not in ("presentation", "none"):
                self.tables_without_role += 1
        for size in re.findall(r"font-size:(\d+(?:\.\d+)?)px", style):
            if float(size) < 13:
                self.small_fonts += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag == "title":
            self._in_title = False
        if tag == "a" and self._link is not None:
            self.links.append((self._link[0].strip(), " ".join(self._link[1].split())))
            self._link = None
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == tag:
                for _, was_hidden in self._stack[i:]:
                    if was_hidden:
                        self._hidden -= 1
                del self._stack[i:]
                break

    def handle_data(self, data):
        if self._in_title:
            self.title_text += data
            return
        if self._skip:
            return
        if self._link is not None:
            self._link[1] += data
        if self._hidden:
            self.hidden_preview += data
        else:
            self.text.append(data)


def domain_of(url):
    m = re.match(r"^[a-z][a-z0-9+.-]*://([^/?#:]+)", url.strip().lower())
    return m.group(1) if m else ""


def main():
    parser = argparse.ArgumentParser(description="Lint an HTML email before sending.")
    parser.add_argument("html_file")
    parser.add_argument("--subject", help="the subject line, to check its length and wording")
    parser.add_argument("--preview", help="the preview text (preheader), to check its length")
    args = parser.parse_args()

    try:
        raw = open(args.html_file, "rb").read()
    except OSError as exc:
        print("Could not open the file: %s" % exc)
        return 2
    html = raw.decode("utf-8", errors="replace")
    p = EmailParser()
    p.feed(html)
    visible = " ".join(" ".join(p.text).split())
    lines = []

    def add(status, area, text):
        lines.append((status, area, text))

    size_kb = len(raw) / 1024.0
    if len(raw) > CLIP_BYTES:
        add("FAIL", "Size", "%.0f KB. Gmail clips messages over 102 KB and hides the footer with the unsubscribe link" % size_kb)
    elif len(raw) > 80 * 1024:
        add("WARN", "Size", "%.0f KB. Close to the 102 KB Gmail clip limit once the email tool adds tracking" % size_kb)
    else:
        add("PASS", "Size", "%.0f KB, under the 102 KB Gmail clip limit" % size_kb)

    if args.subject is not None:
        s = args.subject.strip()
        if not s:
            add("FAIL", "Subject", "empty")
        else:
            n = len(s)
            if n > 60:
                add("WARN", "Subject", "%d characters. Most inboxes cut it near 60 and phones near 35. Put the point first" % n)
            else:
                add("PASS", "Subject", "%d characters%s" % (n, "" if n <= 40 else ". Phones show about the first 35"))
            if re.match(r"^(re|fw|fwd)\s*:", s, flags=re.I):
                add("FAIL", "Subject", "starts like a reply or forward. That is deceptive and breaks anti spam law in many places")
            words = [w for w in re.findall(r"[A-Za-z]{4,}", s)]
            if words and sum(1 for w in words if w.isupper()) >= max(2, len(words) // 2):
                add("WARN", "Subject", "mostly capital letters")
            if s.count("!") > 1:
                add("WARN", "Subject", "%d exclamation marks" % s.count("!"))

    preview = args.preview.strip() if args.preview is not None else " ".join(p.hidden_preview.split())
    if preview:
        n = len(preview)
        where = "given" if args.preview is not None else "found in a hidden block"
        if n < 30:
            add("WARN", "Preview", "%d characters (%s). Short preview text lets the inbox pull in stray words. Aim for 40 to 100" % (n, where))
        elif n > 140:
            add("WARN", "Preview", "%d characters (%s). Only the first 40 to 100 show. Put the point first" % (n, where))
        else:
            add("PASS", "Preview", "%d characters (%s)" % (n, where))
        if args.subject and preview.lower() == args.subject.strip().lower():
            add("WARN", "Preview", "repeats the subject line. Use it to add a second reason to open")
    else:
        add("WARN", "Preview", "no preview text. The inbox will show: %s" % (visible[:70] + "..." if visible else "nothing"))

    hrefs = [h for h, _ in p.links]
    if not p.links:
        add("WARN", "Links", "no links at all")
    else:
        empty = [t for h, t in p.links if h in ("", "#") or h.lower().startswith("javascript:")]
        test = [h for h in hrefs if re.search(r"(localhost|127\.0\.0\.1|staging\.|//test\.|\.test/|example\.(com|org|net))", h, flags=re.I)]
        insecure = [h for h in hrefs if h.lower().startswith("http://")]
        short = [h for h in hrefs if domain_of(h).replace("www.", "") in SHORTENERS]
        mismatch = []
        for h, t in p.links:
            shown = re.match(r"^(?:https?://)?((?:[a-z0-9-]+\.)+[a-z]{2,})(?:/\S*)?$", t.strip().lower())
            if shown and domain_of(h) and shown.group(1).replace("www.", "") not in domain_of(h):
                mismatch.append(t.strip())
        add("FAIL" if empty else "PASS", "Links", "%d links, %d empty or '#'%s" % (len(p.links), len(empty), " (%s)" % ", ".join(repr(t[:25]) for t in empty[:3]) if empty else ""))
        if test:
            add("FAIL", "Links", "%d link(s) point at a test or example address, such as %s" % (len(test), test[0][:60]))
        if insecure:
            add("WARN", "Links", "%d link(s) use http, not https" % len(insecure))
        if short:
            add("WARN", "Links", "%d link(s) use a public link shortener, which spam filters distrust" % len(short))
        if mismatch:
            add("WARN", "Links", "link text shows one address and goes to another (%s). Filters read that as phishing" % mismatch[0][:40])

    low = html.lower()
    unsub = any(w in (h + " " + t).lower() for h, t in p.links for w in UNSUB_WORDS)
    unsub_tag = re.search(r"(\{\{|\{%|\*\||%%|\[\[|\{\$)[^}%|\]]{0,40}unsub", low)
    if unsub or unsub_tag:
        add("PASS", "Unsub", "unsubscribe link found in the body")
    else:
        add("FAIL", "Unsub", "no unsubscribe link in the body. Marketing email needs a visible one")

    merge = set()
    for pattern in MERGE_PATTERNS:
        merge.update(m.strip() for m in re.findall(pattern, html))
    if merge:
        shown = sorted(merge)[:6]
        add("INFO", "Merge", "%d merge tag(s): %s. Check each has a fallback for empty fields" % (len(merge), " ".join(shown)))
    found = [w for w in PLACEHOLDERS if re.search(r"\b%s\b" % re.escape(w), visible.lower())]
    if found:
        add("FAIL", "Text", "placeholder text left in: %s" % ", ".join(found))

    if p.images:
        no_alt = sum(1 for a in p.images if "alt" not in a)
        no_width = sum(1 for a in p.images if not a.get("width"))
        http_img = sum(1 for a in p.images if a.get("src", "").lower().startswith("http://"))
        add("WARN" if no_alt else "PASS", "Images", "%d images, %d without an alt attribute" % (len(p.images), no_alt))
        if no_width:
            add("WARN", "Images", "%d image(s) have no width attribute, so Outlook may show them at full size" % no_width)
        if http_img:
            add("WARN", "Images", "%d image(s) load over http and may be blocked" % http_img)
        if len(visible) < 200:
            add("WARN", "Images", "only %d characters of real text. An email that is mostly pictures shows blank when images are off" % len(visible))
    else:
        add("INFO", "Images", "no images")

    for tag in sorted(set(p.banned)):
        add("FAIL" if tag == "script" else "WARN", "Code", "<%s> found. %s" % (tag, "Inboxes remove scripts and may treat the email as unsafe" if tag == "script" else "Most inboxes strip it"))
    if not p.html_lang:
        add("WARN", "Access", "no lang attribute on <html>, so screen readers guess the language")
    if not p.has_title or not p.title_text.strip():
        add("WARN", "Access", "no <title>, which screen readers and browser views use")
    if p.tables_without_role:
        add("WARN", "Access", "%d of %d layout tables lack role=\"presentation\", so screen readers read them as data" % (p.tables_without_role, p.tables))
    if p.small_fonts:
        add("WARN", "Access", "%d place(s) set text under 13 px, hard to read on a phone" % p.small_fonts)
    if "color-scheme" not in low:
        add("INFO", "Dark", "no color-scheme meta tag. Check the email in dark mode by eye")

    print("Email check for %s" % args.html_file.replace("\\", "/").split("/")[-1])
    print()
    for status, area, text in lines:
        print("[%-4s] %-8s %s" % (status, area, text))
    fails = sum(1 for s, _, _ in lines if s == "FAIL")
    warns = sum(1 for s, _, _ in lines if s == "WARN")
    print()
    print("Result      %d to fix before sending, %d to look at" % (fails, warns))
    print("By hand     postal address in the footer, the offer and dates, a test send to Gmail, Outlook and")
    print("            Apple Mail on a phone, dark mode, and one click through on every link.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
