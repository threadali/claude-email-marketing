---
name: email-qa
description: Check an email before it is sent, with a script that lints the HTML for a missing unsubscribe link, empty or test links, leftover merge tags, images without alt text and Gmail clipping, plus the checks by hand for rendering, dark mode, accessibility and the right audience. Use when asked to check, test, proof or QA an email before sending, for a pre send checklist, why an email looks broken in Outlook or in dark mode, why Gmail clips an email, whether an email is accessible, or what to do after a mistake went out. Run the script when an HTML file is supplied.
metadata:
  version: 1.0.0
---

# Email QA

An email cannot be taken back. A broken link, a wrong price or a missing unsubscribe link reaches everyone at once. This skill runs a linter over the HTML for the mistakes a machine can catch, then walks the checks only a person can make, and holds the send until both are done.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. The email as an HTML file, plus its subject line and preview text.
2. Who it goes to, who is left out, and how many people that is.
3. When it goes, in which time zone.
4. What in it must be right. Prices, dates, codes, names, legal lines.
5. Who approves the send.

## The method
1. **Run the linter.** It needs nothing installed and the file stays on your machine. Use `python3` where `python` is not found.
   ```
   python scripts/email_lint.py campaign.html --subject "Spring seed boxes are back" --preview "Eight varieties for small gardens"
   ```
2. **Fix every FAIL.** Decide on each WARN and say why any is left.
3. **Check the facts** against the source. Price, date, code, stock, names.
4. **Check the send setup** with the setup table.
5. **Send a test** to real inboxes. Gmail, Outlook and Apple Mail, one of them on a phone. Look with images off and in dark mode.
6. **Click every link in the test email.** The tracked links are what readers get, not the links in the editor.
7. **Get a second reader** for anything with a price, a date or a legal line, and for any send to the whole list.
8. **Send or schedule only after the person confirms.**

## Worked example
A draft with planted mistakes through the linter, unedited.

```
$ python scripts/email_lint.py campaign.html --subject "RE: SPRING SEED BOXES ARE BACK!!! Order yours before they are all gone again this year"
Email check for campaign.html

[PASS] Size     1 KB, under the 102 KB Gmail clip limit
[WARN] Subject  86 characters. Most inboxes cut it near 60 and phones near 35. Put the point first
[FAIL] Subject  starts like a reply or forward. That is deceptive and breaks anti spam law in many places
[WARN] Subject  3 exclamation marks
[WARN] Preview  no preview text. The inbox will show: Hi {{ first_name }}, Spring seed boxes are back. Each box holds eight ...
[FAIL] Links    3 links, 1 empty or '#' ('Shop the spring boxes')
[WARN] Links    1 link(s) use http, not https
[WARN] Links    1 link(s) use a public link shortener, which spam filters distrust
[WARN] Links    link text shows one address and goes to another (www.green-row-seeds.test/account). Filters read that as phishing
[FAIL] Unsub    no unsubscribe link in the body. Marketing email needs a visible one
[INFO] Merge    1 merge tag(s): {{ first_name }}. Check each has a fallback for empty fields
[FAIL] Text     placeholder text left in: lorem ipsum
[WARN] Images   2 images, 1 without an alt attribute
[WARN] Images   1 image(s) have no width attribute, so Outlook may show them at full size
[WARN] Images   1 image(s) load over http and may be blocked
[WARN] Access   no lang attribute on <html>, so screen readers guess the language
[WARN] Access   no <title>, which screen readers and browser views use
[WARN] Access   1 of 1 layout tables lack role="presentation", so screen readers read them as data
[WARN] Access   1 place(s) set text under 13 px, hard to read on a phone
[INFO] Dark     no color-scheme meta tag. Check the email in dark mode by eye

Result      4 to fix before sending, 13 to look at
By hand     postal address in the footer, the offer and dates, a test send to Gmail, Outlook and
            Apple Mail on a phone, dark mode, and one click through on every link.
```
How to read it. Four lines would have hurt. The main button goes nowhere, there is no way to unsubscribe, filler text is still in the body and the subject pretends to be a reply. The rest are quality fixes, and the merge tag needs a fallback so nobody is greeted with a blank.

## Send setup
| Check | Pass looks like |
|---|---|
| Audience | The right segment, with the count you expected |
| Left out | Unsubscribed, bounced and complained are suppressed. People in a welcome or win back flow are held back where planned |
| Sender | The usual From name, on your own domain. Replies reach a person |
| Time | The right day and hour in the readers' time zone |
| Personal fields | A test contact with empty fields shows the fallback, not a blank or a code |
| Tracking | Campaign tags on the links, in the format your analytics expects |
| Test settings | For a split test, the split, the metric and the wait time are set as planned |

## Checks by hand
| Area | Check |
|---|---|
| Phone | One column, text of 14 to 16 px, buttons large enough for a thumb |
| Images off | The message still makes sense. Buttons are real HTML, not pictures |
| Dark mode | The logo is visible, text is readable, no dark text on a dark background |
| Outlook | Widths hold, buttons render, background colours appear |
| Reading order | A screen reader meets the content in a sensible order. Headings are real headings |
| Contrast | Text against background is at least 4.5 to 1 |
| Link text | Each link says where it goes. No "click here" |
| Footer | Business name, postal address, unsubscribe link |

## When a mistake has gone out
| Mistake | What to do |
|---|---|
| Wrong link, price, date or code | A short correction to the people who got it, with a plain subject, as soon as it is fixed |
| Typo or a small layout fault | Leave it. A second email costs more attention than the typo |
| Sent to the wrong people | One short apology, no offer, and fix the segment before anything else is sent |
| Unsubscribe link broken | Fix it now and honour every reply and complaint by hand |

## Rules that matter
- A FAIL is fixed, never waved through.
- The linter does not render the email. It cannot replace the test send.
- Never send, schedule or approve on the person's behalf.
- Test sends go to the team's own addresses, never to a slice of the real list.
- After any mistake, add the check that would have caught it to this list.

## Output format
1. The linter output.
2. The fixes made, and each WARN left in with the reason.
3. The setup table and the by hand table, each line marked pass, fail or not checked.
4. A clear verdict. Ready to send, or not, with what is still open.

## Related skills
`email-copywriting`, `email-subject-lines`, `email-compliance`, `email-deliverability-audit`.

## Limits
Say which inboxes and devices were really tested and by whom. Rendering differs between versions of the same app, so a pass on one is not a pass on all.
