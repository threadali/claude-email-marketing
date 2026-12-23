---
name: post-purchase-emails
description: Write post purchase email flows that turn a first order into a second one, covering the thank you, how to use the product, the check in, review and referral requests, cross sell and reorder reminders. Use when asked for post purchase emails, a thank you email after an order, a review request email, when to ask for a review, replenishment or reorder reminder emails, cross sell or upsell emails, a customer follow up sequence, or how to get repeat purchases with email.
metadata:
  version: 1.0.0
---

# Post purchase emails

The cheapest sale is the second one to a customer who was happy with the first. Most stores send an order confirmation and then nothing until the next promotion. This skill plans what goes out between the order and the reorder, and writes each email.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. What is sold and how long it takes to arrive.
2. How the product is used and how long it lasts before a reorder makes sense.
3. The usual gap between a first and a second order, from the order history.
4. Where reviews are collected and what the review platform allows.
5. What goes well with what, from real orders.

## The method
1. **Separate the two kinds of mail.** Order and delivery notices are transactional and go to every buyer. Everything else here is marketing and follows consent.
2. **Set the timing from delivery,** not from the order date, wherever the platform knows the delivery date.
3. **Pick the emails** from the table that fit this product.
4. **Take timings from your own data.** The median days between first and second order sets the reorder reminder. `email-segmentation` has a script that reads an orders export.
5. **Route unhappy buyers to support** before any review request reaches them.
6. **Write each email** with one job.
7. **Set exits.** A new order restarts the flow from the top with the new product.

## The emails
| Email | When | Job |
|---|---|---|
| Thank you | Right after the order confirmation | What happens next and how to get help. Not a sales email |
| Getting the most from it | On delivery, or 2 to 3 days after | How to use it, how to care for it, the mistake new buyers make |
| Check in | A few days after delivery | One question. Is everything as expected? A "no" goes to support |
| Review request | Once they have had time to use it | One tap to rate. Ask for a photo. Say how long it takes |
| Goes well with | 2 to 3 weeks after | The thing most buyers of this product buy next |
| Reorder reminder | Shortly before it runs out | Reorder in one click, timed from real use |
| Come back | When they pass the usual gap between orders | A reason to return. Hands over to `win-back-emails` if it fails |

## Review requests
- Ask after the product has been used, not when it ships.
- Ask every buyer. Sending the request only to happy customers, or rewarding only good reviews, breaks the rules of review platforms and consumer law in several countries.
- One question first, then the review form. A buyer who answers "not happy" gets a person, not a form.
- A reward for leaving any honest review can be allowed. Check the platform's rules and say so in the email.

## Rules that matter
- No promotions inside order confirmations beyond what the law in the reader's country allows. Keep them clean.
- Cross sell from what real customers bought together, not from what you want to clear.
- A reorder reminder that arrives after the buyer has already reordered is worse than none. Check for a recent order first.
- Do not ask for a review, a referral and a second purchase in one email.
- Never write reviews, edit them or suggest wording to the customer.
- Never promise a repeat purchase rate.

## Output format
1. Flow table. Email, timing, trigger, job, subject, preview text, exit rule.
2. Full draft of every email.
3. The timings and where each came from. Your data, or a starting point to replace.
4. The support hand off for unhappy buyers.
5. What to measure. Second order rate within the usual gap, review rate, and clicks per email.

## Related skills
`abandoned-cart-emails`, `win-back-emails`, `email-segmentation`, `email-subject-lines`, `email-compliance`.

## Limits
Say whether the timings came from the order history or are defaults. Review rules differ by platform and country, so name the ones you checked.
