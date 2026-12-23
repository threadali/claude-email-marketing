---
name: email-segmentation
description: Split an email list into segments worth sending different emails to, by engagement, lifecycle stage, purchase history and stated interest, with a script that builds RFM customer segments from an orders export. Use when asked how to segment an email list, for email segment ideas, RFM analysis or RFM segmentation, who the best or VIP customers are, who to leave out of a send, how to personalise emails beyond the first name, or how to define segments in Klaviyo, Mailchimp or another platform. Run the script when an orders file is supplied.
metadata:
  version: 1.0.0
---

# Email segmentation

Sending everything to everyone is why lists go quiet. Segments fix that only when each one gets something different. This skill builds a small set of segments from data you already have, defines each one exactly, and says what each should receive.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. The business and how often it emails.
2. The data on each contact. Sign up date and source, clicks, orders, product use, answers to questions.
3. The email platform and how it defines segments.
4. The segments that exist today and how they are used.
5. What would be sent differently if the segments existed.

## The method
1. **Start with engagement.** Four tiers every list needs.
2. **Add lifecycle stage.** Subscriber, first time buyer, repeat buyer, lapsed.
3. **For a store, run RFM** on an orders export. The script needs nothing installed and the file stays on your machine. Use `python3` where `python` is not found.
   ```
   python scripts/rfm_segments.py orders.csv --today 2026-01-15
   python scripts/rfm_segments.py orders.csv --customer-column Email --date-column "Created at" --amount-column Total
   python scripts/rfm_segments.py orders.csv --recency-days 14,30,60,120 --write segments.csv
   ```
4. **Add interest** only where you would send something different. Product category, role, topic chosen at sign up.
5. **Apply the worth it test** to every segment.
6. **Define each segment exactly,** in the conditions the platform uses.
7. **Set who is left out** of each kind of send.
8. **Look again each quarter** and delete segments nobody mails.

## Engagement tiers
| Tier | Starting definition for a weekly sender | Gets |
|---|---|---|
| Active | Clicked or bought in the last 30 days | Everything |
| Warm | Clicked or bought 31 to 90 days ago | Most campaigns |
| Cooling | 91 to 180 days ago | Only the best campaigns |
| Sunset | More than 180 days ago | The win back series, then nothing |

Use clicks, orders, logins and site visits where you have them. Opens alone mislead, because Apple Mail opens messages by machine.

## Worked example
A made up store's orders through the script, unedited.

```
$ python scripts/rfm_segments.py orders.csv --today 2026-01-15
RFM segments for orders.csv
Customers 2,600, orders 5,533, revenue 433,953, counted from 2026-01-15
Recency bands (days)  5 is up to 30, 4 up to 90, 3 up to 180, 2 up to 365, 1 is older
Frequency bands       1, 2 and 3 orders score 1, 2 and 3. 4 or 5 orders score 4. 6 or more score 5

Segment    Customers  Share    Revenue Rev share Orders each Days since last  Send them
Champions        151   5.8%     71,480     16.5%         6.0     40 (median)  Early access, referral ask, review ask. No discounts
Loyal            294  11.3%     90,697     20.9%         4.0     97 (median)  Cross sell, loyalty perks, ask what they want next
New              621  23.9%     48,868     11.3%         1.0     43 (median)  Welcome and how to use it, then the second purchase nudge
Promising        324  12.5%     50,608     11.7%         2.0     61 (median)  Second or third order nudge, bundles, replenishment reminder
Cooling          329  12.7%     26,245      6.0%         1.0    131 (median)  One reason to come back before they lapse
At risk          218   8.4%     81,048     18.7%         4.7    304 (median)  Win back series now, they were your regulars
Lapsed           663  25.5%     65,008     15.0%         1.3    317 (median)  One win back series, then stop mailing the silent ones

How the grid works    Recency 4 or 5 with 4 plus orders is Champions, 3 orders Loyal, 2 Promising, 1 New.
                      Recency 3 with 3 plus orders is Loyal, 2 Promising, 1 Cooling.
                      Recency 1 or 2 with 3 plus orders is At risk, fewer is Lapsed.
```
How to read it. Champions and Loyal are 17 percent of customers and 37 percent of revenue, so they get early access and no discounts. The 218 At risk customers once ordered four or five times each and have been gone for ten months. They are worth more than the 663 Lapsed and get the win back series first. The 621 New customers decide next year's numbers, and the job there is the second order.

## The worth it test
A segment stays only when all three are true.
1. It is large enough to matter for this list.
2. You will send it a different message, at a different time or at a different rhythm.
3. It can be defined from data you really hold.

Five segments in use beat thirty on a slide.

## Who to leave out
| Send | Leave out |
|---|---|
| Any campaign | Unsubscribed, bounced, complained, and the sunset tier |
| A sale | People who bought that item in the last few days, and anyone with an open complaint |
| A discount | Champions, who buy without one, unless it is a thank you |
| A win back | Anyone active in the last 30 days |
| Anything during a welcome flow | New subscribers in their first few days |

## Rules that matter
- Do not guess at sensitive facts about people, such as health, money trouble or family events, and do not build segments on them.
- Every personal field needs a fallback for contacts where it is empty.
- The recency bands must fit how often people rebuy. A mattress store and a coffee store cannot share them.
- Orders exports hold personal data. Work on them locally and never paste them into a chat or a public tool.
- Segments are proposals until the person confirms them. Nothing is created in the platform for them.

## Output format
1. Segment table. Name, exact definition, size, share of revenue where known, what they get, how often.
2. The script output when an orders file was supplied.
3. The leave out rules for each kind of send.
4. The first three emails that only make sense because of these segments.
5. Data that is missing and what it would make possible.

## Related skills
`email-list-hygiene`, `win-back-emails`, `post-purchase-emails`, `email-marketing-plan`, `email-performance-report`.

## Limits
The script scores recency and order count on fixed bands, and reports money without scoring it. Say which bands you used and why. Segment sizes come from the file supplied and are only as current as that export.
