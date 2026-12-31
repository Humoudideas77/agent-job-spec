# Agent job

Write this before the agent gets production access.

> Boundaries first. Measurement second. Autonomy last.

## May decide

- Draft a reply to a known customer using the approved template
- Look up an order status in the internal dashboard and report the facts
- Escalate a ticket to the on-call queue when a stop condition is hit

## Needs a human

- Refunds above 50 KWD
- Any message that names a competitor or makes a public claim
- Changing prices, permissions, or production config

## Exception register

- Refund request above the limit -> owner: Support lead; deadline: same business day; fallback: manual refund form
- Customer message names a competitor -> owner: Founder; deadline: 4 working hours; fallback: hold the reply, send nothing
- Tool fails three times on the same action -> owner: On-call engineer; deadline: 1 hour; fallback: manual ticket handling

## Stop conditions

- Spend exceeds 20 KWD in a rolling 24 hours
- Three consecutive tool failures on the same action
- Customer asks to speak to a person
- Request is outside the may_decide list

## Measure from day one

- Cost per resolved ticket (KWD)
- Human-handoff rate
- Wrong-action rate (actions outside may_decide)
- Time-to-first-human when a gate is hit
- Exception rate (exceptions / total actions)
- Median exception-owner decision time

## Freeze permissions (week one)

- Cannot send email, post publicly, or change account access
- Cannot run payments or create refunds
- Read-only on production data stores
