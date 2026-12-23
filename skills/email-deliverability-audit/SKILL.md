---
name: email-deliverability-audit
description: Find out why emails go to spam and return the fixes in order, across authentication, the Gmail, Yahoo and Outlook bulk sender rules, list quality, sender reputation, sending pattern and content. Use when asked why emails are going to spam or junk, for an email deliverability audit or checkup, why opens or clicks fell across every send, why bounces or spam complaints rose, why Gmail, Outlook or Yahoo defers, rate limits or blocks mail, what a bounce message means, how to check sender reputation or inbox placement, or for a check before a big send.
metadata:
  version: 1.0.0
---

# Email deliverability audit

Mail lands in spam for a small number of reasons, and they have an order. This skill checks them in that order, shows the evidence for each, and returns a ranked fix list instead of a page of tips.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. The sending domain, the exact From address, and every tool that sends as that domain. Email platform, store, CRM, help desk, invoices, the team's own mailboxes.
2. What went wrong and since when. Spam folder, bounces, blocks, or a fall in clicks, and at which mailbox provider.
3. Volume and rhythm. Emails per day or week, and any recent jump, new domain, new tool or new list.
4. Where the list came from and when it was last cleaned.
5. The numbers on hand. Sent, delivered, bounced, complaints and clicks, by provider if the tool shows it, and any bounce message word for word.

## The method
1. **Name the symptom exactly.** Spam folder, promotions tab, bounced, deferred and "nobody opens" are five different problems. Use the symptom table to pick where to look first.
2. **Check authentication.** Run the checker from `spf-dkim-dmarc` on the From domain. Then open one delivered message, choose "Show original" or "View source", and read the `Authentication-Results` header. All three of `spf`, `dkim` and `dmarc` should say pass, and the DKIM domain should be the From domain.
3. **Check the bulk sender rules.** Go through the rules table line by line. One missing line is enough for a block.
4. **Check the list.** Source, age, consent, bounce rate and how inactive people are handled. `email-list-hygiene` has the method and a script.
5. **Check reputation.** Google Postmaster Tools for spam rate and compliance status. Microsoft SNDS for dedicated IPs. Yahoo Sender Hub. A blocklist lookup for the sending IP and domain. Complaint rate by provider.
6. **Check the sending pattern.** Sudden jumps, long silences, a new domain or IP that went straight to full volume. `email-warmup` has the ramp.
7. **Check content last.** Link domains that differ from the sender, public link shorteners, image only emails, misleading subjects, a missing unsubscribe link. `email-qa` has a linter.
8. **Rank the fixes** by how much mail each one affects and how fast it can be done.

## Symptom to first check
| Symptom | Most likely cause | Look first at |
|---|---|---|
| Spam folder at every provider | Authentication missing or broken, or a new domain sending volume cold | Steps 2 and 6 |
| Spam folder at one provider only | Reputation at that provider. Complaints or low engagement there | Step 5, for that provider |
| Promotions or Updates tab | Not a fault. It is marketing mail and the inbox says so | Nothing to fix. Measure clicks and sales |
| Hard bounces rising | Old, bought or badly collected addresses | Step 4 |
| Deferred with a 4xx reply that names rate or reputation | Volume is ahead of reputation | Step 6 |
| Refused with a 5xx reply that names authentication or policy, such as 550 5.7.26 at Gmail or 550 5.7.515 at Outlook | SPF, DKIM or DMARC missing, failing or not aligned | Step 2 |
| Opens fall while clicks hold | Measurement. Apple Mail Privacy Protection and image blocking move opens | Not a deliverability problem |
| Opens and clicks both fall at one provider | Spam placement at that provider | Step 5 |

## The bulk sender rules
| Rule | Applies to | What passes |
|---|---|---|
| SPF or DKIM | Every sender | At least one passes |
| SPF and DKIM and DMARC | Senders of about 5,000 or more emails a day to Gmail, Yahoo or Outlook.com inboxes | All three in place, DMARC at `p=none` or stronger |
| Alignment | The same senders | The From domain matches the SPF domain or the DKIM domain |
| One click unsubscribe | Marketing mail to Gmail and Yahoo from those senders | `List-Unsubscribe` and `List-Unsubscribe-Post` headers, plus a visible link in the body. Requests honoured within 2 days |
| Spam complaint rate | Every sender | Under 0.1 percent in Postmaster Tools, and never 0.3 percent |
| TLS and reverse DNS | Every sender | Mail sent over TLS. The sending IP has a PTR record that matches its host name |

Gmail has refused more of the mail that misses these rules since November 2025. Outlook.com has enforced its version since May 2025.

## Reading the header of a delivered message
```
Authentication-Results: mx.google.com;
  dkim=pass header.i=@example.com header.s=k1;
  spf=pass smtp.mailfrom=bounces.example.com;
  dmarc=pass (p=NONE) header.from=example.com
```
`header.i` is the domain that signed. `smtp.mailfrom` is the domain SPF was checked on. `header.from` is what the reader sees. DMARC passes when the first or the second matches the third.

## Rules that matter
- Authentication comes before wording. No change of subject line rescues mail that fails DMARC.
- A promotions tab placement is delivery, not a fault. Never present it as one.
- Lists of "spam trigger words" explain almost nothing. Filters weigh who sends and how readers react far above single words.
- Seed tests and spam score tools are hints. Clicks and complaints by provider are the evidence.
- A bought, rented or scraped list cannot be warmed or cleaned into a good one. Say so plainly.
- Never promise inbox placement. Nobody outside the mailbox provider controls its filter.
- Anything you did not see is marked "not checked". Do not guess a cause to fill a gap.

## Output format
1. Verdict in three sentences. The main cause, how sure you are, and the first fix.
2. Evidence table with the columns Check, Result (pass, fail or not checked), Evidence and Fix.
3. Ranked fix list. Fix, who does it (DNS, email platform or marketing), effort, and what it should change.
4. What to watch for the next 14 days and the numbers that mean it worked.
5. What was not checked and what you need to check it.

The full list of checks, by area, is in `references/audit-checklist.md`.

## Related skills
`spf-dkim-dmarc`, `dmarc-report-analysis`, `email-list-hygiene`, `email-warmup`, `email-compliance`, `email-qa`.

## Limits
Say which records you read live, which numbers the person supplied, and which dashboards you could not see. Cold outreach to people who never signed up has its own limits and risks and is not covered here.
