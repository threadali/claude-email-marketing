---
name: email-performance-report
description: Read email campaign and flow results and report what worked, what to change and whether a difference is real, using clicks, orders, revenue per recipient, unsubscribes, bounces and complaints, with opens treated as a rough signal. Use when asked for an email marketing report or a monthly email review, to analyse campaign results, what a good open rate or click rate is, how to measure email after Apple Mail Privacy Protection, which email metrics matter, or how to A/B test emails and read the result.
metadata:
  version: 1.0.0
---

# Email performance report

Email dashboards lead with open rate, which is the least reliable number on the page. This skill reads results in an order that keeps you honest. Health first, then clicks and sales, each compared with your own history, and it ends with decisions.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. The period, and the period to compare it with.
2. The numbers for each campaign and each flow. Sent, delivered, opens, clicks, orders or goals, revenue, unsubscribes, hard and soft bounces, complaints.
3. Who each email went to.
4. How orders are credited to email. The window, and whether it counts clicks only or opens too.
5. Anything that changed. The list, the platform, the sending domain, the frequency.

## The method
1. **Check health first** with the health table. A health problem outranks every result below it.
2. **Read results** on clicks, orders and revenue per recipient.
3. **Compare like with like.** A sale against past sales, a newsletter against past newsletters, the same segment each time. Your own history, not an industry average.
4. **Keep flows and campaigns apart.** Flows go to people who just did something and will always look better.
5. **Find the reason** behind the best and the worst. Audience, offer, subject, timing, or placement at one mailbox provider.
6. **Decide.** Keep, change, test or stop, for each finding.
7. **Plan the next tests** with the test rules.

## Health
| Number | How it is counted | How to read it |
|---|---|---|
| Delivered rate | Delivered divided by sent | A fall means list or reputation trouble |
| Hard bounce rate | Hard bounces divided by sent | Above 2 percent on a send, stop and clean the list. This is a common platform warning line |
| Spam complaint rate | Complaints divided by delivered | Keep it under 0.1 percent. Gmail's line you must never reach is 0.3 percent |
| Unsubscribe rate | Unsubscribes divided by delivered | Watch the trend by type of email. A jump means the wrong content or too many sends |

Email platforms undercount Gmail complaints, because Gmail does not report each one back to them. Read the Gmail spam rate in Google Postmaster Tools.

## Results
| Number | How it is counted | How to read it |
|---|---|---|
| Click rate | People who clicked divided by delivered | The main sign of interest. Security scanners on work mail can click links by machine and lift it |
| Orders or goals per email | Orders divided by delivered | Depends on the credit window. Always state the window |
| Revenue per recipient | Revenue divided by delivered | The fairest way to compare emails sent to lists of different sizes |
| Open rate | Opens divided by delivered | Apple Mail opens messages by machine. Use it for trends on the same list, never as proof |
| Net list growth | New contacts minus unsubscribes, bounces, complaints and sunset | Per month. Growth with falling clicks is not growth |

## What is a good open rate
There is no honest single answer. Published averages differ by industry, by platform and by how each counts machine opens. Compare this month with your own last six, for the same kind of email to the same kind of people. A click rate that holds while open rate moves usually means the counting changed, not the readers.

## Test rules
- One change at a time, with a random split.
- Choose the deciding number before sending. Clicks or orders, not opens.
- A small list cannot show a small difference. When two versions end close together, call it no result.
- For a flow, hold a small random group out of it for a few weeks. The gap in orders between the two groups is what the flow really earns.
- Write every result down, including the flat ones.

## Rules that matter
- Never invent a benchmark. If a comparison number did not come from this account or a named source, leave it out.
- Say how orders were credited. Revenue credited to email on a wide window with opens included is inflated.
- A result from one send is a hint. A result that repeats is a finding.
- Report losses and flat results with the same care as wins.
- Never promise a lift.

## Output format
1. Verdict in three sentences. Health, the main win, the main problem.
2. Health table against the last period.
3. Results table by campaign and by flow, against the last period.
4. Three things that worked and three that did not, each with its evidence.
5. Decisions. Keep, change, test or stop.
6. The tests for next month, each with its deciding number.
7. What the data cannot show. Missing numbers, credit rules, machine opens and clicks.

## Related skills
`email-deliverability-audit`, `email-segmentation`, `email-subject-lines`, `email-marketing-plan`.

## Limits
Say which numbers were supplied and which were missing. Without results by mailbox provider, spam placement at one provider cannot be ruled out. Sample size sums for tests belong to a testing calculator and are not done here.
