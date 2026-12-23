---
name: email-compliance
description: Check an email program or a single email against the rules that carry fines or blocks, covering consent, sender identity, the unsubscribe link, the one click unsubscribe header, honour times, and the main points of CAN-SPAM, GDPR and UK PECR, CASL and the Australian Spam Act. Use when asked whether an email is legal or compliant, whether you can email a list, a lead or a customer, how consent or opt in should be worded, what must be in an email footer, how to set up one click unsubscribe or the List-Unsubscribe header, or what the Gmail and Yahoo unsubscribe rules require. Not legal advice.
metadata:
  version: 1.0.0
---

# Email compliance

Two kinds of rules decide whether you may send an email. Laws, which depend on where the reader lives, and mailbox provider rules, which apply everywhere. This skill checks both and returns the gaps in order of risk. It is a working check, not legal advice.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. Where the readers live. The reader's country sets the law, not the sender's.
2. What kind of mail it is. Marketing, or a message the person needs because of something they did.
3. How each address was collected and what the person was told at that moment.
4. How people unsubscribe today and how long it takes.
5. What proof of consent is stored. Date, source and the wording shown.

## The method
1. **Sort the message.** Order confirmations, password resets and account notices are transactional. Anything that promotes is marketing. A transactional email with a promotion inside counts as marketing.
2. **Find the basis for each list source** with the regions table. No basis means no send.
3. **Check the email itself** with the message checklist.
4. **Walk the unsubscribe path** as a reader would. Click the link, count the steps, and confirm the address stops getting mail.
5. **Check the unsubscribe header** on a real sent message.
6. **Check the records.** Can you show when and how any one person agreed?
7. **Report the gaps by risk.**

## The main rules by region
| Region | Before sending marketing email | In every marketing email | Honour an opt out within |
|---|---|---|---|
| United States, CAN-SPAM | No opt in needed. No false headers or misleading subjects | Who sent it, a postal address, a clear way to opt out, and a note that it is an ad unless the person agreed to get it | 10 business days |
| European Union, GDPR and ePrivacy | Opt in. One exception for your own customers and similar products, if they could refuse when their address was collected | Who sent it and an easy way to opt out | Without delay |
| United Kingdom, UK GDPR and PECR | The same shape as the EU, where the exception is known as the soft opt in | Who sent it and an easy way to opt out | Without delay |
| Canada, CASL | Express or implied consent. Implied consent runs out, 2 years after a purchase and 6 months after an enquiry | Who sent it, contact details and a way to unsubscribe | 10 business days |
| Australia, Spam Act | Express or inferred consent | Who sent it and a working way to unsubscribe | 5 working days |
| Gmail and Yahoo, mailbox rules | Not a law. Applies to bulk senders everywhere | One click unsubscribe header on marketing mail and a visible link in the body | 2 days |

Rules for emailing people at work differ between countries. Check the country before treating a business address as exempt.

## Message checklist
| Check | Pass looks like |
|---|---|
| Sender | The From name and address are the real business, on a domain it owns |
| Subject | Says what is inside. No fake "RE" or "FWD", no false urgency |
| Identity | The business name is in the email |
| Postal address | A real mailing address in the footer |
| Unsubscribe link | Visible, plainly worded, works without a login, one or two steps |
| Preferences | Offering fewer emails is fine. It never replaces unsubscribe |
| Consent | The reader is on this list because of something they did, and you can show it |

## One click unsubscribe header
```
List-Unsubscribe: <https://example.com/unsubscribe?id=abc123>, <mailto:unsubscribe@example.com?subject=unsubscribe>
List-Unsubscribe-Post: List-Unsubscribe=One-Click
```
- The link is HTTPS, and a POST request to it unsubscribes the person with no login and no second page.
- Both headers sit inside the DKIM signature.
- The body still carries its own visible link.
- Most email platforms add these headers for you. Open a real sent message, choose "Show original", and look for them.

## Consent that holds up
An unticked box the person ticks. A plain line that says what they will get and how often. Kept apart from terms and conditions. A record of the date, the page and the wording. Leaving is as easy as joining. Confirming by email is the strongest proof you can hold, and it is the expected practice in some countries such as Germany.

## Never
- Boxes ticked in advance.
- An unsubscribe link hidden in pale text, or one that needs a login.
- Adding people from business cards, event attendee lists, social network exports or another brand's customers.
- Promotions tucked into order emails to get around consent.
- Charging a fee or asking for anything beyond the email address to unsubscribe.
- Emailing someone who already unsubscribed, for any marketing reason.

## Output format
1. Verdict by risk. Blockers, fix soon, fine.
2. Table with the columns Check, Status, Evidence and Fix.
3. The corrected footer text, consent wording and header lines, ready to paste.
4. Questions to take to a lawyer, with the reason each one matters.

## Related skills
`email-list-building`, `email-list-hygiene`, `email-qa`, `spf-dkim-dmarc`.

## Limits
This is not legal advice. The table holds the main points only, laws change, and states, provinces and sectors add their own rules. Say which regions you checked and which you did not.
