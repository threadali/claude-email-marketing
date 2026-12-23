---
name: abandoned-cart-emails
description: Write abandoned cart, abandoned checkout and browse abandonment email flows for an online store, with timing, the job of each email, a rule for discounts and full drafts. Use when asked for abandoned cart emails, a cart recovery email flow or sequence, checkout abandonment emails, browse abandonment emails, how many cart reminders to send and when, whether to put a discount in a cart email, or to recover more carts in Shopify, WooCommerce, Klaviyo or another store platform.
metadata:
  version: 1.0.0
---

# Abandoned cart emails

Someone who reached checkout wanted the product. Something stopped them, and it is usually small. A surprise delivery cost, a doubt, a phone call. This skill builds the three recovery flows, writes each email, and keeps discounts from training shoppers to walk away.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. The store platform and which triggers it offers. Checkout started, added to cart, product viewed.
2. Average order value and margin, which decide whether any discount is affordable.
3. Why shoppers leave, if known. Delivery cost, payment options, trust, price.
4. The discount policy today and whether codes can be single use.
5. Where the shoppers live, for consent rules.

## The method
1. **Split the three triggers.** They are different levels of intent and get different emails.
2. **Set the timing** from the flow table.
3. **Write each email** for its one job.
4. **Apply the discount rule.**
5. **Set exits and priority.** Stop the moment an order is placed. One recovery flow per person at a time, with checkout ahead of cart and cart ahead of browse.
6. **Check consent** with `email-compliance`. A cart reminder is marketing mail.
7. **Decide how to measure.** Orders recovered per email sent, against a small group held back from the flow.

## The flows
| Trigger | Email | When | Job |
|---|---|---|---|
| Checkout started | 1 | 1 hour | Remind. Show the cart and link straight back to checkout. Nothing else |
| Checkout started | 2 | 1 day | Remove the main doubt. Delivery times, returns, reviews of that product |
| Checkout started | 3 | 3 days | Last note. Low stock only when true. An offer only when the rule allows |
| Added to cart | 1 | 4 hours | A lighter reminder with the product |
| Added to cart | 2 | 2 days | Answer a doubt or show what goes with it |
| Product viewed | 1 | 1 day | "Still looking?" with the product and two like it. No pressure |

Timings are common starting points. Move them after reading your own results.

## Discount rule
- Never in the first email. Many shoppers finish the order with a reminder alone.
- Decide who qualifies before writing. First time buyers only, carts above a set value, or nobody.
- Try free delivery before money off. A surprise delivery cost is a frequent reason for leaving.
- Use single use codes with a real end date.
- Repeat customers who abandon often get the reminder and no offer.

## Worked example
Email 1 for a made up seed shop, one hour after checkout was started.

```
From      Green Row Seeds
Subject   Your seed box is saved
Preview   Pick up where you left off

Hi Sam,

You left a small garden box at checkout. It is saved for you.

  Small garden box, 8 varieties   24.00
  Delivery in 2 to 3 days          3.50

[Finish my order]

Questions about delivery or what is in the box? Reply to this email and a person
will answer.

Green Row Seeds, 12 Market Lane, Leeds LS1 1AA
Unsubscribe
```
Why it works. One job, one button, the full cost shown, and a way to ask a question. No discount, no countdown.

## Rules that matter
- The link goes back to the saved cart on any device, not to the home page.
- Show the delivery cost and the total in the email. Hiding it only moves the surprise.
- No fake timers, no "only 2 left" unless the stock count is real.
- Stop the flow at once when the order is placed, and skip people who bought the same item in the last few days.
- A person gets one recovery flow at a time.
- Send only to people who gave their address and where consent rules allow it.
- Never promise a recovery rate.

## Output format
1. Flow table. Trigger, email, timing, job, subject, preview text, exit rule.
2. Full draft of every email.
3. The discount rule as agreed, with who qualifies.
4. Setup notes for the platform. Trigger, filters, priority between flows.
5. How it will be measured and the first test.

## Related skills
`post-purchase-emails`, `email-subject-lines`, `email-compliance`, `email-segmentation`, `email-qa`.

## Limits
Say which triggers the platform really offers. Browse and cart flows only reach shoppers the store can identify. The checkout page itself is outside this skill.
