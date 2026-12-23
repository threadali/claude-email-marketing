---
name: onboarding-emails
description: Write onboarding and trial emails for a SaaS product or app that get new users to their first moment of value and then to a paid plan, triggered by what each user has and has not done. Use when asked for onboarding emails, a SaaS onboarding email sequence, trial emails, activation emails, a trial ending or upgrade email, emails for users who signed up and never came back, or to raise activation or trial to paid conversion with email. Covers emails only, not screens or text inside the product.
metadata:
  version: 1.0.0
---

# Onboarding emails

A new user does not need seven emails about features. They need to reach the first moment the product is useful, and each email should move them one step toward it. This skill builds the sequence around what the user has done, not around the calendar.

**Source.** Built from the working method of Ali Sheikh ([rankarrow.com](https://rankarrow.com)) on client sites.

## Before you start (restate in five lines)
1. The product and who signs up.
2. The activation moment. The one or two actions that users who stay have done.
3. The steps between sign up and that moment.
4. The trial or free plan rules. Length, limits, what is lost at the end.
5. Which product events the email platform can see.

## The method
1. **Name the activation moment** in one line. "Connected a data source and saw the first report."
2. **List the steps** from sign up to that moment.
3. **Trigger by behaviour.** Each email fires when a step is not done by a set time and is skipped when it is.
4. **Write each email with one action** and a link that lands deep in the product, on the screen where the step happens.
5. **Add the trial emails** near the end of the trial.
6. **Set the hand offs.** Activated users move to product news. Users who never activate get one rescue email. Expired trials move to `win-back-emails`.
7. **Decide what to measure.** Activation rate and trial to paid rate by sign up week.

## The emails
| Email | Trigger | Job |
|---|---|---|
| Welcome | Sign up | One next step, the fastest path to value. The login link. Who to reply to |
| Step nudge | A key step not done after 1 day | Show the step in three lines or a 30 second clip. Link straight to it |
| Well done | The key step done | Say what they achieved and show the next step |
| Stalled | No login for 3 days | Ask what got in the way and offer help. Plain text from a named person |
| Half way | Trial midpoint | What they have done so far and what is left to try |
| Trial ending | 3 days before the end, and the last day | What they keep, what they lose, the plan that fits their use, one button |
| Trial over | The day after | One question. Was it the wrong time, the price, or something missing? |

## Writing each email
- Lead with the user's goal, not the feature name. "See which pages lose visitors" beats "Try funnel reports".
- One action per email. One button.
- Use what you know. "Your first report is ready" is stronger than any general tip.
- Keep it short enough to read on a phone between meetings.
- Sign it from a person, and make sure replies reach that person or their team.

## Rules that matter
- Never send a how to for a step the user already finished. If the platform cannot see product events, say so and fall back to a time based sequence.
- A plain text email from a named person is fine. Pretending a mass email was typed for one reader is not.
- State the trial end and what happens to the user's data plainly. No surprises, no hidden charges.
- Tips that promote a paid plan are marketing mail and need an unsubscribe link. Account and billing notices are not.
- Stop the sequence when the user upgrades.
- Never promise an activation or conversion rate.

## Output format
1. The activation moment and the steps to it.
2. Sequence table. Email, trigger, skip condition, job, subject, preview text, call to action.
3. Full draft of every email.
4. The events the product must send to the email platform, by name.
5. What to measure and the first test.

## Related skills
`welcome-email-sequence`, `email-subject-lines`, `win-back-emails`, `email-segmentation`, `email-performance-report`.

## Limits
Say whether the activation moment came from data or from a guess, and which triggers you could not confirm exist in the platform.
