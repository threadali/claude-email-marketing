---
name: email-warmup
description: Plan the warm up of a new sending domain, subdomain or dedicated IP, or a move to a new email platform, with a script that prints the day by day volume ramp and the rules for when to hold. Use when asked how to warm up a domain or an IP, for an email warm up schedule or plan, how many emails to send per day from a new domain, how to move from one email platform to another such as Mailchimp to Klaviyo without landing in spam, how to restart sending after a long gap, or whether a dedicated IP is worth it. Run the script for the schedule.
metadata:
  version: 1.0.0
---

# Email warm up

A mailbox provider trusts a sender it has seen behave well over time. A new domain or IP has no history, so full volume on day one looks like a spammer who just moved in. This skill decides what needs warming, builds the ramp, and sets the rules for when to slow down.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. What is new. A domain, a subdomain, a dedicated IP, a platform, or a restart after a pause.
2. The daily volume to reach and the largest single send planned.
3. List size by engagement. How many opened or clicked in the last 30, 90 and 180 days.
4. The split by mailbox provider. `email-list-hygiene` has a script that counts it.
5. The date of the first send that must not fail, such as a launch or a sale.

## The method
1. **Decide what needs warming** with the table below.
2. **Get authentication right before the first email.** Run `spf-dkim-dmarc` on the new domain. A warm up on broken authentication builds nothing.
3. **Build the schedule.** Use `python3` where `python` is not found.
   ```
   python scripts/warmup_schedule.py --target 40000
   python scripts/warmup_schedule.py --target 40000 --engaged-30 9000 --engaged-90 21000
   python scripts/warmup_schedule.py --target 40000 --start 100 --growth 1.3 --days-per-step 2
   ```
4. **Send to the most engaged people first.** Widen to older contacts only as the volume grows. The script names the audience for each day.
5. **Send every day at a steady hour,** starting with the mail people want most. Welcome emails, order updates and the newsletter with the best click rate.
6. **Watch each day by provider** and apply the stop rules.
7. **Finish, then stay steady.** A domain that goes silent for a month needs a short warm up again.

## What needs warming
| Change | Warm up | Why |
|---|---|---|
| New domain or subdomain on a shared IP pool | Yes, for the domain | Providers score the domain. The shared IPs have a history, your domain has none |
| New dedicated IP | Yes, for the IP and the domain | No history at all |
| New platform, same domain, shared pool | A short one, one to two weeks | Part of the domain's reputation carries over. The new IPs and signature are unknown with your name on them |
| Restart after 30 days or more of silence | A short one | Reputation fades when no mail arrives |
| Steady volume under about 100,000 emails a month | Stay on the shared pool | Too little mail to hold a dedicated IP's reputation. This is a common line used by email platforms, not a law |

## Worked example
```
$ python scripts/warmup_schedule.py --target 40000
Warm up schedule to 40,000 emails a day
Start 200, grow by 1.5 at each step, 1 day(s) per step

Day       Send up to   Running total  Send to
1         200          200            Opened or clicked in the last 30 days
2         300          500            Opened or clicked in the last 30 days
3         450          950            Opened or clicked in the last 30 days
4         675          1,625          Opened or clicked in the last 30 days
5         1,012        2,637          Opened or clicked in the last 30 days
6         1,519        4,156          Opened or clicked in the last 30 days
7         2,278        6,434          Opened or clicked in the last 30 days
8         3,417        9,851          Opened or clicked in the last 30 days
9         5,126        14,977         Opened or clicked in the last 30 days
10        7,689        22,666         Opened or clicked in the last 30 days
11        11,533       34,199         Opened or clicked in the last 90 days
12        17,300       51,499         Opened or clicked in the last 90 days
13        25,949       77,448         Everyone inside your sunset window
14        38,924       116,372        Everyone inside your sunset window
15        40,000       156,372        Everyone inside your sunset window

Length                15 days, about 3 week(s), 15 steps
Per provider          Split each day in the same shares as your list (Gmail, Microsoft, Yahoo, Apple).
                      Never send a whole day to one provider.
Stop rules            Hold the same volume for two days, or drop back one step, when any of these happen
                      hard bounces over 2 percent of a send
                      spam complaints at 0.1 percent or more
                      a provider defers or blocks mail (4xx or 5xx replies that name rate or reputation)
                      opens or clicks at one provider fall sharply against the others
After the last day    Keep volume steady. A gap of 30 days or more means a short warm up again.
```
A slower ramp is safer. For a list that has not been mailed in months, or a first dedicated IP, use `--growth 1.3 --days-per-step 2`.

## Moving to a new email platform
1. Export every suppression list from the old platform. Unsubscribes, hard bounces and complaints. Import them before the first send. Emailing someone who unsubscribed on the old platform is a legal problem and a complaint.
2. Set up authentication for the new platform and keep the old platform's records until its last email has gone.
3. Move automated emails first. Welcome and order emails get the most clicks and warm the new setup best.
4. Switch each automated email off in the old platform on the day it goes live in the new one, so nobody gets both.
5. Move campaigns last, following the schedule.
6. Rebuild the sign up forms, the preferences page and the unsubscribe link, then test each one.
7. When the old platform is silent, remove its entry from SPF and its DKIM keys.

## Rules that matter
- A warm up cannot rescue a bad list. Clean the list first.
- Pools that trade fake opens between mailboxes are not a warm up. They prove nothing about your real readers and mailbox providers act against them.
- Never spread volume across many domains to slip under limits. Providers treat that as a spammer's move.
- Keep order and password emails on a separate subdomain or stream from marketing, so one cannot sink the other.
- The schedule is a plan. The stop rules outrank it every day.
- Never promise a date by which mail will reach the inbox.

## Output format
1. What needs warming and why, in two sentences.
2. The schedule from the script, with the audience for each phase.
3. A daily watch sheet with the columns Day, Sent, Delivered, Hard bounces, Complaints, Clicks and Notes, by provider.
4. The stop rules.
5. The migration checklist when a platform is changing.
6. What you could not check, such as real engagement counts.

## Related skills
`spf-dkim-dmarc`, `email-list-hygiene`, `email-deliverability-audit`, `email-segmentation`.

## Limits
The starting volume, the growth rate and the stop numbers are common starting points, not provider rules. Say which numbers the person gave and which are defaults.
