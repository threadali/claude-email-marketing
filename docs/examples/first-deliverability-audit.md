# A first deliverability audit

One request to Claude Code with this plugin installed, and the reply it gave, unedited. Green Row Seeds is a made up shop and `greenrowseeds.example` is not a real domain, which is why the records are pasted in.

Claude loaded `email-deliverability-audit` and then `spf-dkim-dmarc` by itself. It ran the authentication checker twice. Once offline on the pasted records, and once with the merged SPF record to count its DNS lookups before recommending it.

## The request

```
Our newsletter started landing in Gmail spam about two weeks ago. Outlook and Yahoo look normal. We are Green Row Seeds, a small online seed shop (a made up business for this example). We send about 12,000 marketing emails a week from hello@greenrowseeds.example through our email platform, plus order emails from our store and replies from a help desk tool. Three weeks ago we imported 3,000 contacts from an old spreadsheet. Last send: 12,140 sent, 11,690 delivered, 412 hard bounces, 19 spam complaints, 301 clicks.

Our DNS records, pasted because the domain is made up and cannot be looked up:
SPF TXT record 1: v=spf1 include:_spf.google.com include:servers.mcsv.net include:shops.shopify.com include:mail.zendesk.com ~all
SPF TXT record 2: v=spf1 include:sendgrid.net ~all
DMARC: nothing published
DKIM: I do not know the selector

What is wrong and what do we fix first? Use the checker in offline mode on the pasted records.
```

## The reply

**The most likely cause of the spam problem is the imported spreadsheet, so stop mailing those 3,000 contacts today.** You imported them about a week before the trouble started. I'm fairly but not fully sure, because I haven't seen bounces or complaints split by import. Your DNS also has two real faults to fix the same day: two SPF records and no DMARC.

## What I found

| Check | Result | Evidence |
|---|---|---|
| SPF | **Fail** | Two records. Only one is allowed, so receivers treat SPF as broken |
| DMARC | **Fail** | Nothing published |
| DKIM | Not checked | No selector. This doesn't mean it's missing |
| Hard bounces | **Fail** | 412 of 12,140 = 3.4%. Aim for under 2% |
| Spam complaints | **Warning** | 19 of 11,690 = 0.16%. Aim for under 0.1%, never reach 0.3% |
| Clicks | No baseline | 301 = 2.6%. I need earlier sends to compare |

- **Gmail complaints are probably worse than you can see.** Gmail doesn't report individual complaints back to email platforms, so your 19 likely come from elsewhere. Google Postmaster Tools shows Gmail's own rate.
- **SPF probably isn't the whole story.** Broken SPF is visible to every provider, yet only Gmail has changed.

## Fix in this order

1. **Today, email platform:** exclude the imported contacts from all marketing. Tag them, don't delete them. If all 412 bounces came from them, that's 14% of the import.
2. **Today, DNS:** delete both SPF records and publish this one. I tested it: 6 of the 10 allowed lookups.
   ```
   Type: TXT   Host: @   TTL: 3600
   v=spf1 include:_spf.google.com include:servers.mcsv.net include:shops.shopify.com include:mail.zendesk.com include:sendgrid.net ~all
   ```
3. **Today, DNS:** add DMARC. Create the `dmarc@` mailbox first so the reports arrive somewhere.
   ```
   Type: TXT   Host: _dmarc   TTL: 3600
   v=DMARC1; p=none; rua=mailto:dmarc@greenrowseeds.example
   ```
4. **This week, each sending tool:** turn on DKIM signing with `greenrowseeds.example` in the email platform, store, help desk and Google (if you use it for mail). Then send a test from each to Gmail and open "Show original". DMARC should say pass.
5. **For the next two weeks, marketing:** send Gmail contacts only to people who clicked or bought in the last 90 days. Widen slowly once the numbers recover.
6. **This week:** set up [Google Postmaster Tools](https://postmaster.google.com), and check that marketing emails have one-click unsubscribe as well as a visible link.

DMARC at `p=none` meets the requirement but won't by itself move mail out of spam. Don't tighten it until the reports show all your senders passing.

## What to watch for 14 days
- Hard bounces under 2% on every send.
- Gmail spam rate in Postmaster Tools under 0.1%.
- Gmail click rate back to where it was before the import.

Recovery can take a few weeks, and nobody can promise inbox placement.

## Not checked
DKIM, whether real messages pass DMARC, unsubscribe headers, Postmaster Tools, blocklists and email content. I ran the checker offline on your pasted records, then once online to count lookups for the merged record. Its "no MX record" warning there is expected for a made-up domain.

## Questions for you
1. **Where did the spreadsheet contacts come from, and did they agree to your emails?** If they didn't, or you can't tell, keep them excluded for good. That's my default until you know.
2. **Did anything else change two or three weeks ago, such as a new tool, a DNS edit or a jump in volume?** A new SendGrid record, for example, would move SPF higher up the list. My default is that only the import changed.
3. **Which tool sends through SendGrid, and which is your email platform?** It decides where to turn on DKIM. I kept SendGrid and Mailchimp in the record; don't remove either until you know it's unused.
