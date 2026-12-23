---
name: newsletter-writing
description: Plan and write a newsletter issue people finish and click, with a fixed format, a short list of items that each say what happened, the proof and what to do about it, and a check that cuts filler before anything is sent. Use when asked to write a newsletter, draft this week's or this month's issue, plan a newsletter format or sections, turn links, notes or blog posts into a newsletter, start a company or personal newsletter, decide how often to send one, or review a newsletter draft that runs long or gets few clicks.
metadata:
  version: 1.0.0
---

# Newsletter writing

People keep reading a newsletter that tells them something they did not know or what to do about it, every time, in the same place. This skill sets the format once and then writes each issue from the material you supply, with no intro, no filler and a source for every claim.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. Who reads it and what they do.
2. The promise in one line. "Every Thursday, what changed in search and what to do about it."
3. The raw material for this issue. Links, notes, numbers, posts, customer questions.
4. The rhythm and the length readers expect.
5. The one action you most want from this issue.

## The method
1. **Fix the promise and the format once.** The same sections in the same order every issue.
2. **Collect items from the material supplied.** Every item needs a source. A link, your own data, or your own experience stated as such. Nothing from memory.
3. **Pick 3 to 7 items,** ranked by how much each changes what the reader does this week.
4. **Write each item in four parts.** The finding in one line. The proof. What to do. The source.
5. **Open with the strongest item.** No greeting paragraph, no "welcome to this week's issue", no apology for being late.
6. **Place one main call to action** right after the item it belongs to.
7. **Write the subject line from the top item** and the preview text from the second. `email-subject-lines` has the method.
8. **Run the cut check.**
9. **Hand it over as a draft.** The person approves and sends.

## Item shape
```markdown
### <The finding in one line, with its number when there is one>

**Proof.** <The number, example or named source behind it. What is still unproven.>

**Do.** <One or two concrete actions for this week.>

Source: [<page title>](<direct link>), <date>
```
The heading is the finding, not a teaser or a pun. An unproven claim starts with the word "Unproven". A rumour starts with "Rumour" and its action is "watch".

## Worked example
One item from a made up bike shop's monthly newsletter, written from the shop's own numbers.

```markdown
### Punctures doubled in October, and most were on the canal path

**Proof.** We fixed 86 punctures in October against 41 in September. 52 of the 86
riders said they use the canal path, where the hedges were cut on 2 October.

**Do.** Check your tyres for thorns after riding the path. Tyre liners cost 12.00
a pair and we fit them while you wait.

Source: our workshop log, October
```
Why it works. The heading carries the news. The proof is a count, with where it came from. The action is something the reader can do today.

## Formats
| Format | Fits | Watch out for |
|---|---|---|
| Short list of finds | Readers who want to stay current in a field | Links with no view of your own. Add the "Do" line |
| One essay | A writer with a point of view and time to write | Length. One idea per issue |
| Company update | Customers who use the product | Reading like a press release. Lead with what changed for the reader |
| A mix | Most businesses | Too many sections. Three is plenty |

## The cut check
A draft fails on any one of these.
- An opening or closing paragraph that holds no fact, number or action.
- An item with no source, or with a home page as its source.
- A claim stated more strongly than its source supports.
- More than 7 items, or fewer than 3 in a format built on a list.
- A sentence that adds nothing. Delete it and see if anyone would notice.
- Two calls to action that compete.
- An unproven claim with no label.

## Rhythm
Send as often as you can keep up for a year with something worth saying each time. Weekly suits a list of finds. Monthly suits a company update. Keep the same day and hour, since readers form the habit around it. A skipped issue is better than a padded one.

## Rules that matter
- Write only from what was supplied or what you can link to. Never invent a statistic, a quote or a source.
- Quote sparingly and link to the original. Do not paste whole articles from other people.
- Keep the labels honest. Unproven stays unproven.
- Nothing is sent, scheduled or uploaded for the person. Drafts only.
- Every issue carries the unsubscribe link and the sender's address. `email-qa` checks them.

## Output format
1. The issue as markdown, ready to paste. Subject line, preview text, then the items.
2. What was left out and why.
3. The cut check result, line by line.
4. What to measure. Clicks per item, replies and unsubscribes, to guide the next issue's picks.

## Related skills
`email-subject-lines`, `email-copywriting`, `email-qa`, `email-list-building`, `email-performance-report`.

## Limits
The issue is only as good as the material supplied. Say which items you dropped for lack of a source, and which claims you could not check.
