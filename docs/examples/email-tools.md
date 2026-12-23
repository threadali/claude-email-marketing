# The six email tools, with real output

Each block below is the tool run on a made up input, with the output pasted as printed. Nothing was edited. The scripts use the Python standard library only. Use `python3` where `python` is not found.

## Authentication checker

Pasted records with planted faults. Leave out `--offline` to read the live records of a real domain.

```
$ python skills/spf-dkim-dmarc/scripts/check_email_auth.py greenrowseeds.example --offline --spf-record "v=spf1 include:_spf.google.com include:servers.mcsv.net include:sendgrid.net a mx ptr +all" --dmarc-record "v=DMARC1; p=none"
Email authentication check for greenrowseeds.example (offline, pasted records only)

[INFO] SPF    v=spf1 include:_spf.google.com include:servers.mcsv.net include:sendgrid.net a mx ptr +all
[INFO] SPF    at least 6 of 10 DNS lookups used (nested lookups not counted)
[WARN] SPF    offline, lookups inside _spf.google.com not counted
[WARN] SPF    offline, lookups inside sendgrid.net not counted
[WARN] SPF    offline, lookups inside servers.mcsv.net not counted
[WARN] SPF    uses ptr, which the standard says not to use
[FAIL] SPF    ends in +all, which lets anyone send as this domain. Change to ~all or -all
[INFO] DKIM   not checked (offline and no --dkim-record given)
[INFO] DMARC  v=DMARC1; p=none
[WARN] DMARC  policy is none. Reports only, spoofed mail is still delivered. Meets the bulk sender minimum
[WARN] DMARC  no rua address, so you receive no reports and cannot see who sends as you

Bulk sender minimum (Gmail, Yahoo, Outlook)   NOT MET. Fix SPF
Not visible in DNS                            alignment. Send yourself an email and read the
                                              Authentication-Results header. DMARC passes only when the
                                              SPF or DKIM domain matches the From domain.
```

## DMARC report summary

The sample report that ships in the repo.

```
$ python skills/dmarc-report-analysis/scripts/dmarc_summary.py skills/dmarc-report-analysis/scripts/sample-report.xml
DMARC aggregate report summary
Reports read          1 from Example Mailbox Provider
Period (UTC)          2025-12-01 to 2025-12-01
Published policy      domain=example.com  p=none  sp=none  pct=100  adkim=r  aspf=r
Messages              10,677
Pass DMARC            9,272 (86.8%)
DKIM aligned          8,632 (80.8%)
SPF aligned           9,060 (84.9%)
What receivers did    delivered 10,677, quarantined 0, rejected 0

Source IP      From domain  Msgs   DMARC   DKIM signed by                  SPF checked on                          Verdict
192.0.2.10     example.com  8,420  100.0%  example.com=pass                mail.example.com=pass                   OK
198.51.100.24  example.com  1,310  0.0%    helpdesk-tool.example.net=pass  bounces.helpdesk-tool.example.net=pass  Yours? Fix alignment
192.0.2.77     example.com  640    100.0%  none                            example.com=pass                        OK, but add DKIM
203.0.113.5    example.com  212    100.0%  example.com=pass                forwarder.example.org=fail              OK (DKIM carries it)
203.0.113.200  example.com  95     0.0%    none                            example.com=fail                        Unknown or spoofed

Verdict               1,405 messages from 2 sources fail DMARC.
                      1,310 of them passed SPF or DKIM for another domain. Those are likely
                      your own tools sending without your domain set up. Fix them first.
                      The rest is what a quarantine or reject policy will stop.
                      Do not tighten the policy until every source that is yours passes.
```

## List check

A made up subscriber export of 4,368 rows.

```
$ python skills/email-list-hygiene/scripts/list_check.py subscribers.csv --last-engaged-column "Last Open" --today 2026-01-15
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

## Warm up schedule

```
$ python skills/email-warmup/scripts/warmup_schedule.py --target 40000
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

## RFM segments

A made up orders export of 5,533 orders.

```
$ python skills/email-segmentation/scripts/rfm_segments.py orders.csv --today 2026-01-15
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

## Email lint

A draft email with planted mistakes.

```
$ python skills/email-qa/scripts/email_lint.py campaign.html --subject "RE: SPRING SEED BOXES ARE BACK!!! Order yours before they are all gone again this year"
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
