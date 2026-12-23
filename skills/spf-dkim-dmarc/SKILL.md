---
name: spf-dkim-dmarc
description: Set up, check and fix SPF, DKIM and DMARC for a sending domain, with a checker script that reads the live DNS records and a safe path from p=none to p=reject. Use when asked to set up SPF, DKIM or DMARC, check a domain's email authentication or email DNS records, fix an SPF permerror or too many DNS lookups, find a DKIM selector, fix DMARC alignment, meet the Gmail, Yahoo or Outlook bulk sender requirements, fix a bounce that says the sender is not authenticated such as 550 5.7.26 or 550 5.7.515, stop someone spoofing a domain, add BIMI, or when a new email tool asks for DNS records. Run the checker even when the records look simple.
metadata:
  version: 1.0.0
---

# SPF, DKIM and DMARC

Three DNS records decide whether a mailbox provider believes an email came from you. This skill reads the ones a domain has, says what is wrong in plain words, writes the exact records to add, and moves the DMARC policy up without blocking real mail.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. The domain in the From address, and whether marketing mail uses a subdomain.
2. Every service that sends as the domain. Email platform, store, CRM, help desk, invoicing, the office mailboxes.
3. Who can edit DNS and where it is hosted.
4. The DMARC policy today and where the reports go.
5. What started this. A block, a new tool, a warning from a provider or a report of spoofing.

## The method
1. **Run the checker.** It reads SPF, DKIM, DMARC, MX and BIMI over HTTPS and needs nothing installed. Use `python3` where `python` is not found.
   ```
   python scripts/check_email_auth.py example.com
   python scripts/check_email_auth.py example.com --selector k1 --selector s2
   ```
   With no network, or for a domain that is not live yet, paste the records instead. Repeat `--spf-record` when the domain has two SPF records. Write `none` for a record the domain does not have.
   ```
   python scripts/check_email_auth.py example.com --offline --spf-record "v=spf1 include:_spf.example.net ~all" --dmarc-record none
   ```
   To test a new SPF record before publishing it, paste it and leave out `--offline`. The lookups inside each include are then counted over DNS.
   ```
   python scripts/check_email_auth.py example.com --spf-record "v=spf1 include:_spf.example.net include:mail.example.org ~all"
   ```
2. **List every sender.** One row per service with what it sends, the domain it signs with and its bounce domain. A sender left off this list is the one that breaks when the policy tightens.
3. **Fix SPF** using the SPF rules below.
4. **Fix DKIM** using the DKIM rules below.
5. **Publish DMARC at `p=none`** with a report address somebody reads.
6. **Check alignment on a real message** from each sender. Open the message source and read `Authentication-Results`. The checker cannot see this from DNS.
7. **Tighten in steps** with `dmarc-report-analysis`, following the rollout table.

## What each record does
| Record | Where it lives | What it proves | How it usually breaks |
|---|---|---|---|
| SPF | TXT on the bounce domain | This server may send for this domain | Two records, more than 10 lookups, `+all`, a sender left out |
| DKIM | TXT at `selector._domainkey.domain` | The domain signed the message and nobody changed it | Key never published, a 1024 bit key, the tool signing with its own domain |
| DMARC | TXT at `_dmarc.domain` | What to do when neither check passes for the From domain, and where to send reports | No report address, `p=none` left for years, subdomains forgotten |

## SPF rules
- One record per domain. Merge every sender into it.
- Ten DNS lookups at most. `include`, `a`, `mx`, `exists`, `redirect` and `ptr` each cost one, and an include also costs whatever is inside it. `ip4` and `ip6` cost nothing.
- End with `~all` or `-all`. Never `+all`.
- SPF is checked on the bounce address, not on the From address people see. Most email platforms use their own bounce domain, so SPF passes for them and does not match you. That is fine when DKIM matches. A custom bounce domain, which the platform gives you as a CNAME, makes SPF match too.
- Over the limit? Remove services no longer used, move a sender to its own subdomain, and lean on DKIM. Do not paste in a provider's IP addresses by hand, because they change.

## DKIM rules
- Turn on signing with your own domain in every tool. By default many tools sign with theirs, which passes DKIM and still fails DMARC.
- Use 2048 bit keys. Rotate when someone with access leaves, or once a year.
- The selector is in the header of any sent email. `DKIM-Signature: ... d=example.com; s=k1;` means the key is at `k1._domainkey.example.com`.
- A CNAME that points at the platform is normal. It lets the platform rotate the key for you.

## DMARC rollout
```
_dmarc.example.com   TXT   "v=DMARC1; p=none; rua=mailto:dmarc@example.com"
```
| Step | Record | Stay here until |
|---|---|---|
| 1 Watch | `p=none; rua=mailto:...` | Two to four weeks of reports show every sender of yours passing |
| 2 Quarantine a part | `p=quarantine; pct=25` | One week with no real mail sent to spam |
| 3 Quarantine all | `p=quarantine` | One more clean week |
| 4 Reject | `p=reject` | This is the end state. Keep reading reports monthly |

A domain that sends no email at all gets `v=spf1 -all` and `v=DMARC1; p=reject` on day one. Nothing real can break, and nobody can use it to fake you.

## BIMI
BIMI shows your logo beside your emails in some inboxes. It needs DMARC at quarantine or reject for the whole domain, a logo in the SVG Tiny PS format, and for Gmail a mark certificate. It is a brand feature. It does not move mail from spam to the inbox.

## Reading the checker
`PASS` is fine. `WARN` works today and will hurt later. `FAIL` breaks authentication now. `INFO` is something to know. The last lines say whether the bulk sender minimum is met. Exit code 0 means no FAIL, 1 means at least one, 2 means the check could not run.

## Rules that matter
- Never move to quarantine or reject before the reports show every real sender passing. That is how companies block their own invoices.
- Never add a second SPF record. Edit the one that exists.
- Only public records belong in the chat. Never ask for or paste a private DKIM key.
- Propose DNS changes as exact records for the person to add. Do not change DNS yourself.
- DNS changes take time to spread. Check again after the record's TTL has passed.

## Output format
1. Status table. Record, what was found, verdict, fix.
2. Sender list. Service, what it sends, signing domain, bounce domain, passes DMARC or not.
3. The exact DNS records to add, change or delete, in a code block with type, host, value and TTL.
4. The rollout plan with a date for each step.
5. What was not checked.

## Related skills
`dmarc-report-analysis`, `email-deliverability-audit`, `email-warmup`, `email-compliance`.

## Limits
The checker sends only the domain name to a public DNS resolver. It finds DKIM keys only at common selector names unless you give the selector. It cannot see alignment, which needs a real message. Say which of these you did.
