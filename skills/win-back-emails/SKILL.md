---
name: win-back-emails
description: Write win back and re engagement emails for subscribers who stopped clicking and customers who stopped buying, and decide who gets them, how many, and when to stop mailing for good. Use when asked for a win back email or campaign, a re engagement email series, how to wake up inactive, dormant or dead subscribers, a lapsed customer email, a we miss you email, a last chance before we unsubscribe you email, or emails to send to people who have not opened in months. For the rule on when to stop mailing inactive people, see email-list-hygiene.
metadata:
  version: 1.0.0
---

# Win back emails

Some people who went quiet will come back if you give them a reason. Most will not, and continuing to mail them hurts delivery to everyone else. This skill writes the series that finds out which is which, and then makes sure the mail really stops.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. Which group this is. Subscribers who stopped engaging, customers who stopped buying, or cancelled accounts.
2. How "inactive" is defined today, and how often you send.
3. The usual gap between orders, for customer win back.
4. How many people are in the group and how long they have been silent.
5. Whether an offer is allowed and what the margin can bear.

## The method
1. **Split the groups.** They have different triggers and different emails.
2. **Set the trigger** from the trigger table.
3. **Cut off the very old.** Anyone silent for more than a year is not mailed in this series. They are suppressed, or handled as an old list with `email-list-hygiene`.
4. **Write the series,** four emails at most.
5. **Send in small batches.** This is the riskiest group on the list. Never the whole group in one day, never during a warm up.
6. **Sort the results.** A click means back to normal mail. Silence means suppressed.
7. **Make it permanent.** Turn the series into a flow, so nobody stays silent on the list for long again.

## Triggers
| Group | Trigger | Starting point |
|---|---|---|
| Quiet subscribers | No click, purchase or visit within the sunset window | 90 to 180 days for a weekly sender |
| Lapsed customers | Time since last order passes the usual gap | 1.5 to 2 times the median gap between orders |
| Cancelled accounts | Some weeks after cancelling, once the reason is known | 30 to 60 days |

## The series
| # | When | Job |
|---|---|---|
| 1 | At the trigger | Remind them what they signed up for. The best thing since they left. One link |
| 2 | 4 to 7 days later | Ask. What changed? Offer fewer emails or other topics through a preferences link |
| 3 | 7 days later | The offer, if you use one, with a real end date |
| 4 | 7 days later | The last email. "We will stop emailing you unless you click here." Then stop |

## Worked example
Email 4 for a made up seed shop. This shows the shape of the output.

```
From      Maya at Green Row Seeds
Subject   Should we stop emailing you?
Preview   One click keeps you on the list

Hi Sam,

You have not opened our emails for a while, and we do not want to clutter your inbox.

If you still want the Thursday sowing notes, click here and nothing changes.

[Keep me on the list]

If we do not hear from you by 30 April, we will take you off. You can always sign up
again at greenrowseeds.example.

Maya
Green Row Seeds, 12 Market Lane, Leeds LS1 1AA
Unsubscribe
```
Why it works. It is honest about what happens next, the choice takes one click, and there is no guilt.

## Rules that matter
- Keep the promise in the last email. People who did not click are suppressed on the date given.
- Suppressed is not deleted. The address stays on the suppression list so it is not imported again, and the person can sign up again themselves.
- An offer comes third, not first, and goes only to people with an order history where the margin allows.
- No guilt, no "we are sad", no fake personal notes.
- Opens are a weak signal. Count a click, a purchase or a login as coming back.
- Watch complaints on every batch and stop the series if they reach 0.1 percent.
- Never promise how many people will come back.

## Output format
1. The groups with their size and trigger.
2. Series table. Email, timing, job, subject, preview text.
3. Full draft of every email.
4. The batch plan. How many per day and the stop rule.
5. What happens to each outcome. Clicked, bought, silent, complained.
6. The flow setup so it runs by itself from now on.

## Related skills
`email-list-hygiene`, `email-segmentation`, `post-purchase-emails`, `email-subject-lines`, `email-deliverability-audit`.

## Limits
Say how inactivity was measured. Where only opens are available, say that some active readers will look inactive and some inactive ones will look active.
