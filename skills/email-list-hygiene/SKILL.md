---
name: email-list-hygiene
description: Clean an email subscriber list and keep it clean, with bounce and complaint handling, a sunset policy for people who stopped engaging, a plan for old lists, and a script that checks a CSV export for bad addresses, duplicates, typos, role accounts and inactive contacts. Use when asked to clean, scrub, verify or validate an email list, reduce bounces, write a sunset policy, decide what to do with subscribers who never open and when to remove them, handle an old or imported list, check a list before sending, avoid spam traps, or decide whether a bought list can be used. Covers email lists only, not general CRM or contact data cleanup. Run the script when a file is supplied.
metadata:
  version: 1.0.0
---

# Email list hygiene

A list decays every month. People change jobs, abandon mailboxes and lose interest, and mailbox providers judge you by how the whole list reacts. This skill finds what to remove, sets the rules that keep it clean, and is honest that the list will get smaller.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. Where each part of the list came from. Site forms, checkout, events, imports, giveaways, anything bought.
2. List size, and when it was last mailed and last cleaned.
3. The export on hand and its columns. Email, sign up date, last open, last click, last order.
4. Recent numbers. Hard bounce rate, complaint rate and unsubscribes per send.
5. How often you send, which sets how fast someone counts as inactive.

## The method
1. **Sort the list by source** and rate each source with the source table.
2. **Run the list check** on an export. It needs nothing installed and the file stays on your machine. Use `python3` where `python` is not found.
   ```
   python scripts/list_check.py subscribers.csv
   python scripts/list_check.py subscribers.csv --last-engaged-column "Last Open" --today 2026-01-15
   python scripts/list_check.py subscribers.csv --write-clean clean.csv --write-removed removed.csv
   ```
3. **Remove what must go** with the removal table. With a date column, the clean file carries an `engagement` column to filter on.
4. **Set the bounce and complaint rules** in the email platform, so removal happens without anyone remembering.
5. **Write the sunset policy.** Who counts as inactive, what they get, and when mail stops.
6. **Deal with old lists** using the old list plan.
7. **Fix the entrance.** A clean list with a leaky form is dirty again in a quarter.

## Sources
| Source | Risk | Rule |
|---|---|---|
| Form on your own site, confirmed by a click | Low | Keep |
| Form on your own site, not confirmed | Medium. Typos and bots get in | Add a typo check and bot protection. Confirm by email if bounces are high |
| Checkout, with an unticked box the buyer ticked | Low | Keep |
| Giveaways, co registration, lead ads | High. People wanted the prize | Confirm by email before adding to the main list |
| Imports from a CRM, old platform or spreadsheet | Unknown | Treat as an old list |
| Bought, rented or scraped | Not usable | Do not send. No cleaning turns it into consent |

## What to remove
| What | Action |
|---|---|
| Hard bounce, the address does not exist | Suppress at once and for good |
| Soft bounce, such as a full mailbox | Retry. Suppress after 3 to 5 in a row |
| Spam complaint | Suppress at once and for good |
| Unsubscribe | Suppress at once. Two days is the outer limit |
| Bad syntax, duplicates, throwaway domains, test addresses such as anything at example.com | Remove |
| Likely typo, such as gmial.com | Do not rewrite it. Ask the person at next login, or let it bounce once |
| Role address, such as info@ or sales@ | Keep when it signed up, and watch its complaints |
| No engagement inside the sunset window | Win back series, then suppress |

## Worked example
A made up list of 4,368 rows through the script, unedited.

```
$ python scripts/list_check.py subscribers.csv --last-engaged-column "Last Open" --today 2026-01-15
Email list check for subscribers.csv
Rows read                 4,368 (email column 'Email')
Safe to keep              4,224 (96.7%)
Remove before sending     144 (3.3%)
  empty                   4
  bad syntax              8
  duplicate               61
  likely typo             38
  throwaway domain        14
  test domain             19
  bad syntax examples     mary@@example.com | tom@example | @example.org | kim@example..com | lee@
  typo gmial.com          23, probably gmail.com (ask the person, do not rewrite it yourself)
  typo hotmial.com        9, probably hotmail.com (ask the person, do not rewrite it yourself)
  typo yahooo.com         6, probably yahoo.com (ask the person, do not rewrite it yourself)
Role addresses kept       24 (0.6%). Shared inboxes such as info@ complain more. Suppress or watch them

Mailbox providers in the kept list
  Gmail                   2,235 (52.9%)
  Other domains           699 (16.5%)
  Microsoft               620 (14.7%)
  Yahoo and AOL           446 (10.6%)
  Apple                   224 (5.3%)
  top domains             gmail.com 2,235, yahoo.com 368, outlook.com 348, hotmail.com 272, icloud.com 224

Last engaged (column 'Last Open', counted from 2026-01-15)
  0 to 30 days            1,653 (39.1%)
  31 to 90 days           806 (19.1%)
  91 to 180 days          539 (12.8%)
  181 to 365 days         517 (12.2%)
  over 365 days           410 (9.7%)
  never                   299 (7.1%)
Sunset candidates         1,226 (29.0%) have not engaged in 180 days or ever. Send them a last
                          win back series, then stop mailing the ones who stay silent.

Not checked               whether each mailbox exists, spam traps, and consent. This is a syntax and
                          list shape check only.
```
How to read it. 144 rows go before any send. The larger finding is the 1,226 people who have been silent for half a year or more. They are where complaints and spam traps come from, and they get one win back series, not the weekly newsletter.

## Sunset policy
| Sending rhythm | Slow down after | Win back, then stop after |
|---|---|---|
| Daily or several times a week | 60 days silent | 120 days |
| Weekly | 90 days silent | 180 days |
| Monthly or less | 6 months silent | 12 months |

These are starting points. Count clicks, purchases, logins and site visits as engagement where you have them. Opens alone are a weak signal, because Apple Mail opens every message by machine.

## Old lists
A list that has not been mailed for a year or more is the riskiest thing you can send to.
1. Run the list check. Then put the list through a verification service, because the script cannot tell whether a mailbox still exists.
2. Send a short confirm email, newest sign ups first, in small daily batches.
3. Keep only the people who click to stay. Suppress the rest.
4. Never mix this with a warm up or a launch.

## Fix the entrance
A typo check on the form that suggests gmail.com for gmial.com. Bot protection, with a hidden field first and a challenge when under attack. Confirmation by email for risky sources. One unticked consent box with plain wording. A welcome email within minutes, which also proves the address works.

## Rules that matter
- Never buy, rent or scrape a list, and never mail one someone else did.
- Spam traps cannot be found one by one. You lower the risk through sources and the sunset policy, and no service can remove them for you.
- Suppression lists are kept for good and carried to every new platform.
- Never rewrite an address you think is a typo. The person owns the fix.
- Say plainly that the list will shrink and that this is the point. A smaller list that clicks beats a larger one that does not.
- The exports hold personal data. Work on them locally and never paste a list into a chat or a public tool.

## Output format
1. The counts from the script.
2. The removal plan. What goes, how many, and why.
3. The sunset policy for this sending rhythm, with the segments defined in the platform's terms.
4. The entrance fixes.
5. What the list will look like after. Size, share by provider, and what was not checked.

## Related skills
`win-back-emails`, `email-segmentation`, `email-deliverability-audit`, `email-list-building`, `email-compliance`.

## Limits
The script checks syntax and list shape. It does not test mailboxes, find spam traps or prove consent. Its lists of throwaway and typo domains are short and cover the common cases only.
