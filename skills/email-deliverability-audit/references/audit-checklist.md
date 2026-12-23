# Deliverability audit checklist

Work down the list. Mark each line pass, fail or not checked, and write the evidence beside it. A line you could not see is "not checked", never "pass".

## Authentication
| # | Check | Pass looks like |
|---|---|---|
| 1 | SPF record | Exactly one TXT record starting `v=spf1` on the envelope domain |
| 2 | SPF lookups | 10 or fewer DNS lookups, counting what is inside each include |
| 3 | SPF ending | `~all` or `-all`, never `+all` |
| 4 | DKIM key | A key published for every tool that sends, 2048 bit where the tool allows |
| 5 | DKIM domain | Each tool signs with your domain, not its own |
| 6 | DMARC record | Exactly one record at `_dmarc.` on the domain, with a `rua` address that is read |
| 7 | DMARC policy | `p=none` at the least. `quarantine` or `reject` once reports are clean |
| 8 | Alignment | A real message from each tool shows `dmarc=pass` |
| 9 | Subdomains | Sending subdomains have their own SPF and DKIM. Unused ones are covered by `sp=` |

## Bulk sender rules
| # | Check | Pass looks like |
|---|---|---|
| 10 | One click unsubscribe | Both `List-Unsubscribe` headers on marketing mail, and they are inside the DKIM signature |
| 11 | Body unsubscribe link | Visible, one step, no login |
| 12 | Unsubscribe speed | Honoured within 2 days |
| 13 | Complaint rate | Under 0.1 percent in Google Postmaster Tools for the last 30 days |
| 14 | TLS | The platform sends over TLS |
| 15 | Reverse DNS | Dedicated IPs have a PTR record that resolves back to the same IP |
| 16 | From address | A real domain you own. Not a free mailbox address |

## List
| # | Check | Pass looks like |
|---|---|---|
| 17 | Source | Every source is a sign up the person made. Nothing bought, rented or scraped |
| 18 | Hard bounce rate | Under 2 percent on any send, and falling |
| 19 | Bounce handling | Hard bounces suppressed at once. Soft bounces after 3 to 5 in a row |
| 20 | Complaints | Suppressed at once through the provider feedback loops |
| 21 | Inactive contacts | A sunset rule exists and runs. Nobody silent for a year still gets campaigns |
| 22 | Sign up form | Protected from bots. Typos caught. Consent wording clear |
| 23 | Suppression list | Carried across from every past platform |

## Reputation
| # | Check | Pass looks like |
|---|---|---|
| 24 | Google Postmaster Tools | Domain verified. Compliance status all green. Spam rate flat or falling |
| 25 | Microsoft SNDS | For dedicated IPs, no red days |
| 26 | Blocklists | Sending IP and domain not listed on the major lists |
| 27 | Engagement by provider | Click rate at Gmail, Microsoft, Yahoo and Apple within a similar range |
| 28 | Shared or dedicated IP | The choice fits the volume. Low or uneven volume stays on a shared pool |

## Sending pattern
| # | Check | Pass looks like |
|---|---|---|
| 29 | Volume curve | No day more than about twice the recent normal |
| 30 | Gaps | No silence of 30 days or more followed by a full send |
| 31 | New domain or IP | Warmed over weeks, most engaged people first |
| 32 | Streams | Order and password mail on a separate subdomain or stream from marketing |

## Content and setup
| # | Check | Pass looks like |
|---|---|---|
| 33 | Link domains | Links go to the sender's own domain. No public shorteners |
| 34 | Text and images | Real text in the email. It still makes sense with images off |
| 35 | Size | HTML under 102 KB so Gmail does not clip the footer |
| 36 | Subject | Says what is inside. No fake "RE" or "FWD" |
| 37 | Footer | Sender name and postal address present |
| 38 | Reply address | A monitored inbox, not a no reply address |
