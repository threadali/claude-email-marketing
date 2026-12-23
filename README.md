# Inbox Ready · Claude Email Marketing Skills and Agents

Claude email marketing skills for Claude Code that get your emails to the inbox and get them read. You get 20 skills and 6 agents for email deliverability, SPF, DKIM and DMARC, list cleaning, welcome and abandoned cart flows, newsletters, subject lines and segmentation, plus six tools that run on plain Python. Install once and ask in plain words.

[![License MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-orange.svg)](#install-in-60-seconds)
[![Skills 20](https://img.shields.io/badge/skills-20-brightgreen.svg)](#the-20-email-marketing-skills)
[![Agents 6](https://img.shields.io/badge/agents-6-brightgreen.svg)](#the-email-marketing-agent-team)

**Who it is for.** Store owners, SaaS teams, newsletter writers, marketers, freelancers and agencies who send email to people who signed up for it and want more of it to arrive, get read and earn its keep.

**What you get.**

- A deliverability audit that says why your emails go to spam and what to fix first
- A checker for SPF, DKIM and DMARC that reads the live records and writes the exact DNS fixes
- DMARC reports turned into one table, so you can move to `p=reject` without blocking your own mail
- A warm up schedule for a new domain, IP or email platform
- A list check that finds bad addresses, typos and people who went quiet
- Welcome, abandoned cart, onboarding, post purchase, lead nurture and win back flows written in full
- Newsletters, campaign emails and subject lines that sound like a person
- Segments, reports and a check before every send
- Nothing sent, scheduled or changed in your DNS or email platform without your yes

## Install in 60 seconds

In Claude Code run

```
/plugin marketplace add threadali/inbox-ready-email-claude-skills
/plugin install inbox-ready-email@inbox-ready-email
```

Then just ask. "Why are my emails going to spam", "Check SPF, DKIM and DMARC for example.com" or "Write a welcome series for my store". Claude picks the right email skill by itself.

Prefer plain files? Copy the skills and agents into your Claude folder instead.

```
git clone https://github.com/threadali/inbox-ready-email-claude-skills
mkdir -p ~/.claude/skills ~/.claude/agents
cp -r inbox-ready-email-claude-skills/skills/* ~/.claude/skills/
cp inbox-ready-email-claude-skills/agents/*.md ~/.claude/agents/
```

## The 20 email marketing skills

The skills follow the order email work should be done in. Get delivered, build the flows that run every day, write what you send, then measure and feed it back.

```mermaid
flowchart LR
  A[Get delivered] --> B[Build flows]
  B --> C[Write and send]
  C --> D[Measure]
  D --> A
```

### Email deliverability skills

| Skill | Ask it to |
|---|---|
| `email-deliverability-audit` | Find out why emails go to spam and rank the fixes |
| `spf-dkim-dmarc` | Check, set up and fix SPF, DKIM and DMARC, with the exact DNS records |
| `dmarc-report-analysis` | Read DMARC XML reports and say when `p=reject` is safe |
| `email-warmup` | Plan the warm up of a new domain, IP or email platform day by day |
| `email-list-hygiene` | Clean a list, set bounce rules and write a sunset policy |
| `email-compliance` | Check consent, the footer and one click unsubscribe against CAN-SPAM, GDPR, CASL and the Gmail and Yahoo rules |

### Email automation and lifecycle flow skills

| Skill | Ask it to |
|---|---|
| `email-marketing-plan` | Choose which flows to build first, the calendar and how often to send |
| `welcome-email-sequence` | Write the welcome series a new subscriber gets |
| `abandoned-cart-emails` | Write cart, checkout and browse abandonment flows with a discount rule |
| `onboarding-emails` | Write SaaS onboarding and trial emails triggered by what users do |
| `post-purchase-emails` | Write the thank you, review request, cross sell and reorder emails |
| `lead-nurture-emails` | Write the B2B drip sequence from download to sales call |
| `win-back-emails` | Write the re engagement series and decide when to stop mailing |

### Newsletter and email copywriting skills

| Skill | Ask it to |
|---|---|
| `newsletter-writing` | Plan a newsletter format and write each issue from your notes and links |
| `email-copywriting` | Write or rewrite one campaign email with one job and one button |
| `email-subject-lines` | Write ten subject lines with preview text and character counts |
| `email-qa` | Check an email before sending for dead links, a missing unsubscribe link and Gmail clipping |

### Email list building, segmentation and reporting skills

| Skill | Ask it to |
|---|---|
| `email-list-building` | Grow the list with better offers, forms, popups and lead magnets |
| `email-segmentation` | Build engagement and RFM segments and say what each one gets |
| `email-performance-report` | Read campaign and flow results without being fooled by open rates |

## SPF, DKIM and DMARC checker and five more email tools

Six small scripts ship inside the skills. They use the Python standard library only, so there is nothing to install. Claude runs them for you, or you can run them yourself. Your lists, orders and emails stay on your machine. The authentication checker sends only the domain name to a public DNS resolver.

| Tool | Skill | What it does |
|---|---|---|
| `check_email_auth.py` | `spf-dkim-dmarc` | Reads SPF, DKIM, DMARC, MX and BIMI for a domain and says what is broken |
| `dmarc_summary.py` | `dmarc-report-analysis` | Turns DMARC XML, gz and zip reports into one table of who sends as you |
| `list_check.py` | `email-list-hygiene` | Counts bad addresses, duplicates, typos and inactive contacts in a CSV |
| `warmup_schedule.py` | `email-warmup` | Prints the day by day ramp for a new domain or IP |
| `rfm_segments.py` | `email-segmentation` | Builds customer segments from an orders export |
| `email_lint.py` | `email-qa` | Finds a missing unsubscribe link, dead links and Gmail clipping in an HTML email |

The authentication checker on a set of pasted records with planted faults.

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

The DMARC report summary on the sample report in the repo.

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

Leave out `--offline` and the checker reads the live records of any domain. Real output from the other four tools is in [docs/examples/email-tools.md](docs/examples/email-tools.md).

## The email marketing agent team

Talk to `email-marketing-lead`. It plans the job and hands parts to the `deliverability-engineer`, `lifecycle-strategist`, `email-copywriter`, `newsletter-editor` and `list-segmentation-analyst`, then checks their work and gives you one answer. More in [docs/agent-team.md](docs/agent-team.md).

## A worked example

One request to the `email-deliverability-audit` skill about a made up seed shop. Its newsletter began landing in Gmail spam two weeks after 3,000 contacts were imported from an old spreadsheet. The last send had 412 hard bounces and 19 complaints out of 12,140. The domain had two SPF records and no DMARC.

The findings table it returned, unedited.

| Check | Result | Evidence |
|---|---|---|
| SPF | **Fail** | Two records. Only one is allowed, so receivers treat SPF as broken |
| DMARC | **Fail** | Nothing published |
| DKIM | Not checked | No selector. This doesn't mean it's missing |
| Hard bounces | **Fail** | 412 of 12,140 = 3.4%. Aim for under 2% |
| Spam complaints | **Warning** | 19 of 11,690 = 0.16%. Aim for under 0.1%, never reach 0.3% |
| Clicks | No baseline | 301 = 2.6%. I need earlier sends to compare |

It ran the authentication checker on the pasted records, caught the two SPF records, then tested a merged record and found it uses 6 of the 10 allowed lookups before recommending it. It told the owner to stop mailing the import that day, gave the exact DNS records to publish, pointed out that the platform's complaint count leaves out Gmail, listed what it had not checked and said nobody can promise inbox placement. The full request and reply are in [docs/examples/first-deliverability-audit.md](docs/examples/first-deliverability-audit.md).

## How it behaves

Every skill restates your brief, works from your records, files and numbers, and marks anything it could not see as not checked instead of guessing. It never invents a benchmark, a review, a deadline or a number, and it never promises inbox placement or revenue. It will not help mail a bought list. Suggestions stay suggestions until you confirm them. Nothing is sent, scheduled or changed for you.

## FAQ

### Why are my emails going to spam?

Usually for one of four reasons, in this order. The mail fails SPF, DKIM or DMARC. The list holds old or badly collected addresses that bounce and complain. A new domain or platform went to full volume too fast. Readers stopped engaging and the mailbox provider noticed. `email-deliverability-audit` checks each one and shows the evidence.

### What are SPF, DKIM and DMARC?

Three DNS records that prove an email came from you. SPF lists the servers allowed to send for your domain. DKIM signs each message so it cannot be altered. DMARC tells mailbox providers what to do when both fail and sends you reports. Gmail, Yahoo and Outlook require all three from anyone sending about 5,000 emails a day or more.

### How do I check if SPF, DKIM and DMARC are set up?

Ask "check the email authentication for example.com", or run `check_email_auth.py` with your domain. It reads the live records, counts the SPF lookups, measures the DKIM key and says whether the bulk sender minimum is met.

### How do I read a DMARC report?

Save the XML, gz or zip files your rua address receives into one folder and run `dmarc_summary.py` on it. You get one table of every server sending as your domain and whether it passes, with a verdict on each. `dmarc-report-analysis` explains what to fix before tightening the policy.

### How do I warm up a new email domain?

Start with a few hundred emails a day to the people who clicked most recently, grow by no more than half again each day, and hold whenever bounces or complaints rise. `email-warmup` prints the schedule for your volume and lists what to move first when changing email platforms.

### Which email flows should I set up first?

For a store, the welcome series, then abandoned checkout, then post purchase. For SaaS, onboarding and the trial ending emails. For services and B2B, a welcome that runs into lead nurture. `email-marketing-plan` sets the order for your business and the hours you have.

### What is a good email open rate?

There is no honest single number. Apple Mail opens messages by machine, so open rates are inflated and differ by audience. Compare your click rate and revenue per recipient with your own last six months. `email-performance-report` reads results that way.

### How often should I clean my email list?

Bounces, complaints and unsubscribes come off at once, every send. People who stop engaging get a win back series after about 90 to 180 days for a weekly sender, and then the mail stops. `email-list-hygiene` writes the policy and checks an export for you.

### Does it work with Klaviyo, Mailchimp, HubSpot, Brevo or ActiveCampaign?

Yes. The skills work from your records, exports, numbers and drafts, not from a platform plugin, so they fit any email platform. They say which settings to change and you change them.

### What are Claude skills and how do I install them?

A skill is a folder with a `SKILL.md` file that tells Claude how to do one job. Claude reads the short description of each skill and loads the full method only when your request needs it. Install this set with the two plugin commands above or copy the folders into `~/.claude/skills`.

### Does it work outside Claude Code?

The plugin install is for Claude Code. Each skill is a standard `SKILL.md` folder, so the same folders work anywhere Claude skills are supported. The agents need Claude Code. The six scripts run anywhere Python 3 does.

### Will it send emails or change my DNS?

No. Every skill returns a plan, a draft, a table or the exact record to add. You send, schedule and edit DNS yourself.

### Is my subscriber list uploaded anywhere?

The scripts read your CSV and HTML files on your own machine and send nothing out. Only the authentication checker uses the network, and it sends the domain name alone. What you paste into a chat with Claude is covered by your own Claude plan's terms.

### Is it free?

Yes. The skills are MIT licensed. You only need your own Claude plan.

## More Claude skills from Rank Arrow

All sets install the same way and work together. The hub that lists them all is [Rank Arrow · Claude Skills](https://github.com/threadali/rankarrow-claude-skills).

| Skill set | What it helps with |
|---|---|
| [Page One](https://github.com/threadali/page-one-seo-claude-skills) | SEO from first audit to page one |
| [Answerable](https://github.com/threadali/answerable-aeo-claude-skills) | AEO and getting named in AI answers |
| [Click Magnet](https://github.com/threadali/click-magnet-ads-claude-skills) | Paid ads |
| [Converted](https://github.com/threadali/converted-cro-claude-skills) | CRO, landing pages, popups and A/B tests |
| [Human Touch](https://github.com/threadali/human-touch-copywriting-claude-skills) | Copywriting that reads like a person |
| [Measured](https://github.com/threadali/measured-analytics-claude-skills) | Analytics and conversion tracking |
| [Fast Lane](https://github.com/threadali/fast-lane-performance-claude-skills) | Web performance and Core Web Vitals |
| [Pixel Perfect](https://github.com/threadali/pixel-perfect-design-claude-skills) | Design |
| [Ship It](https://github.com/threadali/ship-it-webdev-claude-skills) | Web development |
| [Feed Worthy](https://github.com/threadali/feed-worthy-social-claude-skills) | Social media content |
| [Press Worthy](https://github.com/threadali/press-worthy-pr-claude-skills) | Digital PR and earned coverage |
| [Pipeline Full](https://github.com/threadali/pipeline-full-sales-claude-skills) | Sales and outreach |
| [Scroll Stopper](https://github.com/threadali/scroll-stopper-video-claude-skills) | Short video |
| [SEO Agency Autopilot](https://github.com/threadali/seo-agency-autopilot-claude-skills) | Running an SEO agency day to day |
| [Locked Down](https://github.com/threadali/locked-down-security-claude-skills) | Security |

## Why I built this

I run an SEO and marketing agency. The email problems clients bring us are rarely about clever copy. Mail does not arrive, nobody has cleaned the list in years and the flows were never built. These are the checks and plans my team works through, in that order. I wanted Claude to work the same way and to say plainly when it has not seen something.

## Contributing

Ideas and fixes are welcome as issues or pull requests. Run `python scripts/validate.py --run` before you send one. Each skill keeps one graded test case in `evals/evals.json` and the phrases that should and should not load it in `evals/triggers.json`, and `scripts/check_triggers.py` checks those phrases against the descriptions. Please follow the [Contributor Covenant](https://www.contributor-covenant.org/). Report security problems privately through GitHub security advisories.

## Credits

Made by Ali Sheikh. [Rank Arrow](https://rankarrow.com) · [LinkedIn](https://www.linkedin.com/in/thread-ali/) · [YouTube](https://www.youtube.com/@AliSheikhSEO) · [Facebook](https://www.facebook.com/AliSheikhSEO/)

**License** [MIT](LICENSE)
