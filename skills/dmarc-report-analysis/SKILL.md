---
name: dmarc-report-analysis
description: Read DMARC aggregate reports and decide when it is safe to move a domain from p=none to quarantine and reject, with a script that turns the XML files into one table of sending sources and what passes. Use when asked to read, parse, summarise or explain a DMARC report or the XML or zip files sent to a rua address, find out who is sending email as a domain, find which tool fails DMARC, tell spoofing from a misconfigured sender, or decide whether a domain is ready for p=quarantine or p=reject. Run the script when files are supplied.
metadata:
  version: 1.0.0
---

# DMARC report analysis

DMARC reports are XML files nobody wants to read. They hold the one thing you need before tightening a policy, which is the full list of servers sending mail as your domain. This skill turns the files into a table, names each source, and says whether the next policy step is safe.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. The domain and its DMARC record today.
2. Where the reports are. A folder of files, a mailbox, or a reporting service.
3. The period covered. Two weeks at the least, and across a month end so that invoices and statements show up.
4. The tools known to send as the domain.
5. The goal. Fix one failing sender, or move the policy up a step.

## The method
1. **Gather the files.** Reports arrive as `.xml`, `.gz` or `.zip` attachments. Save them in one folder as they are.
2. **Run the script.** It needs nothing installed. Use `python3` where `python` is not found.
   ```
   python scripts/dmarc_summary.py reports/
   python scripts/dmarc_summary.py reports/ --rdns --top 40
   ```
   `--rdns` looks up the host name of each IP. `--domain` keeps one From domain. `scripts/sample-report.xml` is a made up report to try it on.
3. **Name every source.** The signing domain and the bounce domain usually say which tool it is. Use the host name for the rest. Ask the business about any you cannot place.
4. **Sort each source** with the verdict table.
5. **Fix the sources that are yours and failing.** `spf-dkim-dmarc` has the steps.
6. **Decide on the policy step** with the readiness rule.
7. **Read again after each step.** New tools get added by people who have never heard of DMARC.

## What the script verdicts mean
| Verdict | What it means | What to do |
|---|---|---|
| OK | DKIM and SPF both pass for your domain | Nothing |
| OK, but add DKIM | Passing on SPF alone | Turn on DKIM signing with your domain. SPF alone fails when mail is forwarded |
| OK (DKIM carries it) | SPF failed or belongs to another domain, DKIM passes for yours | Normal for forwarded mail and for tools with their own bounce domain |
| Yours? Fix alignment | SPF or DKIM passed, but for someone else's domain | Nearly always a real tool of yours that was never set up with your domain. Set up its DKIM |
| Unknown or spoofed | Nothing passed | Check who owns the IP. A server of yours missing from SPF, a forwarder, or someone faking your domain |

## Worked example
The sample report through the script, unedited.

```
$ python scripts/dmarc_summary.py scripts/sample-report.xml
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

How to read it. The second row is a help desk tool sending 1,310 replies a day as example.com while signing as itself. A reject policy today would bounce every one of those replies. The fix is to turn on custom domain signing in that tool. The third row passes only on SPF and needs DKIM. The last row is 95 messages nobody can account for, which is what the policy exists to stop once the help desk is fixed.

## Readiness rule
Move up one step only when all three are true.
1. Every source the business recognises has passed DMARC for two weeks or more, across a month end.
2. What still fails cannot be tied to the business after asking the owners of finance, support, sales and product tools.
3. Someone is named to read reports during the week after the change.

A small amount of failure from forwarding never goes away. It is not a reason to wait.

## Rules that matter
- Never call a source spoofing before asking the business. Forgotten tools are far more common than attackers.
- A report covers only the mailbox providers that send reports. It is a large sample, not a full count.
- Aggregate reports hold IPs and counts, never message text. Treat them as business data all the same.
- Do not change the policy in the weeks when the business sends its most important mail.
- The script reports. It never edits DNS.

## Output format
1. Summary. Messages, share passing, period, number of reports.
2. Source table with a name for each source, its verdict and whose tool it is.
3. Fix list for every source that is yours and failing, with the setting to change.
4. Policy recommendation. Stay or move, the exact record, and the date to look again.
5. What was not covered. Missing days, providers that sent nothing, sources nobody could name.

## Related skills
`spf-dkim-dmarc`, `email-deliverability-audit`.

## Limits
Say how many reports and days you read. A short or thin period cannot prove a domain is ready. The script reads aggregate reports only, not forensic ones.
