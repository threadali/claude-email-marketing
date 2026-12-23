# The email marketing agent team

Six Claude Code agents that work like a small email team. You talk to the lead. The lead plans the work, hands each part to the right specialist, checks what comes back and gives you one result. Nothing is sent, scheduled or changed outside your project without your approval.

```mermaid
flowchart TD
  You([You]) --> Lead[email-marketing-lead]
  Lead --> D[deliverability-engineer]
  Lead --> S[lifecycle-strategist]
  Lead --> C[email-copywriter]
  Lead --> N[newsletter-editor]
  Lead --> A[list-segmentation-analyst]
  D --> Lead
  S --> Lead
  C --> Lead
  N --> Lead
  A --> Lead
```

| Agent | Does | Skills it uses |
|---|---|---|
| `email-marketing-lead` | Takes the request, plans, hands off, checks, reports | All of them, through the specialists |
| `deliverability-engineer` | Spam placement, authentication, DMARC reports, warm up, platform moves | `email-deliverability-audit`, `spf-dkim-dmarc`, `dmarc-report-analysis`, `email-warmup`, `email-compliance` |
| `lifecycle-strategist` | The email plan and every automated flow | `email-marketing-plan`, `welcome-email-sequence`, `abandoned-cart-emails`, `onboarding-emails`, `post-purchase-emails`, `lead-nurture-emails`, `win-back-emails` |
| `email-copywriter` | Campaign emails, subject lines, the check before sending | `email-copywriting`, `email-subject-lines`, `email-qa` |
| `newsletter-editor` | Newsletter format and each issue | `newsletter-writing`, `email-subject-lines`, `email-qa` |
| `list-segmentation-analyst` | List cleaning, sunset rules, segments, sign up growth, consent, reports | `email-list-hygiene`, `email-segmentation`, `email-list-building`, `email-compliance`, `email-performance-report` |

## How to use it

Ask for the lead by name, or just describe the job.

```
Use the email-marketing-lead agent. Our newsletter started landing in Gmail spam two
weeks ago. We send 12,000 emails a week from news.example.com through our email platform.
```

The lead restates the brief, calls the deliverability engineer for the checks, asks the analyst to look at the list, and returns one ranked plan.

## What the team will not do

It will not send or schedule an email, change DNS, edit a list in your platform, mail a bought list, invent a number or promise a result. It drafts and you decide.
